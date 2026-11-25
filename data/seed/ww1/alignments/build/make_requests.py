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
}.items()}


def q(key, quote):
    assert len(quote) <= 80, (len(quote), quote)
    assert norm(quote) in TEXT[key], f'quote not found in {key}: {quote}'
    return quote


files = []


# 2026-11-25 Tai「照建議」後暫緩：primary 只有 Martens（第三方彙編轉錄，依 source-rules 記 B，不到陣營 A），
# 或 primary 是美國公使轉發（第三方當時官方紀錄，B）。找到 A 級原件再補。
HOLD = ('02-entente-6-empire-of-japan', '02-entente-7-kingdom-of-romania',
        '03-central-1-austria-hungary', '03-central-2-german-empire',
        '04-cobelligerent-1-empire-of-japan', '04-cobelligerent-3-republic-of-china-beiyang')
held = []


def decided(t):
    # README 的「待拍板」已由 Tai 2026-11-25 回覆「照建議」；寫進庫的註記改成已決。
    t = t.replace('README 待拍板', '待拍板')
    t = re.sub(r'待拍板 (\d+)\*?\*?：', r'README 決定 \1（Tai 2026-11-25 照建議）：', t)
    t = re.sub(r'(?<!README )待拍板 (\d+)', r'README 決定 \1（Tai 2026-11-25 照建議）', t)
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
       [cite('SRC_MARTENS_NRG3_X', 'primary', 'No. 107, pp. 326–327（日本加入 1914-09-05 宣言的換文，1915-10-19）',
             f"日本大使覆文「{q('m_no106', 'Japanese Embassy, London, October 19, 1915.')}」，表示日本政府「{q('m_no106', 'full and complète adhérence to the terms of this Déclaration')}」（complète、Déclaration 為 OCR 原樣）。Martens 註原刊為英國 Treaty Series 1915。"),
        cite('SRC_MARTENS_NRG3_X', 'date_check', 'No. 108, p. 328',
             f"五國宣言重述：「{q('m_no106', 'a adhéré également le gouvernement japonais en date du 19 octobre 1915')}」。")],
       "起日取日本加入 1914 年倫敦宣言的換文日 1915-10-19。此前 1914-08-23 起的對德作戰另列共同交戰切片（待拍板 4）。迄日未定。Primary 只有 Martens（待拍板 10）。",
       "Start = Japan's accession to the 1914 Declaration of London by exchange of notes, 1915-10-19. The earlier period from 1914-08-23 is a separate co-belligerent slice (pending decision 4). End left open.")
slice_('02-entente-7-kingdom-of-romania.json', 'AL1_RO_ENTENTE',
       'kingdom-of-romania', 'entente', '1916-08-17', '1918-03-05',
       [cite('SRC_MARTENS_NRG3_X', 'primary', 'No. 112, pp. 342–343（羅馬尼亞與英法義俄同盟條約，布加勒斯特 1916-08-04/17）',
             f"第 1 條英法義俄「{q('m_no112', "garantissent l'intégrité territoriale du royaume de Roumanie")}」；第 5 條雙方「{q('m_no112', "s'engagent à ne pas conclure de paix")}」；同日軍事協定「{q('m_no112', "Pour faire suite au traité d'alliance conclu le 4/17 août 1916")}」。Martens 記原刊為「{q('m_no112', 'Le Temps du 4 féviier 1919')}」（報紙；féviier 為 OCR 原樣）。"),
        cite('SRC_MARTENS_NRG3_X', 'primary', 'No. 228, p. 855（布夫泰和平預備條約，1918-03-05）',
             f"迄日依據：「{q('m_no228', 'Ausgefertigt in fûnf fâcher Urschrift in Buftea am 5. Mârz 1918')}」，第 9 條「{q('m_no228', 'Dieser Yertrag tritt sofort in Kraft')}」（OCR 原樣）。條約前言另記 Focșani 停戰協定「{q('m_no228', 'der zu Focsani am 9. Dezember 1917 unterzeichnete')}」已於 1918-03-02 廢止、03-05 中午失效。")],
       "**待拍板 6、10**：起日取 1916-08-17 同盟條約簽署日。迄日草稿取 1918-03-05 布夫泰預備和約（簽署即生效）；選項另有 1917-12-09 Focșani 停戰（後被廢止）、1918-05-07 布加勒斯特和約（Martens 註「Non ratifié」，未批准）。1918-11-10 重新參戰沒有找到 A 級宣戰文件，未建切片。",
       "Pending decisions 6, 10: start = treaty of alliance 1916-08-17. Draft end = Preliminary Peace of Buftea 1918-03-05 (in force on signature); alternatives: Focșani armistice 1917-12-09 (later denounced) or Treaty of Bucharest 1918-05-07 (never ratified). No A source found for re-entry on 1918-11-10.")

# ───────── 03 central ─────────
DUAL = cite('SRC_MARTENS_NRG3_X', 'primary', 'No. 1, pp. 5–7（德奧同盟條約，維也納 1879-10-07）',
            f"第 I 條：一方遭俄國攻擊時雙方「{q('m_no1', 'einander mit der gesammten Kriegsmacht ihrer Reiche beizustehen')}」並只能共同媾和；文末「{q('m_no1', 'Geschehen zu Wien, am 7. October 1879.')}」。Martens 記原刊為 Pribram, Die politischen Geheimverträge Österreich-Ungarns I。")
ZH_DUAL = "**待拍板 2**：依據為 1879 年德奧同盟條約（防禦性、早於本專案期間）。起日草稿取 1914-07-28（一戰陣營體系的起日＝奧匈對塞爾維亞宣戰）；選項另有德國取 1914-08-01 對俄宣戰、或取資料起點 1908-01-01。"
EN_DUAL = "Pending decision 2: basis = Austro-German Dual Alliance of 1879 (defensive, predates the project period). Draft start = 1914-07-28 (start of the ww1 camp system); alternatives: 1914-08-01 for Germany, or the data start 1908-01-01."
slice_('03-central-1-austria-hungary.json', 'AL1_AH_CENTRAL',
       'austria-hungary', 'central', '1914-07-28', '1918-11-04',
       [DUAL,
        cite('SRC_FRUS_1919P2', 'primary', 'Doc. 110, pp. 175–178（對奧匈停戰條件，1918-11-03 簽署）',
             f"迄日依據：「{q('p2_110', 'Terms of the Armistice With Austria-Hungary, Signed November 3, 1918')}」；附議定書：敵對行動「{q('p2_110', "at 3 o'clock on November 4 (Central European time)")}」停止（p. 178）。停戰條件本文（本件 A；整冊在來源登記評 B，見待拍板 11）。")],
       ZH_DUAL + "迄日取 Villa Giusti 停戰協定生效日 1918-11-04（11-03 簽署，11-04 15 時停火；待拍板 7）。",
       EN_DUAL + " End = Villa Giusti armistice effective 1918-11-04 (signed 11-03; pending decision 7).")
slice_('03-central-2-german-empire.json', 'AL1_DE_EMP_CENTRAL',
       'german-empire', 'central', '1914-07-28', '1918-11-09',
       [DUAL,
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
       [cite('SRC_FRUS_1917S1', 'primary', 'Doc. 653, p. 456（美國公使逐字轉發中國外交部照會，1917-08-14）',
             f"照會本文：「{q('f17_653', 'the Chinese Government has therefore declared that a state of war exists')}」對德、奧匈，時間為上午 10 時「{q('f17_653', 'of the 14th day, 8th month of the 6th year of the Republic of China')}」。照會是中國政府自己的文書，FRUS 逐字刊出（本件評 A 的理由；若 Tai 認為轉發即算第三方紀錄則為 B，見待拍板 11）。")],
       "憲法 §6 明列：中國只宣戰、未簽加入文件，歸共同交戰／合作，站協約國一方。起日＝對德、奧匈宣戰日 1917-08-14（民國六年八月十四日上午十時）。開發庫沒有這場宣戰的事件，basisEventId 留空。迄日未定（待拍板 9）。",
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
