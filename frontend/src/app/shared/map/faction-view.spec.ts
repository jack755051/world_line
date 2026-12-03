import { CAMP_SYSTEMS, campDomain, campEntry, campLandingDay, campPeriods, defaultCampSystem, factionCards, factionFills, factionLegend, factionMaskColor, factionMaskFilter, factionMembers, factionSupplementColor, factionSupplementLabel, factionSupplementPatterns, factionSupplements, pickCardModes, type FactionInputs } from './faction-view';
import { tileDateFilter } from './boundary-tiles';
import { CAMP_FILL, FACTION_CO_LIGHTEN, FACTION_FILL, hatchImageId, lighten } from './map-style';

const pt = (x: number, y: number) => ({ type: 'Point', coordinates: [x, y] });

const slice = (regimeId: string, camp: string, start: string, side: string | null = null) => ({ regimeId, camp, side, validPeriod: { start, end: null } });

function inputs(over: Partial<FactionInputs> = {}): FactionInputs {
  return {
    members: factionMembers([slice('de', 'axis', '1940-09-27'), slice('uk', 'allies', '1942-01-01'), slice('ch', 'neutral', '1939-09-01')] as never),
    capitals: [
      { regimeId: 'uk', location: pt(-0.12, 51.5) },
      { regimeId: 'de', location: pt(13.4, 52.5) },
      { regimeId: 'ch', location: pt(7.4, 46.9) },
      { regimeId: 'xx', location: pt(0, 0) },
    ],
    leaders: [
      { regimeId: 'de', name: 'Adolf Hitler', nameZh: '阿道夫·希特勒', title: 'Reichskanzler', role: 'head_of_government' },
      { regimeId: 'uk', name: 'Winston Churchill', title: 'Prime Minister', role: 'head_of_government' },
      { regimeId: 'uk', name: 'George VI', title: 'King', role: 'head_of_state' },
      { regimeId: 'uk', name: 'Someone', title: 'Minister', role: 'foreign_minister' },
    ],
    regimeName: (id) => id.toUpperCase(),
    lang: 'en',
    ...over,
  };
}

describe('factionCards', () => {
  it('只為有陣營、非中立、有首都的政權出卡，依加入日排序', () => {
    const cards = factionCards(inputs());
    expect(cards.map((c) => c.regimeId)).toEqual(['de', 'uk']);
    expect(cards[0].lngLat).toEqual([13.4, 52.5]);
    expect(cards[0]).toEqual(expect.objectContaining({ camp: 'axis', side: 'axis', tier: 'member', joinedOn: '1940-09-27' }));
  });

  it('只放元首與首腦，元首在前', () => {
    const uk = factionCards(inputs()).find((c) => c.regimeId === 'uk')!;
    expect(uk.leaders.map((l) => l.name)).toEqual(['George VI', 'Winston Churchill']);
  });

  it('同一人兼任元首與首腦只列一次，頭銜合併', () => {
    const cards = factionCards(inputs({ leaders: [
      { regimeId: 'de', name: 'Adolf Hitler', title: 'Führer', role: 'head_of_state' },
      { regimeId: 'de', name: 'Adolf Hitler', title: 'Reichskanzler', role: 'head_of_government' },
    ] }));
    const de = cards.find((c) => c.regimeId === 'de')!;
    expect(de.leaders).toEqual([{ name: 'Adolf Hitler', title: 'Führer／Reichskanzler', role: 'head_of_state' }]);
  });

  it('中文介面用中文名', () => {
    const de = factionCards(inputs({ lang: 'zh-Hant' })).find((c) => c.regimeId === 'de')!;
    expect(de.leaders[0].name).toBe('阿道夫·希特勒');
  });

  it('沒有領導人資料時仍出卡，只有政權名', () => {
    const cards = factionCards(inputs({ leaders: [] }));
    expect(cards.every((c) => c.leaders.length === 0)).toBe(true);
    expect(cards).toHaveLength(2);
  });
});

describe('factionMembers', () => {
  it('正式成員用陣營代表色；共同交戰用所站那一邊的淺色、tier=co；中立與不認得的陣營略過', () => {
    const m = factionMembers([
      slice('de', 'axis', '1940-09-27'),
      slice('vichy', 'co_belligerent', '1940-07-11', 'axis'),
      slice('ch', 'neutral', '1939-09-01'),
      slice('xx', 'some_future_camp', '1914-08-04'),
    ] as never);
    expect([...m.keys()].sort()).toEqual(['de', 'vichy']);
    expect(m.get('de')).toEqual({ camp: 'axis', side: 'axis', tier: 'member', color: FACTION_FILL.axis, joinedOn: '1940-09-27' });
    expect(m.get('vichy')).toEqual({ camp: 'cobelligerent', side: 'axis', tier: 'co', color: lighten(FACTION_FILL.axis, FACTION_CO_LIGHTEN), joinedOn: '1940-07-11' });
  });

  it('同一政權多筆切片取起日最早者', () => {
    const m = factionMembers([slice('it', 'allies', '1943-10-13'), slice('it', 'axis', '1940-09-27')] as never);
    expect(m.get('it')?.camp).toBe('axis');
  });

  it('factionFills：regimeId → 遮罩色', () => {
    const fills = factionFills(factionMembers([slice('uk', 'allies', '1942-01-01')] as never));
    expect(fills).toEqual({ uk: FACTION_FILL.allies });
  });

  it('沒有切片時（例：一戰資料尚未建置）沒有成員、沒有卡片', () => {
    expect(factionCards(inputs({ members: factionMembers([]) }))).toEqual([]);
  });
});

describe('defaultCampSystem', () => {
  it('1919-06-28 之前為一戰，當日起為二戰', () => {
    expect(defaultCampSystem('1916-07-01')).toBe('ww1');
    expect(defaultCampSystem('1919-06-27')).toBe('ww1');
    expect(defaultCampSystem('1919-06-28')).toBe('ww2');
    expect(defaultCampSystem('1942-06-01')).toBe('ww2');
  });
});

describe('factionMaskFilter／factionMaskColor', () => {
  const fills = { uk: '#111111', de: '#222222' };
  it('tiles 模式：當日有效 ∧ regime_id 在成員內；顏色依 regime_id match', () => {
    expect(factionMaskFilter(fills, 15827)).toEqual(['all', tileDateFilter(15827), ['in', ['get', 'regime_id'], ['literal', ['de', 'uk']]]] as never);
    expect(factionMaskColor(fills, 15827, '#000000')).toEqual(['match', ['get', 'regime_id'], 'de', '#222222', 'uk', '#111111', '#000000'] as never);
  });
  it('geojson 模式用 regimeId 屬性、不帶日期', () => {
    expect(factionMaskFilter(fills, null)).toEqual(['in', ['get', 'regimeId'], ['literal', ['de', 'uk']]] as never);
  });
  it('沒有成員時不畫', () => {
    expect(factionMaskFilter({}, 1)).toEqual(['boolean', false] as never);
    expect(factionMaskColor({}, 1, '#000000')).toEqual(['literal', '#000000'] as never);
  });
});

describe('pickCardModes', () => {
  const r = (left: number, top: number, right: number, bottom: number) => ({ left, top, right, bottom });
  it('不重疊時全部置中', () => {
    expect(pickCardModes([r(0, 0, 100, 20), r(200, 0, 300, 20)])).toEqual([{ mode: 'name', shift: 0 }, { mode: 'name', shift: 0 }]);
  });
  it('撞到時先試往右、往左移，都撞才退成點', () => {
    const p = pickCardModes([
      r(100, 0, 200, 20),
      // 置中撞；往右 40 → 210..310 不撞
      r(170, 0, 270, 20),
      // 置中撞；往右 40 → 150..250 撞；往左 40 → 70..170 撞 → 點
      r(110, 5, 210, 25),
    ], 3, 10);
    expect(p).toEqual([{ mode: 'name', shift: 0 }, { mode: 'name', shift: 40 }, { mode: 'dot', shift: 0 }]);
  });
  it('浮動 UI（obstacles）底下不放卡', () => {
    expect(pickCardModes([r(0, 0, 100, 20)], 3, 10, null, [r(-50, -10, 150, 40)])).toEqual([{ mode: 'dot', shift: 0 }]);
  });
  it('給了可見範圍時，超出右邊的卡改往左移', () => {
    expect(pickCardModes([r(920, 0, 1020, 20)], 3, 10, r(0, 0, 1000, 800))).toEqual([{ mode: 'name', shift: -40 }]);
  });
});

describe('陣營視角色與圖例', () => {
  const slice = (regimeId: string, camp: string, start: string, side: string | null = null) => ({ regimeId, camp, side, validPeriod: { start, end: null } });
  it('陣營視角色與一般地圖色分開；兩方對立色不同', () => {
    expect(FACTION_FILL.allies).not.toBe(FACTION_FILL.axis);
    expect(FACTION_FILL.allies).not.toBe(CAMP_FILL.allies);
  });
  it('一戰 entente／central 也認得', () => {
    const m = factionMembers([slice('fr', 'entente', '1914-08-03'), slice('de', 'central', '1914-08-01'), slice('x', 'co_belligerent', '1917-04-06', 'entente')] as never);
    expect(m.get('fr')).toEqual(expect.objectContaining({ camp: 'entente', side: 'entente', color: FACTION_FILL.entente }));
    expect(m.get('de')?.color).toBe(FACTION_FILL.central);
    expect(m.get('x')).toEqual(expect.objectContaining({ tier: 'co', side: 'entente', color: lighten(FACTION_FILL.entente, FACTION_CO_LIGHTEN) }));
  });
  it('圖例：二戰兩方＋兩方共同交戰，含成員數', () => {
    const m = factionMembers([slice('uk', 'allies', '1942-01-01'), slice('us', 'allies', '1942-01-01'), slice('de', 'axis', '1940-09-27'), slice('vichy', 'co_belligerent', '1940-07-11', 'axis')] as never);
    const rows = factionLegend(m, 'ww2', 'zh-Hant');
    expect(rows.map((r) => [r.label, r.count])).toEqual([['同盟', 2], ['軸心', 1], ['共同交戰（同盟方）', 0], ['共同交戰（軸心方）', 1]]);
    expect(rows[3].color).toBe(lighten(FACTION_FILL.axis, FACTION_CO_LIGHTEN));
  });
  it('體系清單可擴充：下拉選單由 CAMP_SYSTEMS 產生', () => {
    expect(CAMP_SYSTEMS.map((x) => x.id)).toEqual(['ww1', 'ww2']);
  });
});

describe('陣營視角時間軸（Tai 2026-11-25）', () => {
  // GET /alignments/systems 的實際值
  const periods = campPeriods([
    { system: 'ww1', start: '1914-07-28', end: '1918-11-11', bothCampsFrom: null },
    { system: 'ww2', start: '1939-09-01', end: '1945-09-02', bothCampsFrom: '1942-01-01' },
    { system: 'coldwar', start: '1947-03-12', end: '1991-12-26', bothCampsFrom: null },
  ]);
  const ww1 = periods.find((p) => p.system === 'ww1')!;
  const ww2 = periods.find((p) => p.system === 'ww2')!;

  it('campPeriods：只留前端認得的體系', () => {
    expect(periods.map((p) => p.system)).toEqual(['ww1', 'ww2']);
    expect(campPeriods(null)).toEqual([]);
  });

  it('落地日＝兩方陣營都正式存在的起日；沒有就用戰爭起日', () => {
    expect(campLandingDay(ww2)).toBe('1942-01-01');
    expect(campLandingDay(ww1)).toBe('1914-07-28');
  });

  it('進入：日期在戰爭期間內 → 選該體系、日期不動（含起訖兩端）', () => {
    expect(campEntry('1918-06-01', periods)).toEqual({ system: 'ww1', date: '1918-06-01' });
    expect(campEntry('1944-03-01', periods)).toEqual({ system: 'ww2', date: '1944-03-01' });
    expect(campEntry('1914-07-28', periods)).toEqual({ system: 'ww1', date: '1914-07-28' });
    expect(campEntry('1945-09-02', periods)).toEqual({ system: 'ww2', date: '1945-09-02' });
  });

  it('進入：日期不在任何戰爭內 → 時間上最近的戰爭、跳到它的落地日', () => {
    expect(campEntry('1910-01-01', periods)).toEqual({ system: 'ww1', date: '1914-07-28' });
    expect(campEntry('1925-01-01', periods)).toEqual({ system: 'ww1', date: '1914-07-28' });
    expect(campEntry('1937-07-07', periods)).toEqual({ system: 'ww2', date: '1942-01-01' });
    expect(campEntry('1945-09-30', periods)).toEqual({ system: 'ww2', date: '1942-01-01' });
    expect(campEntry('1942-01-01', [])).toBeNull();
  });

  it('時間軸範圍＝戰爭起訖前後各 3 個月', () => {
    expect(campDomain(ww1)).toEqual({ start: '1914-04-28', end: '1919-02-11' });
    expect(campDomain(ww2)).toEqual({ start: '1939-06-01', end: '1945-12-02' });
  });
});

describe('「2b」補充：已參戰（未簽宣言／未簽約）（Tai 2026-11-25）', () => {
  const ev = (id: string, start: string, a: string, b: string) => ({
    eventId: id, eventKind: 'war', occurred: { start, end: null }, summary: { 'zh-Hant': `開戰 ${start}` },
    participants: [{ regimeId: a, role: 'belligerent' }, { regimeId: b, role: 'belligerent' }], citations: [],
  });
  const supp = (regimeId: string, side: string, system = 'ww2', events = [ev('e1', '1939-09-01', 'de', regimeId)]) => ({ regimeId, system, side, events });
  const members = factionMembers([slice('de', 'axis', '1939-05-22')] as never);

  it('只留該體系兩方；已是成員的政權、沒有事件的略過；淡色斜線圖樣依那一方', () => {
    const m = factionSupplements([supp('pl', 'allies'), supp('de', 'allies'), supp('x', 'entente'), supp('y', 'allies', 'ww1'), { ...supp('z', 'allies'), events: [] }] as never, members, 'ww2');
    expect([...m.keys()]).toEqual(['pl']);
    const pl = m.get('pl')!;
    expect(pl.side).toBe('allies');
    expect(pl.color).toBe(factionSupplementColor('allies'));
    expect(pl.color).not.toBe(FACTION_FILL.allies);
    expect(pl.pattern).toBe(hatchImageId(pl.color, 'partial'));
    expect(factionSupplementPatterns(m)).toEqual({ pl: pl.pattern });
  });

  it('文字依體系：二戰「未簽宣言」、一戰「未簽約」', () => {
    expect(factionSupplementLabel('ww2', 'zh-Hant')).toBe('已參戰（未簽宣言）');
    expect(factionSupplementLabel('ww1', 'zh-Hant')).toBe('已參戰（未簽約）');
  });

  it('圖例：有補充時另列補充列（標 supp、數量是補充政權數、不算成員數）；沒有補充不列', () => {
    expect(factionLegend(members, 'ww2', 'zh-Hant').some((r) => r.supp)).toBe(false);
    const m = factionSupplements([supp('pl', 'allies'), supp('fr', 'allies')] as never, members, 'ww2');
    const rows = factionLegend(members, 'ww2', 'zh-Hant', m);
    const s = rows.filter((r) => r.supp);
    expect(s.map((r) => [r.key, r.label, r.count])).toEqual([['supp-allies', '同盟方・已參戰（未簽宣言）', 2]]);
    expect(rows.find((r) => r.key === 'allies')!.count).toBe(0);
  });
});
