#!/usr/bin/env python3
"""Build data/seed/ww1/alignments/requests/*.json (一戰陣營研究稿) and verify every quote against saved source text.

用法：python3 -I build/make_requests.py . build/extracts
每段引文 ≤80 字，且必須逐字（正規化空白、斷行連字號、彎引號後）出現在 build/extracts/ 的原文摘錄裡，否則中止。
"""
import json, os, re, sys

OUT = sys.argv[1]
DL = sys.argv[2]
REQ = os.path.join(OUT, 'requests')
os.makedirs(REQ, exist_ok=True)
for f in os.listdir(REQ):
    if f.endswith('.json'):
        os.remove(os.path.join(REQ, f))


def norm(s):
    s = s.replace('’', "'").replace('‘', "'")
    s = re.sub(r'-\s*\n\s*', '', s)          # OCR hyphenation
    return re.sub(r'\s+', ' ', s)


TEXT = {k: norm(open(os.path.join(DL, f), encoding='utf-8').read()) for k, f in {
    'cmd671': 'cmd671.txt',
    'lj1914': 'livrejaune1914_ch7.txt',
    'kautsky': 'kautsky3_nr726-733.txt',
    'm_no1': 'martens3x_p3-7_no1.txt',
    'm_no106': 'martens3x_p324-328_no106-108.txt',
    'm_no112': 'martens3x_p341-343_no112.txt',
    'm_no228': 'martens3x_p855-856_no228-229.txt',
    'f14_314': 'frus1914s_d314.txt', 'f14_315': 'frus1914s_d315.txt',
    'f17_240': 'frus1917s1_d240.txt', 'f17_653': 'frus1917s1_d653.txt',
    'f17b_75': 'frus1917s2v1_d75.txt',
    'f18_368': 'frus1918s1v1_d368.txt', 'f18_828': 'frus1918s1v1_d828.txt',
    'p2_1': 'frus1919p2_d1.txt', 'p2_110': 'frus1919p2_d110.txt', 'p2_162': 'frus1919p2_d162.txt',
    'gp3': 'grossepolitik3_nr485_501_582.txt',          # 2026-11-25 補 A：德國外交部委託出版
    'ra1888': 'reichsanzeiger_1888-02-03_nr30.txt',     # 2026-11-25 補 A：帝國官報（Claude 依掃描轉寫，非 OCR）
    'cnmfa': 'cn_mfa1917_no12-13.txt',                  # 2026-11-25 補 A：中國外交部自己出版
    'tc23': 'trattati23_xv_xi.txt',                     # 2026-11-26 補 A：義大利外交部自己出版的條約集
    # ── 2026-11-26 第 4 批（只宣戰／被宣戰的國家、保加利亞）──
    'f18_637': 'frus1918s1v1_d637.txt',                 # 瓜地馬拉公使轉發總統電（當事方照會，A）
    'bg_neuilly': 'bg_neuilly_ottawa1920.txt',          # Neuilly 和約，加拿大國會印行（締約方政府文書，A）
    'be_cd7627': 'eu_cd7627_belgian_grey_book.txt',     # 比利時灰皮書，英國敕令文書 Cd. 7627 翻印（A，待拍板 22）
    'pt_plain': 'eu_plainspeaking_portugal_1917.txt',   # 葡萄牙內閣英文節本（A，待拍板 23）
    'f16_12': 'eu_frus1916s_d12.txt',
    'f17_516': 'frus1917s1_d516.txt',                   # 美國大使電（B）                   # 美國公使電（B）
    'br1918a': 'am_mre_br_relatorio1918v1.txt',         # 巴西外交部年報 1918 vol. I（A）
    'br1918b': 'am_mre_br_relatorio1918v2_annexo.txt',  # 同 vol. II Annexo especial：古巴、巴拿馬照會（A，待拍板 24）
    'gt_rec': 'gt_recopilacion1918-19_dec976.txt',      # 瓜地馬拉法令彙編 Tomo XXXVII（A）
    'me_oeu': 'eu_oeu_dokumente_1914_nr158.txt',        # 奧地利外交部出版（對手方 A，待拍板 26）
    'me_mae': 'eu_montenegro_mae_1921.txt',             # 蒙特內哥羅外交部出版（A，待拍板 26）
    'f18_672': 'frus1918s1v1_d672.txt', 'f18_673': 'frus1918s1v1_d673.txt',  # 海地公使照會（A）、國務院覆文（B）
}.items()}


def q(key, quote):
    assert len(quote) <= 80, (len(quote), quote)
    assert norm(quote) in TEXT[key], f'quote not found in {key}: {quote}'
    return quote


files = []


# 2026-11-25 Tai「照建議」後暫緩：primary 只有 Martens（第三方彙編轉錄，依 source-rules 記 B，不到陣營 A），
# 或 primary 是美國公使轉發（第三方當時官方紀錄，B）。找到 A 級原件再補。
# 2026-11-25 補研究：德國、奧匈改以《Die Große Politik》Bd. 3（德國外交部委託出版，A）為 primary、
# 1888-02-03《Reichs-Anzeiger》官報為 date_check；中國改以中國外交部 1918 年出版的文件集（A）為 primary。三筆解除暫緩。
# 日本（加入與共同交戰兩筆）、羅馬尼亞仍找不到 A 級原件，繼續暫緩（README「缺口」）。
# 2026-11-26 補研究：日本加入改以義大利外交部《Trattati e convenzioni》vol. 23 No. XV（1915-11-30 五國宣言，日本大使簽署，
# 記日本 1915-10-19 加入；A）為 primary，日本兩筆解除暫緩。羅馬尼亞起日找到同書 No. XI（1916 年同盟條約本文，A），
# 但迄日（布夫泰預備和約 1918-03-05）仍只有 B，繼續暫緩，待 Tai 決定（README 待拍板 19）。
HOLD = ('01-source-6-src_reichsanzeiger',
        # 2026-11-26 第 4 批：蒙特內哥羅待 Tai 決定待拍板 26；海地依決定 13 先不建（請求已備好，解除時從這裡拿掉）
        '01-source-14-src_oeu_dokumente', '01-source-15-src_montenegro_mae',
        '04-cobelligerent-12-kingdom-of-montenegro', '04-cobelligerent-13-haiti')  # 羅馬尼亞依待拍板 19 (a) 解除暫緩（Tai 2026-11-26 照建議），迄日標待查證
# Reichsanzeiger：官報引文為人工轉寫，不送（待拍板 16，Tai 2026-11-25 照建議）
held = []


def decided(t):
    # README 的「待拍板」已由 Tai 2026-11-25 回覆「照建議」；寫進庫的註記改成已決。
    t = t.replace('README 待拍板', '待拍板')
    # 只有 1–17 已決；18 起是 2026-11-26 新增、尚待 Tai 決定，保留「README 待拍板 N」。
    # 18、19 由 Tai 2026-11-26 回覆「照建議」。
    done = lambda m, tail='': (f'README 決定 {m.group(1)}（Tai {"2026-11-25" if int(m.group(1)) <= 17 else "2026-11-26"} 照建議）' if int(m.group(1)) <= 19 else f'README 待拍板 {m.group(1)}') + tail
    t = re.sub(r'待拍板 (\d+)\*?\*?：', lambda m: done(m, '：'), t)
    t = re.sub(r'(?<!README )待拍板 (\d+)', done, t)
    return t.replace('**', '')


def emit(name, obj):
    if name.startswith(HOLD):
        held.append(name)
        return
    files.append(name)
    obj = json.loads(decided(json.dumps(obj, ensure_ascii=False)))
    json.dump(obj, open(os.path.join(REQ, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


def cite(src, role, locator, note):
    return {"sourceId": "{{%s}}" % src, "role": role, "locator": locator, "evidenceNote": note.replace('**', '')}


def regime_post(slug):
    return "/api/v1/regimes/{{REGIME_%s}}/alignments" % slug.upper().replace('-', '_')


def slice_(name, ph, slug, camp, start, end, cites, zh, en, side=None, basis=None):
    body = {"system": "ww1", "camp": camp}
    if side:
        body["side"] = side
    body["validPeriod"] = {"start": start, "end": end}
    if basis:
        body["basisEventId"] = "{{%s}}" % basis
    body["citations"] = cites
    body["note"] = {"zh-Hant": zh.replace('**', ''), "en": en}
    emit(name, {"_placeholder": ph, "_post": regime_post(slug), "body": body})


# ───────── 01 sources (new) ─────────
emit('01-source-1-src_cmd671.json', {
  "_placeholder": "SRC_CMD671", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "treaty",
    "title": "Agreement between France, Russia, Great Britain and Italy, signed at London, April 26, 1915（Miscellaneous No. 7 (1920), Cmd. 671）",
    "publisher": "His Majesty's Stationery Office, London（Presented to Parliament by Command of His Majesty）",
    "publishedText": "1920",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/agreementbetween00franrich",
    "url": "https://archive.org/details/agreementbetween00franrich",
    "catalogId": "Cmd. 671（Miscellaneous No. 7, 1920）",
    "grade": "A",
    "gradeBasis": "英國政府向國會提出的敕令文書（Command Paper），刊載當事方英國簽署的條約與宣言本文（當事機關的原始文件）。",
    "family": "uk-command-papers",
    "note": "1920 年皇家著作權出版品，保護期出版後 50 年，1970 年底屆滿。2026-11-25 在 archive.org 全文（加州大學藏本；書名頁：Miscellaneous. No. 7 (1920)、[Cmd. 671]、HMSO 1920）核對：p. 7 第 II 號宣言「accede to the Declaration made at London, the 5th September, 1914」；p. 8 簽署「Done at London, in quadruplicate, the 26th day of April, 1915.」（Grey、Imperiali、Benckendorff、Paul Cambon）。英法對照排版，OCR 的法文欄有錯字，引文都取英文欄。"
  }})
emit('01-source-2-src_livre_jaune_1914.json', {
  "_placeholder": "SRC_LIVRE_JAUNE_1914", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Documents diplomatiques 1914 : La guerre européenne, I（Livre jaune）",
    "publisher": "Ministère des Affaires étrangères, Paris",
    "publishedText": "1914",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/documentsdiplo01fran",
    "url": "https://archive.org/details/documentsdiplo01fran",
    "catalogId": "Livre jaune 1914, La guerre européenne I",
    "grade": "A",
    "gradeBasis": "法國外交部自己出版的外交文書集（黃皮書）；引用的是法國外長的通電（當事機關的原始文件）。",
    "family": "fr-mae-livre-jaune",
    "note": "1914 年法國政府出版品，著作權已屆滿。2026-11-25 在 archive.org 全文（渥太華大學藏本）核對第 VII 章（p. 155 之後一頁，掃描 leaf 178，頁碼未印）：Delcassé 1914-09-04 致駐外使節通電，記宣言「signée ce matin au Foreign Office」。庫裡另有 AJIL 刊載的同書英譯第 IV 章（01a192dc-604e-…），屬同一家族。"
  }})
emit('01-source-3-src_kautsky_3.json', {
  "_placeholder": "SRC_KAUTSKY_3", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Die deutschen Dokumente zum Kriegsausbruch. Vollständige Sammlung der von Karl Kautsky zusammengestellten amtlichen Aktenstücke, Dritter Band",
    "authors": "Im Auftrage des Auswärtigen Amtes herausgegeben von Graf Max Montgelas und Prof. Walter Schücking",
    "publisher": "Deutsche Verlagsgesellschaft für Politik und Geschichte, Charlottenburg（Auswärtiges Amt 委託出版）",
    "publishedText": "1919",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/diedeutschendoku03germ",
    "url": "https://archive.org/details/diedeutschendoku03germ",
    "catalogId": "Die deutschen Dokumente zum Kriegsausbruch, Bd. 3（1919）",
    "grade": "A",
    "gradeBasis": "德國外交部委託出版的外交部檔案全集（書名頁：Im Auftrage des Auswärtigen Amtes）；引用的是德國駐君士坦丁堡大使的電報與所附條約本文（當事機關的原始文件）。",
    "family": "de-aa-kautsky",
    "note": "1919 年出版，編者 Montgelas（1938 年歿）、Schücking（1935 年歿）、Kautsky（1938 年歿），著作權已屆滿。2026-11-25 在 archive.org 全文核對：Nr. 726（p. 180）1914-08-02 Therapia 電「Bündnisvertrag heute nachm. vier Uhr gezeichnet」；Nr. 733（pp. 183–185）條約本文「Constantinople, le 2 août 1914」，第 5 條簽署即生效。"
  }})
emit('01-source-4-src_martens_nrg3_x.json', {
  "_placeholder": "SRC_MARTENS_NRG3_X", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Nouveau recueil général de traités et autres actes relatifs aux rapports de droit international, 3e série, tome X",
    "authors": "Continuation du grand recueil de G. Fr. de Martens par Heinrich Triepel",
    "publisher": "Librairie Dieterich Theodor Weicher, Leipzig（archive.org 掃描本為 Scientia Verlag, Aalen 1960 原樣重印）",
    "publishedText": "1920",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/nouveaurecueilgn10mart",
    "url": "https://archive.org/details/nouveaurecueilgn10mart",
    "catalogId": "Martens NRG 3e série, t. X",
    "grade": "B",
    "gradeBasis": "學者（Triepel）編的私人條約彙編，各件轉錄自原刊（英國 Treaty Series、Pribram、Fauchille、《Le Temps》等）；依 source-rules「讀到的是第三方逐字轉錄本時，原件是 A 的一律記 B」記 B（2026-11-25）。本批只作 date_check，不當陣營 primary。",
    "family": "martens-nrg",
    "note": "1920 年出版（Triepel 1946 年歿），1960 年為照相重印，著作權已屆滿。2026-11-25 在 archive.org 全文（渥太華大學藏本）核對：No. 1（pp. 3–7）德奧同盟條約 1879-10-07，原刊 Pribram；No. 106–108（pp. 324–328）三國宣言、日本加入（原刊英國 Treaty Series 1915）、義大利加入（原刊 Fauchille）；No. 112（pp. 342–343）羅馬尼亞與協約國同盟條約 1916-08-17，原刊《Le Temps》1919-02-04（報紙）；No. 228（p. 855）布夫泰和平預備條約 1918-03-05（Copie officielle）；No. 229（p. 856）布加勒斯特和約 1918-05-07，編者註「Non ratifié」。掃描 OCR 有錯字（例：英文欄出現 complète、adhérence），引文照 OCR 逐字抄錄。"
  }})

emit('01-source-5-src_grosse_politik_3.json', {
  "_placeholder": "SRC_GROSSE_POLITIK_3", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Die Große Politik der Europäischen Kabinette 1871–1914. Sammlung der Diplomatischen Akten des Auswärtigen Amtes, 3. Band: Das Bismarck'sche Bündnissystem",
    "authors": "Im Auftrage des Auswärtigen Amtes herausgegeben von Johannes Lepsius, Albrecht Mendelssohn Bartholdy, Friedrich Thimme",
    "publisher": "Deutsche Verlagsgesellschaft für Politik und Geschichte, Berlin（Auswärtiges Amt 委託出版）",
    "publishedText": "1922",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/diegrossepolitik03germ",
    "url": "https://archive.org/details/diegrossepolitik03germ",
    "catalogId": "Die Große Politik der Europäischen Kabinette, Bd. 3（1922）",
    "grade": "A",
    "gradeBasis": "德國外交部委託出版的外交部檔案集（書名頁：Im Auftrage des Auswärtigen Amtes），與已評 A 的 Kautsky 文件集同為德國外交部自己公開的檔案；引用的是外交部檔案中的德奧同盟條約本文（Nr. 485，編者註明 1879-10-07 簽署本與之逐字相同）、帝國首相電報（Nr. 501）與 1883 年延長議定書（Nr. 582）——當事機關的原始文件。",
    "family": "de-aa-grosse-politik",
    "note": "1922 年出版；編者 Lepsius（1926 年歿）、Mendelssohn Bartholdy（1936 年歿）、Thimme（1938 年歿），著作權已屆滿（美國 1929 年前出版亦屬公有領域）。與 Kautsky 文件集同為德國外交部的檔案，依 source-rules §4 算同一機構。2026-11-25 在 archive.org 全文（Brigham Young University 藏本）核對：Nr. 485（pp. 101–103）第 I 條；Nr. 501（p. 118）1879-10-07 電報與編者註；Nr. 582（pp. 257–258）。"
  }})
emit('01-source-6-src_reichsanzeiger_1888_30.json', {
  "_placeholder": "SRC_REICHSANZEIGER_1888_30", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Deutscher Reichs-Anzeiger und Königlich Preußischer Staats-Anzeiger, Nr. 30（Berlin, 3. Februar 1888, Abends）",
    "publisher": "Expedition des Deutschen Reichs-Anzeigers und Königlich Preußischen Staats-Anzeigers, Berlin",
    "publishedText": "1888-02-03",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://digi.bib.uni-mannheim.de/reichsanzeiger/ausgaben/1888/5/30",
    "url": "https://digi.bib.uni-mannheim.de/reichsanzeiger/ausgaben/1888/5/30",
    "catalogId": "Reichsanzeiger 1888 Nr. 30（Mannheim 膠卷 084-8003／0323）",
    "grade": "A",
    "gradeBasis": "德意志帝國官報的「amtlicher Teil」（欄目 Deutsches Reich，在 Nichtamtliches 之前），刊出德奧兩國政府決定公布的 1879 年同盟條約全文（政府公報；當事機關的原始文件）。",
    "family": "de-reichsanzeiger",
    "note": "1888 年官報，著作權已屆滿。掃描來自曼海姆大學圖書館。Mannheim 的 OCR 因欄位裁切只剩片段，build/extracts 的文字是 Claude 2026-11-25 對照掃描影像逐字轉寫（非 OCR），檔頭附可重看影像的區域網址；只作 date_check，primary 用《Die Große Politik》。奧地利《Wiener Zeitung》同日公布版（ÖNB ANNO）有 Cloudflare Turnstile 驗證，沒有繞過。"
  }})
emit('01-source-7-src_cn_mfa_1917.json', {
  "_placeholder": "SRC_CN_MFA_1917", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Official Documents Relating to the War (For the Year 1917)",
    "authors": "China. Wai chiao pu（外交部）",
    "publisher": "Ministry of Foreign Affairs, Peking（Printed by the \"Peking Leader\" Press）",
    "publishedText": "1918",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/officialdocument00chin",
    "url": "https://archive.org/details/officialdocument00chin",
    "catalogId": "Official Documents Relating to the War, 1917（MFA Peking）",
    "grade": "A",
    "gradeBasis": "中華民國（北洋）外交部自己出版的戰時外交文件集；引用的是大總統宣戰布告（No. 12）與大總統令（No. 13），外交部自己附的英譯（[Translation.]）——當事政府的原始文件。",
    "family": "cn-beiyang-mfa",
    "note": "1918 年中國政府出版品（書目年 1918；美國 1929 年前出版屬公有領域），著作權已屆滿。2026-11-25 在 archive.org 全文（美國國會圖書館藏本）核對：No. 12（pp. 13–15）大總統宣戰布告，民國六年八月十四日，段祺瑞等副署；No. 13（p. 15）大總統令。《政府公報》1917-08-14 原件：網路上沒有找到可讀的掃描（國家圖書館政府公報網沒有北洋時期全文；HathiTrust 有 Cloudflare 驗證，沒有繞過）。"
  }})

emit('01-source-8-src_trattati_it_23.json', {
  "_placeholder": "SRC_TRATTATI_IT_23", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Trattati e convenzioni fra il Regno d'Italia e gli altri Stati, Volume 23: Atti conclusi dal 1° gennaio 1914 al 31 dicembre 1918",
    "authors": "Italia. R. Ministero degli Affari Esteri",
    "publisher": "Tipografia del R. Ministero degli Affari Esteri, Roma",
    "publishedText": "1930",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/trattatieconvenz23ital",
    "url": "https://archive.org/details/trattatieconvenz23ital",
    "catalogId": "Trattati e convenzioni, vol. 23（MAE Roma 1930）",
    "grade": "A",
    "gradeBasis": "義大利外交部自己編印的官方條約集（書名頁：R. Ministero degli Affari Esteri；外交部印刷廠印行）。引用的兩件義大利都是締約方：No. XV 1915-11-30 倫敦五國宣言（英法義日俄五國大使簽署，含日本大使 Inouye）、No. XI 1916-08-17 布加勒斯特同盟條約（法英義俄與羅馬尼亞簽署）——當事政府自己公布的條約本文。",
    "family": "it-mae-trattati",
    "note": "1930 年義大利政府出版品。依義大利著作權法（1941 年第 633 號法）第 5 條，國家的官方文書本文不受保護；第 11 條國家出版品的權利自首次出版起 20 年，1950 年屆滿。archive.org 標 NOT_IN_COPYRIGHT。2026-11-26 在 archive.org 全文（UCLA 藏本，ABBYY OCR）核對：No. XV（p. 320）五國宣言前言記日本政府於 1915-10-19 加入 1914 年倫敦宣言；No. XI（pp. 412–414）羅馬尼亞同盟條約全文。OCR 有錯字（dii、eonclure、originai、séparóe、aoùt 等），引文照 OCR 逐字抄錄。同書把 1914 年倫敦宣言記為 9 月 4 日，與法國黃皮書相同（README 決定 1，說法衝突並列）。"
  }})

# ───────── 02 entente ─────────
LONDON_5 = cite('SRC_CMD671', 'primary', 'p. 7（Declaration II：義大利加入 1914-09-05 倫敦宣言）',
                f"英國敕令文書所刊 1915-04-26 宣言：義大利政府決定「{q('cmd671', 'accede to the Declaration made at London, the 5th September, 1914')}」，即英法俄三國政府的宣言。")
LONDON_TEXT = cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 107, pp. 326–327（日本加入的換文中引用宣言全文）',
                   f"宣言全文：「{q('m_no106', 'The French, Russian, and British Governments mutually engage not')}」不單獨媾和；文末「{q('m_no106', 'Done at London, in triplicate, this 5th day of September, 1914.')}」。")
LONDON_YB = cite('SRC_LIVRE_JAUNE_1914', 'date_check', 'Chapitre VII（p. 155 之後一頁；掃描 leaf 178）',
                 f"法國外長通電「{q('lj1914', 'Paris, le 4 septembre 1914.')}」，記「{q('lj1914', 'La déclaration suivante a été signée ce matin au Foreign Office, à Londres.')}」——與英方文本的 9 月 5 日**說法衝突**，見 README 待拍板 1。")

ZH_LONDON = "依憲法 §6「陣營」：1914 年《倫敦宣言》（英法俄互不單獨媾和）簽署國。起日 1914-09-05 依英方文本；法國黃皮書記 9 月 4 日「今晨簽署」，兩個 A 級來源說法衝突（待拍板 1）。"
EN_LONDON = "Signatory of the Declaration of London (no separate peace). Start 1914-09-05 per the British text; the French Yellow Book says it was signed on the morning of 4 September — conflicting A sources (pending decision 1)."

slice_('02-entente-1-united-kingdom-of-great-britain-and-ireland.json', 'AL1_UK_ENTENTE',
       'united-kingdom-of-great-britain-and-ireland', 'entente', '1914-09-05', None,
       [LONDON_5, LONDON_TEXT, LONDON_YB],
       ZH_LONDON + "迄日未定，不推測（與二戰同盟切片一致）。", EN_LONDON + " End left open.")
slice_('02-entente-2-french-third-republic.json', 'AL1_FR_ENTENTE',
       'french-third-republic', 'entente', '1914-09-05', None,
       [LONDON_5, LONDON_TEXT, LONDON_YB],
       ZH_LONDON + "迄日未定，不推測。", EN_LONDON + " End left open.")
slice_('02-entente-3-russian-empire.json', 'AL1_RU_EMP_ENTENTE',
       'russian-empire', 'entente', '1914-09-05', '1917-03-15',
       [LONDON_5, LONDON_TEXT, LONDON_YB],
       ZH_LONDON + "迄日 1917-03-15 是本政權在資料庫的存續迄日（二月革命，由俄國臨時政府接續），依政權期間截斷，不是退出文件（待拍板 5）。",
       EN_LONDON + " End 1917-03-15 = end of this regime in the DB (truncation, not an exit document; pending decision 5).")
slice_('02-entente-4-russian-provisional-government-1917.json', 'AL1_RU_PROV_ENTENTE',
       'russian-provisional-government-1917', 'entente', '1917-03-15', '1917-11-07',
       [cite('SRC_FRUS_1917S2V1', 'primary', 'Doc. 75, p. 54（俄國代辦致美國國務卿照會，1917-05-03；外長通電日期 05-01）',
             f"俄國臨時政府外長通電：「{q('f17b_75', 'Provisional Government, while safeguarding the rights acquired by its country')}」「{q('f17b_75', "continue the strict observance of the engagements assumed toward Russia's allies")}」。這是當事政府自己的照會（本件 A；整冊在來源登記評 B，見待拍板 11）。")],
       "**待拍板 5**：臨時政府沒有另簽加入文件，但以照會表示繼續履行俄國對盟國的義務（含 1914 年倫敦宣言）。草稿把起訖日取政權存續期間 [1917-03-15, 1917-11-07)；照會日 1917-05-01 只作依據。",
       "Pending decision 5: no new accession instrument; the Provisional Government's note (sent 1917-05-01) affirms Russia's engagements to its allies. Draft uses the regime's lifespan [1917-03-15, 1917-11-07).")
slice_('02-entente-5-kingdom-of-italy.json', 'AL1_IT_ENTENTE',
       'kingdom-of-italy', 'entente', '1915-04-26', None,
       [cite('SRC_CMD671', 'primary', 'pp. 7–8（Declaration II，1915-04-26）',
             f"義大利「{q('cmd671', 'decided to participate in the present war with the French, British and Russian')}」並加入 1914-09-05 宣言；文末「{q('cmd671', 'Done at London, in quadruplicate, the 26th day of April, 1915.')}」。同日第 III 號宣言約定此宣言保密，待義大利開戰後另簽公開版。"),
        cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 108, p. 328（五國公開宣言，1915-11-30）',
             f"公開版：「{q('m_no106', "Le gouvernement italien ayant décidé d'adhérer à la déclaration faite à Londres")}」，標題日期「{q('m_no106', 'le 30 novembre 1915')}」。Martens 記原刊為 Fauchille 的私人彙編。")],
       "起日取 1915-04-26《倫敦條約》第 II 號宣言（義大利加入 1914 年倫敦宣言，秘密）簽署日；1915-11-30 五國公開宣言只作補充（待拍板 3）。1915-05-23 對奧匈宣戰在加入之後，不另建切片。迄日未定。",
       "Start = Declaration II of the Treaty of London (Italy accedes to the 1914 Declaration, secret), signed 1915-04-26; the public five-power declaration of 1915-11-30 is supplementary (pending decision 3). End left open.")
slice_('02-entente-6-empire-of-japan.json', 'AL1_JP_ENTENTE',
       'empire-of-japan', 'entente', '1915-10-19', None,
       [cite('SRC_TRATTATI_IT_23', 'primary', 'No. XV, p. 320（1915-11-30 倫敦五國宣言，英法義日俄大使簽署）',
             f"義大利外交部條約集所刊五國宣言前言：1914 年倫敦宣言「{q('tc23', 'a adhéré également le gouvernement japonais en date dii 19 octobre 1915')}」（dii 為 OCR 原樣，原文 du）；本文「{q('tc23', "japonais et russe s'engagent à ne pas eonclure de paix séparée")}」；文末「{q('tc23', 'Fait à Londres, en quintuple originai, le 30 novembre 1915.')}」，簽署人含日本大使「{q('tc23', 'Signé : Inouye')}」。日本是本宣言的簽署方，宣言本身記載日本的加入日；義大利是締約方，條約集是義大利外交部自己出版（A）。"),
        cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 107, pp. 326–327（日本加入 1914-09-05 宣言的換文，1915-10-19）',
             f"換文本身：日本大使覆文「{q('m_no106', 'Japanese Embassy, London, October 19, 1915.')}」，表示日本政府「{q('m_no106', 'full and complète adhérence to the terms of this Déclaration')}」（OCR 原樣）。Martens 是學者編的轉錄彙編（B），只作日期核對。")],
       "起日取日本加入 1914 年倫敦宣言的日期 1915-10-19。Primary 是 1915-11-30 五國宣言（日本大使簽署）前言所記的加入日，見義大利外交部條約集；10-19 換文本身只有 Martens 轉錄（B）作日期核對（README 待拍板 18）。此前 1914-08-23 起的對德作戰另列共同交戰切片（待拍板 4）。迄日未定。",
       "Start = Japan's accession to the 1914 Declaration of London, 1915-10-19, as recited in the five-power declaration of 30 Nov 1915 (signed by the Japanese ambassador), printed in the Italian Foreign Ministry's official treaty collection (A); the 19 Oct exchange of notes itself is only in Martens (B, date check). The earlier period from 1914-08-23 is a separate co-belligerent slice (pending decision 4). End left open.")
slice_('02-entente-7-kingdom-of-romania.json', 'AL1_RO_ENTENTE',
       'kingdom-of-romania', 'entente', '1916-08-17', '1918-03-05',
       [cite('SRC_TRATTATI_IT_23', 'primary', 'No. XI, pp. 412–414（羅馬尼亞與法英義俄同盟條約，布加勒斯特 1916-08-04/17）',
             f"條目標題「{q('tc23', '17 agosto 1916. BUCAREST.')}」；第 1 條法英義俄「{q('tc23', "garantissent l'intégrité territoriale")}」羅馬尼亞；第 2 條「{q('tc23', "La Roumanie s'engage à déclarer la guerre et à attaquer l'Autriche-Hongrie")}」；第 5 條雙方「{q('tc23', "s'engagent à ne pas conclure de paix séparóe ou")}」（OCR 原樣）；文末「{q('tc23', 'Fait en cinq exemplaires à Bucarest le 4-17 aoùt 1916.')}」，羅馬尼亞首相「{q('tc23', 'Iwan Bratianu')}」簽署。義大利是締約方，條約集是義大利外交部自己出版（A）。"),
        cite('SRC_TRATTATI_IT_23', 'date_check', 'No. XII, p. 415（同日軍事協定第 1 條）',
             f"「{q('tc23', "Pour faire suite au traité d'alliance conclu le 4-17 aoùt 1916")}」（aoùt 為 OCR 原樣）。"),
        cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 228, p. 855（布夫泰和平預備條約，1918-03-05）',
             f"迄日依據（只有 B）：「{q('m_no228', 'Ausgefertigt in fûnf fâcher Urschrift in Buftea am 5. Mârz 1918')}」，第 9 條「{q('m_no228', 'Dieser Yertrag tritt sofort in Kraft')}」（OCR 原樣）。Martens 是學者編的轉錄彙編（B）；迄日待查證（README 待拍板 19）。")],
       "起日取 1916-08-17 布加勒斯特同盟條約簽署日（義大利外交部條約集，A）。迄日取 1918-03-05 布夫泰預備和約（簽署即生效；README 決定 6），但這個日期目前只有 Martens 轉錄（B），**待查證**（待拍板 19）。1918-11-10 重新參戰沒有找到 A 級文件，未建切片。",
       "Start = treaty of alliance signed at Bucharest 1916-08-17 (Italian Foreign Ministry treaty collection, A). End = Preliminary Peace of Buftea 1918-03-05 (decision 6), but the end date is supported only by Martens (B) — unverified (pending decision 19). No A source found for re-entry on 1918-11-10.")

# ───────── 03 central ─────────
DUAL_GP = cite('SRC_GROSSE_POLITIK_3', 'primary', 'Nr. 485, pp. 101–103（德奧同盟條約本文）；Nr. 501, p. 118（1879-10-07 電報與編者註）',
            f"第 I 條：一方遭俄國攻擊時「{q('gp3', 'einander mit der gesamten Kriegsmacht Ihrer Reiche beizustehen und')}」並只能共同媾和。Nr. 485 是擬稿，編者註「{q('gp3', 'Da die Vertragsausfertigung vom 7. Oktober wörtlich mit dem unter Nr. 485')}」abgedruckten Entwurf übereinstimmt；Nr. 501「{q('gp3', 'Nr. 47 Berlin, den 7. Oktober 1879')}」：「{q('gp3', 'Prinz Reuß meldet telegraphisch, daß die Unterschrift des Vertrages')}」當天早上完成。")
DUAL_GP2 = cite('SRC_GROSSE_POLITIK_3', 'date_check', 'Nr. 582, pp. 257–258（1883-03-22 延長議定書）',
            f"延長議定書稱該約為「{q('gp3', '7. Oktober 1879 unterzeichneten, am 21. desselben Monats ratifizierten')}」的秘密條約。")
DUAL_RA = cite('SRC_REICHSANZEIGER_1888_30', 'date_check', 'S. 1, amtlicher Teil「Deutsches Reich.」（1888-02-03 Abends）',
            f"官報報頭「{q('ra1888', 'Berlin, Freitag, den 3. Februar, Abends. 1888.')}」：「{q('ra1888', 'Die Regierungen Deutschlands und der österreichisch-ungarischen Monarchie')}」決定公布「{q('ra1888', 'ihres am 7. Oktober 1879 abgeschlossenen Bündnisses entschlossen')}」；第 I 條「{q('ra1888', 'Einander mit der gesammten Kriegsmacht Ihrer Reiche beizustehen')}」；文末「{q('ra1888', 'Geschehen zu Wien, am 7. Oktober 1879.')}」（引文取自 Claude 依掃描的轉寫，見來源註記）。")
DUAL_M = cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 1, pp. 5–7（德奧同盟條約，維也納 1879-10-07）',
            f"第 I 條「{q('m_no1', 'einander mit der gesammten Kriegsmacht ihrer Reiche beizustehen')}」；文末「{q('m_no1', 'Geschehen zu Wien, am 7. October 1879.')}」。Martens 記原刊為 Pribram（第三方轉錄，B）。")
DUAL = [DUAL_GP, DUAL_GP2, DUAL_M]  # DUAL_RA 不送：引文是依掃描人工轉寫、非存檔原文（Tai 2026-11-25 照建議拿掉，待拍板 16）
ZH_DUAL = "**待拍板 2**：依據為 1879 年德奧同盟條約（防禦性、早於本專案期間；1883 年起多次延長）。起日取一戰陣營體系起日 1914-07-28（奧匈對塞爾維亞宣戰），依憲法 §6 一戰判定細則。條約本文 primary 為德國外交部委託出版的《Die Große Politik》Bd. 3（A），日期另以同書 Nr. 582 延長議定書對照。"
EN_DUAL = "Decision 2 (Tai 2026-11-25): basis = Austro-German Dual Alliance of 1879 (defensive; renewed from 1883). Start = 1914-07-28, start of the ww1 camp system. Primary: Die Grosse Politik vol. 3 (published by the German Foreign Office, A); date checked against the 1883 renewal protocol in the same volume (Nr. 582)."
slice_('03-central-1-austria-hungary.json', 'AL1_AH_CENTRAL',
       'austria-hungary', 'central', '1914-07-28', '1918-11-04',
       [*DUAL,
        cite('SRC_FRUS_1919P2', 'primary', 'Doc. 110, pp. 175–178（對奧匈停戰條件，1918-11-03 簽署）',
             f"迄日依據：「{q('p2_110', 'Terms of the Armistice With Austria-Hungary, Signed November 3, 1918')}」；附議定書：敵對行動「{q('p2_110', "at 3 o'clock on November 4 (Central European time)")}」停止（p. 178）。停戰條件本文（本件 A；整冊在來源登記評 B，見待拍板 11）。")],
       ZH_DUAL + "迄日取 Villa Giusti 停戰協定生效日 1918-11-04（11-03 簽署，11-04 15 時停火；待拍板 7）。",
       EN_DUAL + " End = Villa Giusti armistice effective 1918-11-04 (signed 11-03; pending decision 7).")
slice_('03-central-2-german-empire.json', 'AL1_DE_EMP_CENTRAL',
       'german-empire', 'central', '1914-07-28', '1918-11-09',
       [*DUAL,
        cite('SRC_KAUTSKY_3', 'date_check', 'Nr. 733, pp. 183–185（德鄂同盟條約本文）',
             f"德國另與鄂圖曼締約：「{q('kautsky', 'Constantinople, le 2 aoüt 1914')}」（aoüt 為 OCR 原樣）；德國是締約方。")],
       ZH_DUAL + "迄日 1918-11-09 是本政權在資料庫的存續迄日（由 deutsches-reich 接續），依政權期間截斷；1918-11-11 停戰由接續政權簽署（FRUS Paris 1919 II Doc. 1, p. 7），見待拍板 8。",
       EN_DUAL + " End 1918-11-09 = end of this regime in the DB (truncation); the 1918-11-11 armistice was signed by the successor regime (pending decision 8).")
slice_('03-central-3-ottoman-empire.json', 'AL1_OT_CENTRAL',
       'ottoman-empire', 'central', '1914-08-02', '1918-10-31',
       [cite('SRC_KAUTSKY_3', 'primary', 'Nr. 733, pp. 183–185（德鄂同盟條約本文）',
             f"條約本文署「{q('kautsky', 'Constantinople, le 2 aoüt 1914')}」，第 5 條「{q('kautsky', 'entre en vigueur des sa signature')}」（aoüt、des 為 OCR 原樣，原文 août、dès）。"),
        cite('SRC_KAUTSKY_3', 'date_check', 'Nr. 726, p. 180（德國駐君士坦丁堡大使電，1914-08-02）',
             f"「{q('kautsky', 'Therapia, den 2. August 1914')}」電：「{q('kautsky', 'Bündnisvertrag heute nachm. vier Uhr gezeichnet.')}」"),
        cite('SRC_FRUS_1918S1V1', 'primary', 'Doc. 368, p. 441（穆德羅斯停戰條件全文）',
             f"迄日依據：停戰條件「{q('f18_368', 'which took effect from 12 noon, October 31, 1918')}」；編者註：簽署地點日期「{q('f18_368', 'at Port Mudros, Lemnos, Oct. 30, 1918.')}」（本件 A；整冊評 B，見待拍板 11）。")],
       "依憲法 §6 明列的德鄂同盟條約：1914-08-02 簽署即生效。迄日取穆德羅斯停戰協定生效日 1918-10-31（10-30 簽署、10-31 中午生效；待拍板 7）。1914-10-29 實際參戰只作補充。",
       "German–Ottoman treaty of alliance, signed and in force 1914-08-02. End = Mudros armistice effective 1918-10-31 (signed 10-30; pending decision 7). Entry into hostilities on 1914-10-29 is supplementary.")

# ───────── 04 co-belligerent (entente side) ─────────
slice_('04-cobelligerent-1-empire-of-japan.json', 'AL1_JP_COBELL',
       'empire-of-japan', 'co_belligerent', '1914-08-23', '1915-10-19',
       [cite('SRC_FRUS_1914S', 'primary', 'Doc. 315, p. 175（日本天皇宣戰詔書，1914-08-23，日本大使當日遞交國務院）',
             f"詔書：「{q('f14_315', 'We hereby declare war against Germany')}」。"),
        cite('SRC_FRUS_1914S', 'date_check', 'Doc. 314, pp. 174–175（日本外相致駐美大使電）',
             f"「{q('f14_314', 'a state of war exists between Japan and Germany from noon, August 23, 1914')}」。")],
       "**待拍板 4**：日本 1914-08-23 對德宣戰，但到 1915-10-19 才加入倫敦宣言；依憲法 §6「只宣戰、未簽加入文件」者歸共同交戰／合作（站協約國一方）。與 AL1_JP_ENTENTE 相接、不重疊。",
       "Pending decision 4: Japan declared war on Germany on 1914-08-23 but acceded to the Declaration of London only on 1915-10-19; per §6 this period is co-belligerent on the Entente side. Adjoins AL1_JP_ENTENTE.",
       side='entente')
slice_('04-cobelligerent-2-united-states-of-america.json', 'AL1_US_COBELL',
       'united-states-of-america', 'co_belligerent', '1917-04-06', None,
       [cite('SRC_FRUS_1917S1', 'primary', 'Doc. 240, pp. 207–208（總統宣告，1917-04-06）',
             f"威爾遜宣告「{q('f17_240', 'a state of war exists between the United States and the Imperial German')}」。")],
       "憲法 §6 明列：美國只宣戰、未簽同盟或加入文件（以「協約及參戰國」中的參戰國身分作戰），歸共同交戰／合作，站協約國一方。起日＝對德宣戰日 1917-04-06（補充註記，basisEventId 指向既有事件）；1917-12-07 對奧匈宣戰只作補充。迄日未定（待拍板 9）。",
       "Constitution §6 names the US: declared war without signing an alliance/accession document → co-belligerent, Entente side. Start = declaration of war on Germany 1917-04-06 (supplementary note via basisEventId). End left open (pending decision 9).",
       side='entente', basis='EV_US_DE_WAR_1917')
slice_('04-cobelligerent-3-republic-of-china-beiyang.json', 'AL1_CN_COBELL',
       'republic-of-china-beiyang', 'co_belligerent', '1917-08-14', None,
       [cite('SRC_CN_MFA_1917', 'primary', 'No. 12, pp. 13–15（大總統宣戰布告，1917-08-14）；No. 13, p. 15（大總統令）',
             f"布告（外交部英譯）：「{q('cnmfa', 'Therefore, it is hereby declared, that a state of war exists')}」於中國與德、奧匈之間，「{q('cnmfa', "commencing from ten o'clock of this, the 14th day of")}」「{q('cnmfa', 'the 8th month of the 6th year of the Republic of China.')}」；署「{q('cnmfa', '[August 14th 1917.]')}」。同日大總統令：「{q('cnmfa', 'This country is now in a. state of war against Germany and')}」（a. 為 OCR 原樣）。"),
        cite('SRC_FRUS_1917S1', 'date_check', 'Doc. 653, p. 456（美國公使逐字轉發中國外交部照會，1917-08-14）',
             f"照會本文：「{q('f17_653', 'the Chinese Government has therefore declared that a state of war exists')}」，時間為上午 10 時「{q('f17_653', 'of the 14th day, 8th month of the 6th year of the Republic of China')}」。美國公使轉發，第三方紀錄（B），只作日期核對。")],
       "憲法 §6 明列：中國只宣戰、未簽加入文件，歸共同交戰／合作，站協約國一方。起日＝對德、奧匈宣戰日 1917-08-14（民國六年八月十四日上午十時；中國外交部出版的大總統宣戰布告）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（待拍板 9）。",
       "Constitution §6 names China: declared war on Germany and Austria-Hungary on 1917-08-14 without an accession document → co-belligerent, Entente side. No matching event in the DB. End left open (pending decision 9).",
       side='entente')
slice_('04-cobelligerent-4-kingdom-of-serbia.json', 'AL1_RS_COBELL',
       'kingdom-of-serbia', 'co_belligerent', '1914-07-28', None,
       [cite('SRC_FRUS_1918S1V1', 'primary', 'Doc. 828, p. 822（塞爾維亞首相 Pašić 致威爾遜電，國務院 1918-07-28 收）',
             f"「{q('f18_828', 'Just four years ago to-day Austria declared war on Serbia')}」；收文日「{q('f18_828', '[Received July 28, 1918.]')}」。當事政府自己的電報（本件 A；整冊評 B，見待拍板 11）；日期由「四年前的今天」與收文日推得（待拍板 12）。")],
       "**待拍板 12**：塞爾維亞沒有簽倫敦宣言或其他加入文件，被奧匈宣戰而參戰，歸共同交戰／合作，站協約國一方。起日＝奧匈對塞爾維亞宣戰日 1914-07-28（basisEventId 指向既有事件，也是一戰陣營體系起日）。本政權 1915-11-28 至 1918-09-29 在庫裡沒有領土（被佔領），地圖上不顯色。迄日未定。",
       "Pending decision 12: Serbia signed no accession document; at war from Austria-Hungary's declaration on 1914-07-28 → co-belligerent, Entente side (basisEventId = existing event). No territory in the DB 1915-11-28 – 1918-09-29. End left open.",
       side='entente', basis='EV_AH_RS_WAR_1914')

# ═════════ 2026-11-26 第 4 批：保加利亞、只宣戰／被宣戰的國家（README 待拍板 20 起） ═════════
emit('01-source-9-src_neuilly_ca_1920.json', {
  "_placeholder": "SRC_NEUILLY_CA_1920", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "treaty",
    "title": "Treaty of Peace between the Allied and Associated Powers and Bulgaria, and Protocol. Signed at Neuilly-sur-Seine, November 27, 1919（Canada, Sessional Paper No. 42, 1920）",
    "publisher": "J. de Labroquerie Taché, Printer to the King's Most Excellent Majesty, Ottawa（Printed by Order of Parliament）",
    "publishedText": "1920",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/treatyofpeacebet00alliuoft",
    "url": "https://archive.org/details/treatyofpeacebet00alliuoft",
    "catalogId": "Canada Sessional Paper No. 42 (1920), Treaty of Neuilly",
    "grade": "A",
    "gradeBasis": "和約本文，由締約方加拿大的國會下令印行（Printed by Order of Parliament，加拿大全權代表 Perley 簽署），性質同英國敕令文書；保加利亞是當事方，由首相 Stamboliiski 簽署——當事方簽署、締約方政府公布的條約本文。",
    "family": "ca-sessional-papers",
    "note": "1920 年加拿大政府出版品，皇家著作權出版後 50 年，1970 年底屆滿；美國 1929 年前出版亦屬公有領域。2026-11-26 在 archive.org 全文（多倫多大學藏本，_djvu.txt 機器 OCR）核對：前言記保加利亞 1915-10-11 對塞爾維亞開啟敵對行動、戰爭由德國與奧匈、土耳其、保加利亞結盟進行、1918-09-29 應保加利亞政府請求給予停戰；Art. 62、63 以 1915-10-11 為條約失效起點；Art. 121。英國 Treaty Series 1920 No. 5 本 archive.org 沒有掃描。OCR 有錯字（(Serbia、tbe、Austria-iruiitfary 等），引文照 OCR 逐字抄錄。"
  }})

slice_('04-cobelligerent-5-tsardom-of-bulgaria.json', 'AL1_BG_COBELL',
       'tsardom-of-bulgaria', 'co_belligerent', '1915-10-11', '1918-09-29',
       [cite('SRC_NEUILLY_CA_1920', 'primary', '前言（英文欄，書名頁後）；Art. 62–63；Art. 121',
             f"保加利亞簽署的和約前言：戰爭起於「{q('bg_neuilly', 'hostilities opened by Bulgaria against (Serbia on October 11, 1915,')}」（(Serbia 為 OCR 原樣），並「{q('bg_neuilly', 'by Germany in alliance with Austria')}」「{q('bg_neuilly', 'with Turkey and with Bulgaria,')}」進行；Art. 62、63 把保加利亞與摩洛哥、埃及的條約「{q('bg_neuilly', 'regarded as abrogated as from October 11, 1915.')}」；Art. 121「{q('bg_neuilly', 'Bulgaria recognises that, by joining in the war of aggression which Germany and')}」奧匈。迄日：「{q('bg_neuilly', 'an Armistice was granted to Bulgaria on September 29,')}」1918。簽署「{q('bg_neuilly', 'AL. STAMBOLIISKI.')}」；加拿大國會印行「{q('bg_neuilly', 'PRINTED BY ORDER OF PARLIAMENT')}」（A）。"),
        cite('SRC_FRUS_1919P2', 'date_check', 'Doc. 162, pp. 241–242（薩洛尼卡停戰協定本文，1918-09-29）',
             f"迄日核對：「{q('p2_162', 'The Bulgarian Armistice Convention, Signed September 29, 1918')}」；條款要求「{q('p2_162', 'cessation of every relation between Bulgaria and her former allies')}」。停戰協定本文（本件 A；整冊評 B，見決定 11）；停火令於簽署時下達，依決定 7 取 09-29。")],
       "**README 待拍板 20**：1915-09-06 德保同盟條約與軍事協定找不到 A 級本文（README 缺口），不能建同盟國（central）切片。改依保加利亞自己簽署的 Neuilly 和約（加拿大國會印行，A）：前言記保加利亞 1915-10-11 對塞爾維亞開啟敵對行動、與德奧土結盟作戰，歸共同交戰／合作，站同盟國一方。起日 1915-10-11 是和約記的開戰日；常見的 10-14 宣戰日只有 B（README 待拍板 21）。迄日＝薩洛尼卡停戰 1918-09-29（簽署即停火，決定 7）。開發庫事件「保加利亞進攻塞爾維亞，保加利亞參戰」記為 10-14，與起日不同，basisEventId 留空。",
       "Pending decision 20: no A text found for the German–Bulgarian alliance of 1915-09-06, so no Central Powers slice. Instead, per the Treaty of Neuilly signed by Bulgaria (printed by order of the Canadian Parliament, A): hostilities opened by Bulgaria against Serbia on 1915-10-11, war conducted by Germany in alliance with Austria-Hungary, Turkey and Bulgaria → co-belligerent, Central side. End = Salonika armistice 1918-09-29 (decision 7). The 10-14 declaration date has only B sources (pending decision 21); the DB event dated 10-14 is not linked.",
       side='central')

emit('01-source-10-src_cd7627.json', {
  "_placeholder": "SRC_CD7627", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Diplomatic Correspondence respecting the War, published by the Belgian Government（Miscellaneous No. 12 (1914), Cd. 7627）",
    "publisher": "His Majesty's Stationery Office, London（Harrison and Sons；Presented to both Houses of Parliament by Command of His Majesty）",
    "publishedText": "1914",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/diplomaticcorres00grea",
    "url": "https://archive.org/details/diplomaticcorres00grea",
    "catalogId": "Cd. 7627（Miscellaneous No. 12, 1914）",
    "grade": "A",
    "gradeBasis": "英國政府向國會提出的敕令文書，以法文原文與英譯對照全文翻印比利時外交部自己出版的灰皮書；所引 No. 40 是比利時外長 Davignon 自己發出的照會——當事政府的原始文件，經同盟國政府官方刊行（比照 Cmd. 671；README 待拍板 22）。",
    "family": "uk-command-papers",
    "note": "1914 年皇家著作權出版品，保護期 50 年，1964 年底屆滿；美國 1929 年前出版亦屬公有領域。2026-11-26 在 archive.org 全文（State Library of Pennsylvania 藏本，_djvu.txt 機器 OCR）核對：p. 38 No. 40（1914-08-04，德軍今晨入境）、p. 28 No. 31（同日比利時不再承認德國公使）、p. 39 No. 43（1914-08-05）。比利時原版《Correspondance diplomatique relative à la guerre de 1914》archive.org 沒有掃描。OCR 有錯字，引文照 OCR 逐字抄錄。"
  }})
emit('01-source-11-src_plain_speaking_pt_1917.json', {
  "_placeholder": "SRC_PLAIN_SPEAKING_PT_1917", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Republic of Portugal. Plain Speaking: Reasons for the Military Intervention of Portugal in the European War（Abridged from a report published in the Diario do Governo, No. 9, Series I, of 17th January, 1917）",
    "authors": "Portugal. Conselho de Ministros（Presidency of the Ministry, 17 January 1917）",
    "publisher": "Eyre & Spottiswoode, London（printer）",
    "publishedText": "1917",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/plainspeakingrea00port",
    "url": "https://archive.org/details/plainspeakingrea00port",
    "catalogId": "Plain Speaking（Portugal, Conselho de Ministros, 1917）",
    "grade": "A",
    "gradeBasis": "葡萄牙政府自己的文告（A MESSAGE FROM THE GOVERNMENT），由內閣署名，節譯自 1917-01-17《Diário do Governo》第 9 號刊出的政府報告——當事政府自己的出版品；但為英文節本，只有印刷商、沒有出版機關（README 待拍板 23）。",
    "family": "pt-governo",
    "note": "1917 年政府出版品，美國 1929 年前出版屬公有領域，著作權已屆滿。2026-11-26 在 archive.org 全文（UNC Greensboro 一戰小冊藏本，_djvu.txt 機器 OCR）核對：p. 20 德國照會「bearing date 9th March 1916」、pp. 22–23、開頭一節。《Diário do Governo》原件：diariodarepublica.pt 是單頁應用，取不到 1916、1917 年的內容；葡萄牙外交部 1920 年《Livro Branco》archive.org 沒有掃描。OCR 有錯字（gth、19 16、17tli），引文照 OCR 逐字抄錄。"
  }})
emit('01-source-12-src_mre_br_1918.json', {
  "_placeholder": "SRC_MRE_BR_1918", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Relatorio apresentado ao Presidente da Republica dos Estados Unidos do Brasil pelo Ministro de Estado das Relações Exteriores, comprehendendo o periodo de 1 de Maio de 1917 a 3 de Maio de 1918（Vol. I Exposição e Annexos；Vol. II Annexo especial）",
    "authors": "Brasil. Ministerio das Relações Exteriores",
    "publisher": "Imprensa Nacional, Rio de Janeiro",
    "publishedText": "1920",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/RelatoriosdoItamaraty",
    "url": "https://archive.org/details/RelatoriosdoItamaraty",
    "catalogId": "MRE Relatório 1918, vol. I／vol. II Annexo especial",
    "grade": "A",
    "gradeBasis": "巴西外交部向總統提出、國家印刷局印行的年度報告：vol. I 刊巴西自己的 Decreto n. 3.361（當事政府的法令，A）；vol. II 逐字刊出古巴國務院、巴拿馬外交部主動致巴西政府的照會原文（當事方自己發出的照會，比照 FRUS 刊當事方致美照會＝A；README 待拍板 24）。",
    "family": "br-mre-relatorio",
    "note": "1920 年巴西政府出版品，美國 1929 年前出版屬公有領域；archive.org 由 FUNAG／CHDD 上傳，標 Public Domain Mark。2026-11-26 在 archive.org 全文（_djvu.txt 機器 OCR）核對：vol. I Exposição pp. 90–92 與 Annexo C p. 4 Decreto n. 3.361（1917-10-26）；vol. II N. 176 pp. 197–199 巴拿馬照會 No. 3313（1917-11-26）及附件 Ley 61；N. 178、N. 180 pp. 203–204 古巴照會。OCR 有錯字（ITabana、Garat 等），引文照 OCR 逐字抄錄。"
  }})
emit('01-source-13-src_recopilacion_gt_1918.json', {
  "_placeholder": "SRC_RECOPILACION_GT_1918", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Recopilación de las Leyes de la República de Guatemala, 1918–1919, Tomo XXXVII",
    "authors": "Coleccionadas por Rosendo P. Méndez",
    "publisher": "Tipografía Nacional, Guatemala",
    "publishedText": "1925",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/recopilacinde37unseguat",
    "url": "https://archive.org/details/recopilacinde37unseguat",
    "catalogId": "Recopilación de las Leyes de Guatemala, t. XXXVII（1918–1919）",
    "grade": "A",
    "gradeBasis": "瓜地馬拉國家印刷局（Tipografía Nacional）逐年印行的國家法令彙編，刊出立法議會 Decreto número 976 全文與行政機關的公布令——當事政府的法令本文（國家級官方法令集）。",
    "family": "gt-recopilacion-leyes",
    "note": "1925 年瓜地馬拉政府出版品，美國 1929 年前出版屬公有領域；archive.org 標 NOT_IN_COPYRIGHT。2026-11-26 在 archive.org 全文（_djvu.txt 機器 OCR）核對：Decreto número 976，立法議會 1918-04-20 通過（「el veinte de abril」），總統 1918-04-23 公布（「veintitrés de abril」）。OCR 沒有頁碼，以法令號定位。"
  }})
emit('01-source-14-src_oeu_dokumente_1923.json', {
  "_placeholder": "SRC_OEU_DOKUMENTE_1923", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Diplomatische Aktenstücke zur Vorgeschichte des Krieges 1914. Die Österreichisch-Ungarischen Dokumente zum Kriegsausbruch, Teil III",
    "authors": "Herausgegeben vom Staatsamt für Äußeres in Wien",
    "publisher": "National-Verlag, Berlin（1919 年版之再版）",
    "publishedText": "1923",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/diplomatischeakt1914aust",
    "url": "https://archive.org/details/diplomatischeakt1914aust",
    "catalogId": "Österr.-ung. Dokumente zum Kriegsausbruch, Teil III（1923）",
    "grade": "A",
    "gradeBasis": "奧地利外交部（Staatsamt für Äußeres）自己公開的奧匈外交部檔案；所引 Nr. 158 是奧匈駐采蒂涅公使的電報。對蒙特內哥羅而言是對手方出處，單獨只能待查證（source-rules §5；README 待拍板 26）。",
    "family": "at-staatsamt-aeusseres",
    "note": "美國 1929 年前出版屬公有領域。2026-11-26 在 archive.org 全文（BYU 藏本，_djvu.txt 機器 OCR）核對 Teil III p. 128 Nr. 158；OCR 漏掉文件標題列，標題依頁面影像只記在摘錄檔頭，不作引文。"
  }})
emit('01-source-15-src_montenegro_mae_1921.json', {
  "_placeholder": "SRC_MONTENEGRO_MAE_1921", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Le rôle de la France dans l'annexion forcée du Monténégro（Documents officiels publiés par le Ministère des Affaires Etrangères du Monténégro）",
    "authors": "Monténégro. Ministère des Affaires Etrangères",
    "publisher": "Imprimerie A. Manuce, Rome",
    "publishedText": "1921",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/leroledelafranc00mont",
    "url": "https://archive.org/details/leroledelafranc00mont",
    "catalogId": "Monténégro MAE, Le rôle de la France…（1921）",
    "grade": "A",
    "gradeBasis": "蒙特內哥羅王國（流亡政府）外交部自己出版的文件集與說帖——當事政府的出版品；但是事後的政治說帖，書中對宣戰日自相矛盾（p. 12 記 8 月 7 日、p. 120 記 8 月 8 日）。",
    "family": "me-mae",
    "note": "1921 年出版，美國 1929 年前出版屬公有領域；archive.org 標 NOT_IN_COPYRIGHT。2026-11-26 在 archive.org 全文（UC 藏本，_djvu.txt 機器 OCR）核對 pp. 12、48–49、120。"
  }})

slice_('04-cobelligerent-6-kingdom-of-belgium.json', 'AL1_BE_COBELL',
       'kingdom-of-belgium', 'co_belligerent', '1914-08-04', None,
       [cite('SRC_CD7627', 'primary', 'No. 40, p. 38（比利時外長 Davignon 致英法俄駐布魯塞爾公使，1914-08-04）',
             f"致「{q('be_cd7627', 'French, and Russian Ministers at Brussels.')}」，「{q('be_cd7627', 'Brussels, August 4, 1914.')}」：「{q('be_cd7627', 'regret to have to announce to your Excellency that this morning')}」「{q('be_cd7627', 'the armed forces of Germany entered Belgian territory in.')}」「{q('be_cd7627', 'violation of treaty engagements.')}」（in. 為 OCR 原樣）。比利時政府自己的照會，英國敕令文書全文翻印（README 待拍板 22）。"),
        cite('SRC_CD7627', 'date_check', 'No. 31, p. 28（1914-08-04，比利時外長致德國公使）；No. 43, p. 39（1914-08-05）',
             f"同日比利時對德國公使：「{q('be_cd7627', 'the Belgian Government are. unable to recognise your diplomatic status')}」；次日通電：「{q('be_cd7627', 'Belgium, whose territory had been invaded since the morning, should')}」。")],
       "比利時沒有簽 1914 年倫敦宣言或其他加入文件，因德軍入侵而參戰，比照塞爾維亞（決定 12）歸共同交戰／合作，站協約國一方。起日＝德軍入境日 1914-08-04（比利時外長當日照會）；basisEventId 指向既有事件「德軍入侵比利時」。依據是比利時灰皮書的英國敕令文書翻印本（README 待拍板 22）。迄日未定（決定 9）。",
       "Belgium signed no accession document; at war from the German invasion on 1914-08-04 (Belgian Foreign Minister's note of that day, Belgian Grey Book as reprinted in UK Cd. 7627; pending decision 22) → co-belligerent, Entente side, as Serbia (decision 12). End left open.",
       side='entente', basis='EV_DE_BE_INVASION_1914')
slice_('04-cobelligerent-7-portuguese-republic.json', 'AL1_PT_COBELL',
       'portuguese-republic', 'co_belligerent', '1916-03-09', None,
       [cite('SRC_PLAIN_SPEAKING_PT_1917', 'primary', 'p. 20；pp. 22–23；開頭一節（頁碼未印出）',
             f"葡萄牙內閣文告：「{q('pt_plain', 'On the gth of March 19 16 Germany declared war upon Portugal.')}」（gth、19 16 為 OCR 原樣）；德國的「{q('pt_plain', 'communication took the form of a Note declaring war, bearing date 9th March 1916')}」；「{q('pt_plain', 'War with Germany was thus declared.')}」節譯自「{q('pt_plain', 'No. 9, Series I, of 17tli January, 1917.')}」《Diário do Governo》（README 待拍板 23）。"),
        cite('SRC_FRUS_1916S', 'date_check', 'Doc. 12, p. 18（美國駐葡萄牙公使電，1916-03-09）',
             f"「{q('f16_12', 'itself at war with Portugal.')}」美國公使電報，第三方紀錄（B），只作日期核對。")],
       "葡萄牙沒有簽倫敦宣言或其他加入文件，被德國宣戰而參戰，比照塞爾維亞（決定 12）歸共同交戰／合作，站協約國一方。起日＝德國宣戰照會日 1916-03-09（葡萄牙政府文告）；basisEventId 指向既有事件「德國對葡萄牙宣戰」。依據是葡萄牙政府文告的英文節本（README 待拍板 23）。迄日未定（決定 9）。",
       "Portugal signed no accession document; at war from Germany's declaration of 1916-03-09 (Portuguese government's message, English abridgement; pending decision 23) → co-belligerent, Entente side (decision 12). End left open.",
       side='entente', basis='EV_DE_PT_WAR_1916')
slice_('04-cobelligerent-8-brazil.json', 'AL1_BR_COBELL',
       'brazil', 'co_belligerent', '1917-10-26', None,
       [cite('SRC_MRE_BR_1918', 'primary', 'vol. I, Exposição pp. 90–92；Annexo C「Leis, decretos e circulares」p. 4（Decreto n. 3.361）',
             f"「{q('br1918a', 'Decreto n. 3.361 — de 26 de Outubro de 1917')}」：「{q('br1918a', 'Fica reconhecido e proclamado o estado de')}」「{q('br1918a', 'guerra iniciado pelo Império Allemão contra o Brasil e autori')}」zado…；署「{q('br1918a', 'Rio de Janeiro, 26 de Outubro de 1917, 96° da Indepen')}」dência。總統咨文日期「{q('br1918a', 'Palacio da Presidência, Rio de Janeiro, 25 de Outubro de')}」1917。巴西外交部自己出版，刊巴西自己的法令（A）。"),
        cite('SRC_FRUS_1917S1', 'date_check', 'Doc. 516, p. 352（美國大使電，1917-10-26）',
             f"「{q('f17_516', 'Rio de Janeiro, October 26, 1917, 6 p.m.')}」：「{q('f17_516', 'A state of war between Brazil and the German Empire, provoked by the latter,')}」國會決議當日通過。美國大使電報，第三方紀錄（B），只作日期核對。")],
       "憲法 §6 明列：巴西只宣戰、未簽加入文件，歸共同交戰／合作，站協約國一方。起日＝Decreto n. 3.361（1917-10-26，國會決議、總統批准）承認並宣告與德國的戰爭狀態；巴西外交部 1918 年年報（A）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（決定 9）。",
       "Constitution §6 names Brazil: Decree No. 3,361 of 1917-10-26 recognised and proclaimed the state of war begun by Germany (Brazilian Foreign Ministry annual report, A) → co-belligerent, Entente side. No matching DB event. End left open.",
       side='entente')
slice_('04-cobelligerent-9-cuba.json', 'AL1_CU_COBELL',
       'cuba', 'co_belligerent', '1917-04-07', None,
       [cite('SRC_MRE_BR_1918', 'primary', 'vol. II Annexo especial, N. 180, p. 204（古巴國務院致巴西公使照會 N. 219，1917-04-07）',
             f"「{q('br1918b', 'Republica de Cuba — Secretaria de Estado — N. 219 —')}」「{q('br1918b', 'ITabana, Abril 7 de 1917.')}」（OCR 原樣）：「{q('br1918b', 'Congreso de la República con esta fecha ha acordado y el')}」「{q('br1918b', 'Senor Presidente ha proclamado, que existe un estado de guerra')}」與德國之間。古巴政府自己發出的照會，刊在巴西外交部年報（README 待拍板 24）。"),
        cite('SRC_MRE_BR_1918', 'date_check', 'vol. II Annexo especial, N. 178, p. 203（古巴駐巴西使館照會 n. 12，1917-04-09）',
             f"「{q('br1918b', 'Legación de Cuba — • Rio de Janeiro — Nota n. 12 — 9 de')}」：「{q('br1918b', 'dente de la República proclamo que un estado de guerra existo')}」「{q('br1918b', 'entre la República de Cuba y el Gobierno Imperial Alcmán.')}」（OCR 原樣）。")],
       "古巴沒有簽加入文件，只宣戰，依憲法 §6 歸共同交戰／合作，站協約國一方。起日＝1917-04-07，國會當日決議、總統當日宣告與德國處於戰爭狀態（古巴國務院致巴西照會，刊巴西外交部年報；README 待拍板 24）。1917-12-16 對奧匈宣戰只作補充（FRUS 1917 S1 Doc. 583）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（決定 9）。",
       "Cuba declared a state of war with Germany on 1917-04-07 (Cuban State Secretariat's note to the Brazilian Legation, printed in the Brazilian Foreign Ministry's report; pending decision 24) → co-belligerent, Entente side. End left open.",
       side='entente')
slice_('04-cobelligerent-10-panama.json', 'AL1_PA_COBELL',
       'panama', 'co_belligerent', '1917-04-07', None,
       [cite('SRC_MRE_BR_1918', 'primary', 'vol. II Annexo especial, N. 176, pp. 197–199（巴拿馬外交部長致巴西外長照會 No. 3313，1917-11-26）；附件 Ley 61 de 1917, pp. 199–201',
             f"「{q('br1918b', 'N°. 3313 — Panamá, noviemhro 2(i de 1917.')}」（OCR 原樣）：國民議會 11 月 7 日決議承認「{q('br1918b', 'el estado de guerra existente entre la República de Panama y')}」「{q('br1918b', 'el Império Alemán desde el 7 de abril, fecha de la Proclama')}」presidencial；署名「{q('br1918b', 'Narciso Garat.')}」（OCR 原樣，原文 Garay）。附件 Ley 61：「{q('br1918b', 'Considerando que desde el día 7 de abril último la nación')}」「{q('br1918b', 'se halla on estado do guerra con el Império alcmán')}」。巴拿馬政府自己發出的照會（README 待拍板 24）。")],
       "巴拿馬沒有簽加入文件，依憲法 §6 歸共同交戰／合作，站協約國一方。起日 1917-04-07：總統當日宣告與美國合作防衛運河；巴拿馬國民議會 1917-11-07 決議與 Ley 61 回溯承認自 4 月 7 日起與德國處於戰爭狀態（巴拿馬外交部致巴西照會；README 待拍板 24）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（決定 9）。",
       "Panama: the National Assembly's resolution of 1917-11-07 and Law 61 recognised a state of war with Germany from 1917-04-07, the date of the presidential proclamation (Panamanian Foreign Minister's note to Brazil; pending decision 24) → co-belligerent, Entente side. End left open.",
       side='entente')
slice_('04-cobelligerent-11-guatemala.json', 'AL1_GT_COBELL',
       'guatemala', 'co_belligerent', '1918-04-20', None,
       [cite('SRC_RECOPILACION_GT_1918', 'primary', 'Decreto número 976（立法議會 1918-04-20，總統 1918-04-23 公布）',
             f"「{q('gt_rec', 'Decreto número 976')}」，「{q('gt_rec', 'La Asamblea Legislativa de la República de Guatemala')}」：第 1 條「{q('gt_rec', 'Guatemala asume la misma actitud beligerante de los Estados Unidos con')}」「{q('gt_rec', 'el Imperio Alemán.')}」；「{q('gt_rec', 'Guatemala, el veinte de abril de mil novecientos diez y ocho.')}」；行政機關「{q('gt_rec', 'Palacio del Poder Ejecutivo: Guatemala, veintitrés de')}」「{q('gt_rec', 'abril de mil novecientos diez y ocho.')}」「{q('gt_rec', 'Publíquese y cúmplase.')}」（README 待拍板 25）。"),
        cite('SRC_FRUS_1918S1V1', 'date_check', 'Doc. 637, p. 685（瓜地馬拉公使致國務卿，轉發總統電，1918-04-21）',
             f"「{q('f18_637', 'On the date of this day I received from the President of Guatemala a cablegram')}」：「{q('f18_637', 'By a decree of this day of the National Legislative Assembly, Guatemala')}」「{q('f18_637', 'assumes the same attitude of belligerency as the United States toward')}」德國。當事政府的照會（本件 A；整冊評 B，見決定 11）。")],
       "瓜地馬拉沒有簽加入文件，依憲法 §6 歸共同交戰／合作，站協約國一方。起日取立法議會通過 Decreto 976 的 1918-04-20（宣戰權屬立法議會；總統電報「a decree of this day」，公使 4 月 21 日收到，與之相符）；總統 04-23 公布只作補充（README 待拍板 25）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（決定 9）。",
       "Guatemala: Legislative Decree No. 976 (passed 1918-04-20, promulgated 04-23; official law collection, A) assumed the same belligerent attitude as the US toward Germany → co-belligerent, Entente side. Start 04-20 (pending decision 25). End left open.",
       side='entente')
slice_('04-cobelligerent-12-kingdom-of-montenegro.json', 'AL1_ME_COBELL',
       'kingdom-of-montenegro', 'co_belligerent', '1914-08-05', '1918-11-26',
       [cite('SRC_OEU_DOKUMENTE_1923', 'primary', 'Teil III, p. 128, Nr. 158（奧匈駐采蒂涅公使 Otto 致 Berchtold，Gravosa 1914-08-06）',
             f"「{q('me_oeu', 'mir am 5. 1. M. um 5*/2 Uhr nachmittags zugestellte')}」「{q('me_oeu', 'montenegrinische Note besagt in Kürze')}」：蒙特內哥羅「{q('me_oeu', 'der serbischen Sache zu den Waffen zu greifen.')}」，並「{q('me_oeu', 'Erklärung namens des Königs, daß meine Mission in Cetinje beendet.')}」（OCR 原樣）。對手方出處，單獨只能待查證（README 待拍板 26）。"),
        cite('SRC_MONTENEGRO_MAE_1921', 'date_check', 'p. 12；p. 120',
             f"蒙特內哥羅外交部自己的說帖：p. 12「{q('me_mae', "il s'est rangé spontanément, dès le 7 Août 1914,")}」「{q('me_mae', 'la guerre aux Puissances Centrales.')}」；p. 120「{q('me_mae', "Il déclarait officiellement la guerre à l' Autriche-Hongrie le")}」「{q('me_mae', "8 Août 1914 et quelques jours après à l'Allemagne.")}」——與奧方的 8 月 5 日**說法衝突**，書中自身也不一致。")],
       "**README 待拍板 26**：蒙特內哥羅沒有簽加入文件，對奧匈開戰，歸共同交戰／合作，站協約國一方。起日 1914-08-05 依奧方當時電報（蒙方照會 8 月 5 日下午送達）；蒙方 1921 年說帖記 8 月 7 日或 8 日，說法衝突並列，待查證。迄日 1918-11-26 是本政權在資料庫的存續迄日（波德戈里察議會），依政權期間截斷。開發庫事件「奧匈帝國與蒙特內哥羅開戰」記 1914-08-09（奧匈宣戰日），與起日不同，basisEventId 留空。",
       "Pending decision 26: Montenegro at war with Austria-Hungary; start 1914-08-05 per the Austro-Hungarian minister's contemporary telegram (adversary source → unverified); Montenegro's own 1921 memorandum gives 7 or 8 August (conflicting). End = end of this regime in the DB (truncation).",
       side='entente')
slice_('04-cobelligerent-13-haiti.json', 'AL1_HT_COBELL',
       'haiti', 'co_belligerent', '1918-07-12', None,
       [cite('SRC_FRUS_1918S1V1', 'primary', 'Doc. 672, pp. 708–709（海地公使 Ménos 致國務卿照會，1918-07-15）',
             f"「{q('f18_672', 'has declared, on the report of the Executive branch, that a state of war exists')}」「{q('f18_672', 'between the Republic of Haiti and the Empire of Germany as from July 12 instant.')}」當事政府的照會（本件 A；整冊評 B，見決定 11）。"),
        cite('SRC_FRUS_1918S1V1', 'date_check', 'Doc. 673, p. 709（代理國務卿覆文，1918-07-17）',
             f"「{q('f18_673', 'of Haiti and the German Empire, commencing July 12 current')}」（美方覆文，B）。")],
       "依決定 13 暫不送出：海地宣戰照會有 A，但開發庫的 haiti 政權在 1915-07-28 至 1934-08-01 沒有領土紀錄，當時是 us-occupation-of-haiti。請求先備好，政權問題決定後再解除暫緩。",
       "Held per decision 13 (regime question under US occupation).",
       side='entente')

phs = [json.load(open(os.path.join(REQ, f)))['_placeholder'] for f in files]
assert len(phs) == len(set(phs)), 'duplicate placeholder'
print(len(files), 'files written; all quotes verified; held:', held)
