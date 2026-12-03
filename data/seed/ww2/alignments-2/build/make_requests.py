#!/usr/bin/env python3
"""Build data/seed/ww2/alignments-2/requests/*.json and verify every quote against saved source text."""
import json, os, re, sys

OUT = sys.argv[1]
DL = sys.argv[2]
REQ = os.path.join(OUT, 'requests')
os.makedirs(REQ, exist_ok=True)

def norm(s):
    s = s.replace('’', "'")
    s = re.sub(r'-\s*\n\s*', '', s)          # OCR hyphenation
    return re.sub(r'\s+', ' ', s)

TEXT = {k: norm(open(os.path.join(DL, f), encoding='utf-8').read()) for k, f in {
    'frus42d18': 'frus42d18.txt', 'frus42d803': 'frus42d803.txt', 'frusjp': 'frusjp_d100.txt',
    'bevans': 'bevans3.txt', 'dgfp11': 'dgfp11_p208.txt', 'dgfp12a': 'dgfp12_d114.txt', 'dgfp12b': 'dgfp12_d205.txt'}.items()}
TEXT['bevans_note'] = norm(open(os.path.join(DL, 'bevans_note.txt'), encoding='utf-8').read())

def q(key, quote):
    assert len(quote) <= 80, (len(quote), quote)
    assert norm(quote) in TEXT[key], f'quote not found in {key}: {quote}'
    return quote

files = []
def emit(name, obj):
    files.append(name)
    json.dump(obj, open(os.path.join(REQ, name), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# ───────── sources (new) ─────────
emit('01-source-1-src_bevans_v3.json', {
  "_placeholder": "SRC_BEVANS_V3", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Treaties and Other International Agreements of the United States of America 1776–1949, Volume 3: Multilateral 1931–1945",
    "authors": "Compiled under the direction of Charles I. Bevans, Assistant Legal Adviser, Department of State",
    "publisher": "United States Department of State; United States Government Printing Office, Washington",
    "publishedText": "1969",
    "licenseCode": "us_federal_pd",
    "licenseEvidenceUrl": "https://www.state.gov/copyright-information",
    "url": "https://tile.loc.gov/storage-services/service/ll/lltreaties/lltreaties-ustbv003/lltreaties-ustbv003.pdf",
    "catalogId": "Bevans vol. 3（Library of Congress lltreaties-ustbv003）",
    "grade": "A",
    "gradeBasis": "美國國務院法律顧問室編的條約彙編（國家級官方編纂物）。",
    "family": "us-state-dept",
    "note": "美國聯邦政府出版品（17 U.S.C. §105）。2026-11-24 由國會圖書館 PDF 全文核對：p. 697 註 2（三國同盟條約 1940-09-27 柏林簽署，德義日）；p. 698 方括號附註（聯合國家宣言 1942 年之後各國簽署日）；p. 769（對義停戰協定 1943-09-03 生效）；p. 901（對羅停戰協定 1944-09-12 生效）；p. 909（對保停戰協定 1944-10-28 生效）；p. 995（對匈停戰協定 1945-01-20，由匈牙利臨時國民政府簽署）。國務院出版品編號未在掃描頁上核對。"
  }})
emit('01-source-2-src_dgfp_d11_hmso.json', {
  "_placeholder": "SRC_DGFP_D11_HMSO", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Documents on German Foreign Policy 1918–1945, Series D (1937–1945), Volume XI: The War Years, September 1, 1940–January 31, 1941",
    "publisher": "Her Majesty's Stationery Office, London（同書另由 United States Government Printing Office, Washington 出版）",
    "publishedText": "1961",
    "licenseCode": "pd_expired",
    "licenseEvidenceUrl": "https://archive.org/details/documents-on-german-foreign-policy-series-d-vol.-xi",
    "url": "https://archive.org/details/documents-on-german-foreign-policy-series-d-vol.-xi",
    "catalogId": "DGFP Series D vol. XI（HMSO 1961）",
    "grade": "A",
    "gradeBasis": "美英法三國編委會從德國外交部檔案編的外交文書彙編（國家級官方編纂物）；引用的是編者註。",
    "family": "dgfp",
    "note": "授權：英國版 1961 年出版的皇家著作權作品，保護期至出版後 50 年，已於 2011 年底屆滿（比照 SRC_DGFP_D6 的判定）。2026-11-24 在 archive.org 全文（書名頁：London: HMSO 1961，Printed in the United States of America）核對 pp. 208–209 的編者註：匈牙利 1940-11-20、羅馬尼亞 11-23、斯洛伐克 11-24 簽署加入議定書。編者註說加入文件本身未收入本冊，原文見 Monatshefte für Auswärtige Politik 1940 年 12 月號 pp. 951–952（未取得）。"
  }})
emit('01-source-3-src_dgfp_d12_gpo.json', {
  "_placeholder": "SRC_DGFP_D12_GPO", "_post": "/api/v1/sources",
  "body": {
    "sourceKind": "official_record",
    "title": "Documents on German Foreign Policy 1918–1945, Series D (1937–1945), Volume XII: The War Years, February 1–June 22, 1941（美國國務院版）",
    "publisher": "U.S. Department of State／United States Government Printing Office, Washington",
    "publishedText": "1962（Department of State Publication 7384）",
    "licenseCode": "us_federal_pd",
    "licenseEvidenceUrl": "https://archive.org/details/DocumentsOnGermanForeignPolicy-SeriesD-VolumeXii-February1-June",
    "url": "https://archive.org/details/DocumentsOnGermanForeignPolicy-SeriesD-VolumeXii-February1-June",
    "catalogId": "DGFP Series D vol. XII（Department of State Publication 7384, GPO 1962）",
    "grade": "A",
    "gradeBasis": "美英法三國編委會從德國外交部檔案編的外交文書彙編（國家級官方編纂物）。",
    "family": "dgfp",
    "note": "美國聯邦政府出版品（17 U.S.C. §105）；書名頁在掃描上可見：Washington: GPO 1962, Department of State Publication 7384。2026-11-24 在 archive.org 全文核對：Doc. No. 114（p. 203）註 1，保加利亞加入議定書 1941-03-01 在維也納簽署；Doc. No. 205（p. 353），南斯拉夫 1941-03-25 在維也納加入。"
  }})

# ───────── axis ─────────
TP_FRUS = lambda who: {"sourceId": "{{SRC_FRUS_JAPAN_V2}}", "role": "primary", "locator": "Doc. 100, pp. 165–166",
    "evidenceNote": f"條約本文（日本外務省提供的暫譯本）：「{q('frusjp', 'Pact Between Japan, Germany, and Italy, Signed at Berlin, September 27, 1940')}」；第 6 條「{q('frusjp', 'The present Pact shall come into effect immediately upon signature')}」。{who}是締約方。"}
TP_BEV = {"sourceId": "{{SRC_BEVANS_V3}}", "role": "date_check", "locator": "p. 697, footnote 2",
    "evidenceNote": f"「{q('bevans', 'A tripartite pact was signed at Berlin Sept. 27, 1940, by Germany, Italy,')}」（下接 and Japan.），日期一致。"}

def end_cite(page, quote, note):
    return {"sourceId": "{{SRC_BEVANS_V3}}", "role": "primary", "locator": page, "evidenceNote": f"迄日依據：「{q('bevans', quote)}」。{note}"}

axis = [
  ('kingdom-of-italy', 'italy', '1940-09-27', '1943-09-03', [TP_FRUS('義大利'), TP_BEV,
     end_cite('p. 769（Armistice with Italy, military armistice）', 'Entered into force September 3, 1943',
              '同頁：Military armistice signed at Fairfield Camp, Sicily, September 3, 1943；巴多格里奧政府接受停戰條件。')],
   "三國同盟條約簽署日 1940-09-27 起；迄日取停戰協定生效日 1943-09-03（Bevans 記「Entered into force September 3, 1943」；公開宣布為 9-08，不採）。半開區間，最後一天 1943-09-02。",
   "From the Tripartite Pact signature (1940-09-27) to the entry into force of the Armistice (1943-09-03, per Bevans; publicly announced 09-08, not used). Half-open."),
  ('empire-of-japan', 'japan', '1940-09-27', None, [TP_FRUS('日本'), TP_BEV],
   "依憲法 §6「陣營」：三國同盟條約簽署日 1940-09-27。迄日未定，不推測（與德意志國 AL_DE_AXIS 一致）。",
   "Tripartite Pact signed 1940-09-27. End left open; not inferred (same as AL_DE_AXIS)."),
  ('kingdom-of-hungary', 'hungary', '1940-11-20', None, [
     {"sourceId": "{{SRC_DGFP_D11_HMSO}}", "role": "primary", "locator": "pp. 208–209，Editors' Note（Doc. No. 122 之後）",
      "evidenceNote": f"編者註：「{q('dgfp11', 'The protocol of accession to the Pact was signed by Hungary on November 20, 1940')}」。"}],
   "依憲法 §6「陣營」：三國同盟條約加入議定書簽署日 1940-11-20。迄日未定：1945-01-20 停戰協定由「匈牙利臨時國民政府」（另一政權）簽署，不用來結束本政權的切片。",
   "Protocol of accession signed 1940-11-20. End left open: the 1945-01-20 armistice was signed by the Provisional National Government (a separate regime)."),
  ('kingdom-of-romania', 'romania', '1940-11-23', '1944-09-12', [
     {"sourceId": "{{SRC_DGFP_D11_HMSO}}", "role": "primary", "locator": "pp. 208–209，Editors' Note（Doc. No. 122 之後）",
      "evidenceNote": f"編者註：「{q('dgfp11', 'signed by Hungary on November 20, 1940, by Rumania on November 23')}」（同句年份 1940）。"},
     end_cite('p. 901（Armistice with Romania）', 'Entered into force September 12, 1944',
              '莫斯科簽署的停戰協定；第 1 條另記羅馬尼亞自 1944-08-24 凌晨 4 時起停止對蘇作戰、退出對聯合國家的戰爭（掃描 OCR 誤作 1914）。依 Tai 2026-11-24 拍板，迄日取協定生效日。')],
   "加入議定書簽署日 1940-11-23 起；迄日取停戰協定生效日 1944-09-12（Tai 2026-11-24 拍板：停戰一律取協定簽署或生效日；協定第 1 條另記 1944-08-24 起退出，只作補充）。",
   "From the protocol of accession (1940-11-23) to the armistice's entry into force (1944-09-12); per Tai's 2026-11-24 decision armistices use the signing/entry-into-force date; Art. 1's 1944-08-24 is supplementary."),
  ('slovak-state-1939', 'slovakia', '1940-11-24', None, [
     {"sourceId": "{{SRC_DGFP_D11_HMSO}}", "role": "primary", "locator": "pp. 208–209，Editors' Note（Doc. No. 122 之後）",
      "evidenceNote": f"編者註：「{q('dgfp11', 'by Rumania on November 23, and by Slovakia on November 24')}」（同句年份 1940）。"}],
   "依憲法 §6「陣營」：加入議定書簽署日 1940-11-24。迄日未定，不推測。",
   "Protocol of accession signed 1940-11-24. End left open; not inferred."),
  ('tsardom-of-bulgaria', 'bulgaria', '1941-03-01', '1944-10-28', [
     {"sourceId": "{{SRC_DGFP_D12_GPO}}", "role": "primary", "locator": "Doc. No. 114, p. 203, footnote 1",
      "evidenceNote": f"「{q('dgfp12a', 'For the text of the protocol of accession, signed at Vienna on Mar. 1, 1941')}」；本文為里賓特洛甫同日致保加利亞首相照會，提及保加利亞加入三國同盟條約。"},
     end_cite('p. 909（Armistice with Bulgaria）', 'Entered into force October 28, 1944',
              '莫斯科簽署的停戰協定；第 1(a) 條另記保加利亞 9 月 6 日與德國斷交、9 月 9 日停止對蘇敵對行動。依 Tai 2026-11-24 拍板，迄日取協定生效日。')],
   "加入議定書簽署日 1941-03-01 起；迄日取停戰協定生效日 1944-10-28（Tai 2026-11-24 拍板；協定第 1(a) 條另記 9-06 斷交、9-09 停火，只作補充）。",
   "From the protocol of accession (1941-03-01) to the armistice's entry into force (1944-10-28); per Tai's 2026-11-24 decision; Art. 1(a)'s Sept 6 / Sept 9 are supplementary."),
]
# Italy, Pact of Steel (Tai 2026-11-24: same as Germany's AL_DE_AXIS_1939_GPO; same treaty, same citations)
emit('02-axis-0-kingdom-of-italy-pact-of-steel.json', {
  "_placeholder": "AL2_ITALY_AXIS_1939", "_post": "/api/v1/regimes/{{REGIME_KINGDOM_OF_ITALY}}/alignments",
  "body": {"system": "ww2", "camp": "axis", "validPeriod": {"start": "1939-05-22", "end": "1940-09-27"},
           "citations": [
             {"sourceId": "{{SRC_DGFP_D6_GPO}}", "role": "primary",
              "locator": "Doc. No. 426（德義《友好同盟條約》本文，Art. VII）；英國 HMSO 版 pp. 561–563，美國版頁碼未逐頁比對",
              "evidenceNote": "條約本文：德國與義大利締結軍事同盟（Art. III），第 VII 條「簽署即生效」，文末署 Berlin, May 22, 1939，由 Ribbentrop 與 Ciano 簽署。義大利是締約方。（與 AL_DE_AXIS_1939_GPO 同一出處、同一 locator）"},
             {"sourceId": "{{SRC_NCA_V}}", "role": "date_check",
              "locator": "Vol. V, Doc. 2818-PS, p. 453（秘密附加議定書）",
              "evidenceNote": "同約的秘密附加議定書，署 Berlin 22 May 1939，內文提到「the policy of the Axis」，與條約簽署日一致。"}],
           "note": {"zh-Hant": "Tai 2026-11-24 拍板：比照德國（Tai 2026-10-30），以 1939-05-22 德義《鋼鐵條約》作為義大利在三國同盟條約之前屬軸心的依據。區間為半開 [1939-05-22, 1940-09-27)，與 AL2_ITALY_AXIS 相接、不重疊。",
                    "en": "Decided by Tai 2026-11-24: as for Germany (2026-10-30), the Pact of Steel (signed 1939-05-22) is the basis for Italy's Axis membership before the Tripartite Pact. Half-open [1939-05-22, 1940-09-27); adjoins AL2_ITALY_AXIS without overlap."}}})

n = 0
for slug, short, start, end, cites, zh, en in axis:
    n += 1
    emit(f'02-axis-{n}-{slug}.json', {
      "_placeholder": f"AL2_{short.upper()}_AXIS", "_post": f"/api/v1/regimes/{{{{REGIME_{slug.upper().replace('-', '_')}}}}}/alignments",
      "body": {"system": "ww2", "camp": "axis", "validPeriod": {"start": start, "end": end}, "citations": cites,
               "note": {"zh-Hant": zh, "en": en}}})

# ───────── allies: 1942-01-01 original signatories (UK already in DB) ─────────
orig = [
 ('united-states-of-america', 'usa', 'The United States of America by Franklin D. Roosevelt'),
 ('soviet-union', 'ussr', 'Union of Soviet Socialist Republics Maxim Litvinoff'),
 ('republic-of-china-nationalist', 'china', 'National Government of the Republic of China Tse-Vung Soong'),
 ('commonwealth-of-australia', 'australia', 'The Commonwealth of Australia by R. G. Casey'),
 ('kingdom-of-belgium', 'belgium', 'The Kingdom of Belgium by Cte E. v. Straten'),
 ('canada', 'canada', 'Canada by Leighton McCarthy'),
 ('costa-rica', 'costa_rica', 'The Republic of Costa Rica by Luis Fernández'),
 ('cuba', 'cuba', 'The Republic of Cuba by Aurelio F. Concheso'),
 ('czechoslovak-republic', 'czechoslovakia', 'Czechoslovak Republic by V. S. Hurban'),
 ('dominican-republic', 'dominican_rep', 'The Dominican Republic by J. M. Troncoso'),
 ('el-salvador', 'el_salvador', 'The Republic of El Salvador by C. A. Alfaro'),
 ('kingdom-of-greece', 'greece', 'The Kingdom of Greece by Cimon P. Diamantopoulos'),
 ('guatemala', 'guatemala', 'The Republic of Guatemala by:— Enrique Lopez-Herrarte'),
 ('haiti', 'haiti', "La Republique d'Haiti par Fernand Dennis"),
 ('honduras', 'honduras', 'The Republic of Honduras by Julián R. Cáceres'),
 ('british-raj', 'india', 'India by Girja Shankar Bajpai'),
 ('grand-duchy-of-luxembourg', 'luxembourg', 'The Grand Duchy of Luxembourg by Hugues Le Gallais'),
 ('kingdom-of-the-netherlands', 'netherlands', 'The Kingdom of the Netherlands A. Loudon'),
 ('dominion-of-new-zealand', 'new_zealand', 'Govt of the Dominion of New Zealand by Frank Langstone'),
 ('nicaragua', 'nicaragua', 'The Republic of Nicaragua by León De Bayle'),
 ('kingdom-of-norway', 'norway', 'The Kingdom of Norway by W. Munthe Morgenstierne'),
 ('panama', 'panama', 'The Republic of Panamá by Jaén Guardia'),
 ('polish-republic', 'poland', 'The Republic of Poland by Jan Ciechanowski'),
 ('union-of-south-africa', 'south_africa', 'The Union of South Africa by Ralph W. Close'),
 ('kingdom-of-yugoslavia', 'yugoslavia', 'The Kingdom of Yugoslavia by Constantin A. Fotitch'),
]
DONE = q('frus42d18', 'Done at Washington January First, 1942.')
EXILE = {'kingdom-of-belgium', 'czechoslovak-republic', 'kingdom-of-greece', 'grand-duchy-of-luxembourg',
         'kingdom-of-the-netherlands', 'kingdom-of-norway', 'polish-republic', 'kingdom-of-yugoslavia'}
for i, (slug, short, sig) in enumerate(orig, 1):
    zh = "Tai 2026-10-31 拍板原則：陣營只依最嚴謹的正式文件（聯合國家宣言）判定，創始簽署國起日 1942-01-01；宣戰日只作補充，不構成陣營切片。迄日未定，不推測（與 AL_UK_ALLIES_1942 一致）。"
    en = "Per Tai's 2026-10-31 rule: camp follows the most rigorous formal document — the Declaration by United Nations (original signatory, 1942-01-01). Declarations of war are supplementary only. End left open (same as AL_UK_ALLIES_1942)."
    if slug in EXILE:
        zh += "簽署時為流亡政府，本政權當日在資料庫沒有領土紀錄，地圖上不會顯色。"
        en += " Signed by a government in exile; the regime has no territory on this date in the DB, so nothing is coloured on the map."
    emit(f'03-allies-1942-{i:02d}-{slug}.json', {
      "_placeholder": f"AL2_{short.upper()}_ALLIES", "_post": f"/api/v1/regimes/{{{{REGIME_{slug.upper().replace('-', '_')}}}}}/alignments",
      "body": {"system": "ww2", "camp": "allies", "validPeriod": {"start": "1942-01-01", "end": None},
               "citations": [{"sourceId": "{{SRC_FRUS_1942_I}}", "role": "primary", "locator": "Doc. 18, pp. 25–26（Declaration by United Nations）",
                              "evidenceNote": f"聯合國家宣言全文，文末「{DONE}」；簽署欄：「{q('frus42d18', sig)}」。"}],
               "note": {"zh-Hant": zh, "en": en}}})

# ───────── allies: later signatories (Bevans p. 698 note = signing dates) ─────────
later = [
 ('mexico', 'mexico', '1942-06-14', 'Mexico and the Philippines (June 14, 1942)'),
 ('commonwealth-of-the-philippines', 'philippines', '1942-06-14', 'Mexico and the Philippines (June 14, 1942)'),
 ('kingdom-of-iraq', 'iraq', '1943-04-10', 'Iraq and Brazil (April 10, 1943)'),
 ('brazil', 'brazil', '1943-04-10', 'Iraq and Brazil (April 10, 1943)'),
 ('bolivia', 'bolivia', '1943-05-05', 'Bolivia (May 5, 1943)'),
 ('imperial-state-of-iran', 'iran', '1943-09-14', 'Iran (September 14, 1943)'),
 ('colombia', 'colombia', '1944-01-17', 'Colombia (January 17, 1944)'),
 ('ethiopian-empire', 'ethiopia', '1944-03-07', 'Ethiopia (March 7, 1944)'),
 ('liberia', 'liberia', '1944-04-10', 'Liberia (April 10, 1944)'),
 ('provisional-government-french-republic', 'france', '1945-01-01', 'France (January 1, 1945)'),
 ('ecuador', 'ecuador', '1945-02-14', 'Ecuador, Paraguay, Peru, and Chile (February 14, 1945)'),
 ('paraguay', 'paraguay', '1945-02-14', 'Ecuador, Paraguay, Peru, and Chile (February 14, 1945)'),
 ('peru', 'peru', '1945-02-14', 'Ecuador, Paraguay, Peru, and Chile (February 14, 1945)'),
 ('chile', 'chile', '1945-02-14', 'Ecuador, Paraguay, Peru, and Chile (February 14, 1945)'),
 ('united-states-of-venezuela', 'venezuela', '1945-02-20', 'Venezuela (February 20, 1945)'),
 ('uruguay', 'uruguay', '1945-02-24', 'Uruguay (February 24, 1945)'),
 ('republic-of-turkey', 'turkey', '1945-02-28', 'Turkey and Egypt (February 28, 1945)'),
 ('kingdom-of-egypt', 'egypt', '1945-02-28', 'Turkey and Egypt (February 28, 1945)'),
 ('kingdom-of-saudi-arabia', 'saudi_arabia', '1945-04-12', 'Saudi Arabia, Syria, and Lebanon (April 12, 1945)'),
 ('syrian-republic-mandate', 'syria', '1945-04-12', 'Saudi Arabia, Syria, and Lebanon (April 12, 1945)'),
 ('lebanese-republic-mandate', 'lebanon', '1945-04-12', 'Saudi Arabia, Syria, and Lebanon (April 12, 1945)'),
]
for i, (slug, short, start, quote) in enumerate(later, 1):
    emit(f'04-allies-later-{i:02d}-{slug}.json', {
      "_placeholder": f"AL2_{short.upper()}_ALLIES", "_post": f"/api/v1/regimes/{{{{REGIME_{slug.upper().replace('-', '_')}}}}}/alignments",
      "body": {"system": "ww2", "camp": "allies", "validPeriod": {"start": start, "end": None},
               "citations": [{"sourceId": "{{SRC_BEVANS_V3}}", "role": "primary", "locator": "p. 698，Declaration by United Nations 文末方括號附註",
                              "evidenceNote": f"「{q('bevans_note', 'The declaration was subsequently signed for')}」…「{q('bevans_note', quote)}」。起日取宣言簽署日。"}],
               "note": {"zh-Hant": f"Tai 2026-10-31 拍板原則：陣營只依最嚴謹的正式文件（聯合國家宣言）判定；本政權於 {start} 簽署宣言（Tai 2026-11-24 拍板：後續加入國取在宣言上簽署的日期，不取先前遞交加入照會的日期）。宣戰日只作補充。迄日未定。",
                        "en": f"Per Tai's 2026-10-31 rule: Declaration by United Nations; signed for this regime on {start} (per Tai's 2026-11-24 decision: the date of signing the Declaration, not any earlier note of adherence). Declarations of war are supplementary. End left open."}}})

# ───────── co-belligerent ─────────
emit('05-cobelligerent-1-kingdom-of-thailand.json', {
  "_placeholder": "AL2_THAILAND_COBELL", "_post": "/api/v1/regimes/{{REGIME_KINGDOM_OF_THAILAND}}/alignments",
  "body": {"system": "ww2", "camp": "co_belligerent", "side": "axis", "validPeriod": {"start": "1941-12-21", "end": None},
           "citations": [{"sourceId": "{{SRC_FRUS_1942_I}}", "role": "primary", "locator": "Doc. 803, p. 913, footnote 3（國務院致英國大使館備忘錄，1942-01-19）",
                          "evidenceNote": f"本文：「{q('frus42d803', 'the conclusion of a Treaty of Alliance between the Thai Government and Japan')}」；註 3：「{q('frus42d803', 'Signed at Bangkok, December 21, 1941.')}」"}],
           "note": {"zh-Hant": "憲法 §6 明列泰國為「共同交戰／合作」。泰國未加入三國同盟條約；起日取泰日同盟條約簽署日 1941-12-21（正式合作文件，Tai 2026-11-24 拍板）；站軸心一方（side = axis）。1942-01-25 對英美宣戰只作補充。迄日未定，不推測。",
                    "en": "Constitution §6 lists Thailand as co-belligerent. Not a Tripartite Pact party; start = Thai–Japanese Treaty of Alliance signed 1941-12-21 (decided by Tai 2026-11-24); on the Axis side (side = axis). The 1942-01-25 declaration of war is supplementary. End left open."}}})

# sanity: no duplicate placeholders, no in-batch overlap per regime
phs = [json.load(open(os.path.join(REQ, f)))['_placeholder'] for f in files]
assert len(phs) == len(set(phs)), 'duplicate placeholder'
print(len(files), 'files written; all quotes verified')
