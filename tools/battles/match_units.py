"""地圖部隊標註 ↔ R1 部隊名冊對應，填 unitKey（共用工具；Tai 2026-11-13 13:39 流程修正第 3 項）。

用法：python3 -I tools/battles/match_units.py <battle>（--apply 已於 2026-12-01 拿掉：對名冊改在讀圖段 map_run 做，結果跟整張圖一起交候選檔）
讀  data/seed/battles/<battle>/r1-units.json、digitized/*.readings.json、data/seed/battles/<battle>/unit-label-aliases.json（名稱別名設定）
寫  checks/unitkey-match.json（逐筆與總表）；--apply：把 unitKey／unitKeyStatus／unitKeyBasis 寫回 readings（再跑 georef.py 帶到輸出），
    未對上的標註依（標註, 陣營）彙整成 gaps.json 的 unit_label_unmatched 條目。

規則（保守，寧可不對也不亂對）：
- matched    名冊中唯一候選，且有明確佐證：標註本身帶兵種／國別（DLM、DI、Mot、ARMD、名稱別名），或讀圖註記的兵種／國別與候選一致。
- candidate  名冊中唯一候選，但只靠編號（灰階圖分不出英法比、或讀圖未判兵種），或讀圖註記與候選矛盾 → unitKey 照填但標「待查證」。
- unmatched  名冊沒有、或候選不只一個、或一圈多師；旅／團／支隊（other）不在 R1 名冊層級。
陣營：readings 的 sideGuess german ↔ R1 side axis；allied ↔ allied。
一般化（poland_1939 起）：battle.config.json 有 "labelMatch" 時改用 classify_generic（敦克爾克不受影響）：
  labelMatch.sideMap      sideGuess → R1 side
  labelMatch.romanCorps   {R1 side: "de-{r}-ak"}：軍級羅馬數字標註（去掉 ** 等註記符號）套樣板，名冊有才算 matched
  labelMatch.typeSuffix   {兵種: [unitKey 結尾...]}：師級編號標註依標註後綴／讀圖註記判兵種，再找同編號、同兵種的唯一師
  labelMatch.typeHints    {兵種: [標註後綴或註記關鍵字...]}
"""
import collections, json, re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
TODAY = __import__("datetime").date.today().isoformat()
SIDE = {"german": "axis", "allied": "allied"}
BELOW_DIV = ("other", "brigade", "regiment", "battalion", "group")  # 低於師級或非正規編組


def norm(s):
    return re.sub(r"\s+", " ", s.replace("’", "'").strip().upper())


def num_candidates(units, side, n):
    return [u for u in units if u["side"] == side and u["echelon"] == "division" and re.search(rf"(^|-){n}-", u["unitKey"])]


def classify(f, units, aliases):
    L, side = norm(f["label"]), SIDE.get(f.get("sideGuess"))
    note = f.get("note") or ""  # 只看逐筆讀圖註記；sideNote 是圖例通則（含「無法分辨英法比」字樣），不能當國別佐證
    ech = f.get("echelon")
    if side is None:
        return None, "unmatched", "陣營未判"
    ROM = {"I": "i", "II": "ii", "III": "iii", "IV": "iv", "V": "v"}
    if side == "allied" and L in ROM:  # 盟軍羅馬數字軍：讀圖註記明寫英軍／法軍（First Army 區）時才依註記
        nat = "uk" if "英軍" in note else "fr" if ("First Army" in note or "法軍" in note) else None
        if nat:
            k = f"uk-{ROM[L]}-corps" if nat == "uk" else f"fr-{ROM[L]}-ca"
            if any(u["unitKey"] == k for u in units):
                return k, "matched", f"羅馬數字 {L} 軍，國別依讀圖註記（{nat}）"
            return None, "unmatched", f"羅馬數字 {L} 軍（{nat}）不在 R1 名冊"
    # 帶 echelon 的別名優先（同號不同層級，如德軍集團軍「18」與第 18 師；同 classify_generic）
    a = aliases.get(f"{f.get('sideGuess')}|{L}|{ech}") or aliases.get(f"{f.get('sideGuess')}|{L}")
    if a is not None:
        if a.get("unitKey") is None:
            return None, "unmatched", a.get("why", "名冊無此單位")
        return a["unitKey"], a.get("status", "matched"), "名稱別名：" + a.get("why", L)
    if ech == "other":
        return None, "unmatched", "旅／團／支隊等，低於 R1 名冊層級"
    if "," in L:
        return None, "unmatched", "一圈多師，需拆分後再對"
    m = re.fullmatch(r"(\d+)\s*(DIV|DI|DLM|MOT|MOT DIV|ARMD DIV|C\.I\.DIV)?", L)
    if not m:
        return None, "unmatched", "名冊無對應名稱"
    n, suf = m.group(1), (m.group(2) or "")
    cands = num_candidates(units, side, n)
    hint = None
    if side == "axis":
        if "MOT" in suf or "摩托化" in note: hint = "mot"
        elif "ARMD" in suf or "裝甲" in note: hint = "pz"
        elif "步兵" in note: hint = "id"
        typed = [u for u in cands if hint and (hint + "-" in u["unitKey"] + "-" or u["unitKey"].endswith("-" + hint) or (hint == "pz" and "pzdiv" in u["unitKey"]) or (hint == "mot" and "mot-div" in u["unitKey"]))]
        if hint and len(typed) == 1:
            return typed[0]["unitKey"], "matched", f"德軍 {n} 號師，兵種依{'標註' if suf else '讀圖註記'}（{hint}）"
        if hint and not typed:
            return None, "unmatched", f"德軍 {n} 號師（{hint}）不在 R1 名冊" + (f"；名冊只有 {[u['unitKey'] for u in cands]}" if cands else "")
        if len(cands) == 1:
            return cands[0]["unitKey"], "candidate", f"德軍 {n} 號師只靠編號對上（讀圖未判兵種）"
        return None, "unmatched", f"德軍 {n} 號師：名冊候選 {len(cands)} 個"
    # 盟軍
    if suf == "DLM":
        cands = [u for u in cands if "dlm" in u["unitKey"]]
        return (cands[0]["unitKey"], "matched", "標註帶 DLM") if len(cands) == 1 else (None, "unmatched", f"{n} DLM 不在名冊")
    if suf == "DI":
        cands = [u for u in cands if u["unitKey"].startswith("fr-") and u["unitKey"].endswith("-di")]
        return (cands[0]["unitKey"], "matched", "標註帶 DI（法軍步兵師）") if len(cands) == 1 else (None, "unmatched", f"法軍 {n} DI 不在名冊")
    if suf == "C.I.DIV":
        return None, "unmatched", "C.I.DIV 單位不在名冊"
    cands = [u for u in cands if "dlm" not in u["unitKey"]]
    nat = "uk" if "英軍" in note else "fr" if "法軍" in note else "be" if "比利時軍" in note else None
    if len(cands) == 1:
        c = cands[0]["unitKey"]
        if nat and c.startswith(nat + "-"):
            return c, "matched", f"盟軍 {n} 號師，國別依讀圖註記（{nat}）"
        if nat:
            return c, "candidate", f"讀圖註記國別 {nat} 與名冊唯一候選 {c} 不符，待查證"
        return c, "candidate", f"盟軍 {n} 號師只靠編號對上（灰階圖無法辨英法比）"
    if not cands:
        return None, "unmatched", f"盟軍 {n} 號師不在 R1 名冊"
    if nat:
        c2 = [u for u in cands if u["unitKey"].startswith(nat + "-")]
        if len(c2) == 1:
            return c2[0]["unitKey"], "matched", f"盟軍 {n} 號師，國別依讀圖註記（{nat}）"
    return None, "unmatched", f"盟軍 {n} 號師：名冊候選 {[u['unitKey'] for u in cands]}，無法判定"


ROMAN = re.compile(r"^(X{0,3})(IX|IV|V?I{0,3})$")


def classify_generic(f, units, aliases, lm):
    L, side = norm(f["label"]), lm["sideMap"].get(f.get("sideGuess"))
    note = (f.get("note") or "") + " " + (f.get("typeHint") or "")
    ech = f.get("echelon")
    if side is None:
        return None, "unmatched", "陣營未判"
    a = aliases.get(f"{f.get('sideGuess')}|{L}|{ech}")  # 帶 echelon 的別名優先（同名不同層級，如 FOURTH 軍團／FOURTH 航空隊）
    if a is None:
        a = aliases.get(f"{f.get('sideGuess')}|{L}")
        if a is not None and a.get("unitKey"):
            ue = next((u["echelon"] for u in units if u["unitKey"] == a["unitKey"]), None)
            if (ech == "air_command") != (ue == "air_command"):  # 航空隊與地面部隊同名時不套用一般別名
                a = None
    if a is not None:
        if a.get("unitKey") is None:
            return None, "unmatched", a.get("why", "名冊無此單位")
        return a["unitKey"], a.get("status", "matched"), "名稱別名：" + a.get("why", L)
    if ech not in ("division", "corps", "army", "army_group", "hq", "unknown", None):
        return None, "unmatched", f"{ech}：低於 R1 名冊層級或非正規編組"
    core = re.sub(r"\*+$", "", L).strip()
    if ech == "corps" and ROMAN.fullmatch(core) and core and side in lm.get("romanCorps", {}):
        k = lm["romanCorps"][side].format(r=core.lower())
        if any(u["unitKey"] == k for u in units):
            return k, "matched", f"羅馬數字 {core} 軍"
        return None, "unmatched", f"羅馬數字 {core} 軍不在 R1 名冊"
    m = re.fullmatch(r"(\d+)\s*(\(?([A-Z]+)\)?)?(\(.*\))?", core)
    if not m or ech not in ("division", "unknown", None):
        return None, "unmatched", "名冊無對應名稱"
    n, suf = m.group(1), (m.group(3) or "")
    cands = [u for u in units if u["side"] == side and u["echelon"] == "division" and re.search(rf"(^|-){n}-", u["unitKey"])]
    hint = None
    for t, keys in lm.get("typeHints", {}).items():
        if any((k.upper() == suf) or (len(k) > 1 and not k.isascii() and k in note) for k in keys):
            hint = t; break
    if hint:
        typed = [u for u in cands if any(u["unitKey"].endswith(x) for x in lm["typeSuffix"].get(hint, []))]
        if len(typed) == 1:
            return typed[0]["unitKey"], "matched", f"{n} 號師，兵種依{'標註' if suf else '讀圖註記'}（{hint}）"
        if not typed:
            return None, "unmatched", f"{n} 號師（{hint}）不在 R1 名冊" + (f"；名冊同號有 {[u['unitKey'] for u in cands]}" if cands else "")
        return None, "unmatched", f"{n} 號師（{hint}）名冊候選 {len(typed)} 個"
    if len(cands) == 1:
        return cands[0]["unitKey"], "candidate", f"{n} 號師只靠編號對上（未判兵種）"
    return None, "unmatched", f"{n} 號師：名冊候選 {len(cands)} 個"


def classify_low(f, units, aliases, lm=None):
    k, st, why = classify_generic(f, units, aliases, lm) if lm else classify(f, units, aliases)
    note = f.get("note") or ""
    if st == "matched" and ("低信心" in note or f.get("confidence") == "low"):
        return k, "candidate", why + "；讀圖低信心，降為待查證"
    if st == "matched" and (f.get("labelCheck") or {}).get("status") == "待查證":
        return k, "candidate", why + "；兩次判讀標註文字不一致，降為待查證"
    return k, st, why


def context(D):
    """(名冊, 別名, labelMatch 設定)：map_run 也呼叫這個，再對每筆標註呼叫 classify_low。"""
    units = json.loads((D / "r1-units.json").read_text())["units"]
    ap = D / "unit-label-aliases.json"
    aliases = {f"{a['sideGuess']}|{norm(a['label'])}" + (f"|{a['echelon']}" if a.get("echelon") else ""): a for a in json.loads(ap.read_text())["aliases"]} if ap.exists() else {}
    cfgp = D / "battle.config.json"
    lm = json.loads(cfgp.read_text()).get("labelMatch") if cfgp.exists() else None
    return units, aliases, lm


STATUS = {"matched": "matched", "candidate": "待查證", "unmatched": "unmatched"}


def main():
    battle = sys.argv[1]; apply = False
    if "--apply" in sys.argv:
        raise SystemExit("--apply 已拿掉（2026-12-01）：只有合併工具寫 seed；對名冊在 tools/battles/map_run 做，跟整張圖一起交候選檔。")
    D = REPO / "data" / "seed" / "battles" / battle
    units, aliases, lm = context(D)
    rows, cnt, unmatched = [], collections.Counter(), collections.defaultdict(list)
    for p in sorted((D / "digitized").glob("*.readings.json")):
        R = json.loads(p.read_text()); mk = p.name[:-len(".readings.json")]
        for i, f in enumerate(R.get("features", [])):
            k, st, why = classify_low(f, units, aliases, lm)
            rows.append({"map": mk, "i": i, "label": f["label"], "side": f.get("sideGuess"), "echelon": f.get("echelon"), "unitKey": k, "status": st, "basis": why})
            cnt[st] += 1; cnt["div+" + st] += f.get("echelon") not in BELOW_DIV
            if st == "unmatched": unmatched[(f["label"], f.get("sideGuess"))].append(mk)
            if apply:
                f["unitKey"] = k; f["unitKeyStatus"] = {"matched": "matched", "candidate": "待查證", "unmatched": "unmatched"}[st]; f["unitKeyBasis"] = why
        if apply:
            p.write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    n = len(rows); nd = sum(1 for r in rows if r["echelon"] not in BELOW_DIV)
    summ = {"labels": n, "matched": cnt["matched"], "candidate": cnt["candidate"], "unmatched": cnt["unmatched"],
            "matchRate": round(cnt["matched"] / n, 3), "matchRateInclCandidate": round((cnt["matched"] + cnt["candidate"]) / n, 3),
            "divisionAndAbove": {"labels": nd, "matched": cnt["div+matched"], "candidate": cnt["div+candidate"], "unmatched": cnt["div+unmatched"],
                                 "matchRate": round(cnt["div+matched"] / nd, 3), "matchRateInclCandidate": round((cnt["div+matched"] + cnt["div+candidate"]) / nd, 3)},
            "distinctUnmatchedLabels": len(unmatched)}
    (D / "checks").mkdir(exist_ok=True)
    (D / "checks" / "unitkey-match.json").write_text(json.dumps({"summary": summ, "rows": rows}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if apply:
        G = D / "gaps.json"; g = json.loads(G.read_text())
        g["gaps"] = [x for x in g["gaps"] if x.get("kind") != "unit_label_unmatched"]  # 本工具產生的條目每次重建
        for (lab, side), maps in sorted(unmatched.items(), key=lambda kv: (kv[0][1] or "", kv[0][0])):
            why = next(r["basis"] for r in rows if r["label"] == lab and r["side"] == side and r["status"] == "unmatched")
            g["gaps"].append({"target": f"map-label:{side}:{lab}", "kind": "unit_label_unmatched",
                              "note": f"地圖標註「{lab}」（{side}）未對上 R1 名冊：{why}；出現於 {', '.join(sorted(set(maps)))}",
                              "checkedOn": TODAY, "tool": "tools/battles/match_units.py"})
        G.write_text(json.dumps(g, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summ, ensure_ascii=False))


if __name__ == "__main__":
    main()
