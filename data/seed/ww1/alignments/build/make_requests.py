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
HOLD = ('01-source-6-src_reichsanzeiger',)  # 羅馬尼亞依待拍板 19 (a) 解除暫緩（Tai 2026-11-26 照建議），迄日標待查證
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

phs = [json.load(open(os.path.join(REQ, f)))['_placeholder'] for f in files]
assert len(phs) == len(set(phs)), 'duplicate placeholder'
print(len(files), 'files written; all quotes verified; held:', held)
