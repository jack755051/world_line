import { defaultCampSystem, factionCards, factionFills, factionMaskColor, factionMaskFilter, factionMembers, pickCardModes, type FactionInputs } from './faction-view';
import { tileDateFilter } from './boundary-tiles';
import { CAMP_FILL, lighten } from './map-style';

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
      slice('xx', 'entente', '1914-08-04'),
    ] as never);
    expect([...m.keys()].sort()).toEqual(['de', 'vichy']);
    expect(m.get('de')).toEqual({ camp: 'axis', side: 'axis', tier: 'member', color: CAMP_FILL.axis, joinedOn: '1940-09-27' });
    expect(m.get('vichy')).toEqual({ camp: 'cobelligerent', side: 'axis', tier: 'co', color: lighten(CAMP_FILL.axis, 0.45), joinedOn: '1940-07-11' });
  });

  it('同一政權多筆切片取起日最早者', () => {
    const m = factionMembers([slice('it', 'allies', '1943-10-13'), slice('it', 'axis', '1940-09-27')] as never);
    expect(m.get('it')?.camp).toBe('axis');
  });

  it('factionFills：regimeId → 遮罩色', () => {
    const fills = factionFills(factionMembers([slice('uk', 'allies', '1942-01-01')] as never));
    expect(fills).toEqual({ uk: CAMP_FILL.allies });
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
  it('不重疊時全部完整置中', () => {
    const p = pickCardModes([{ full: r(0, 0, 100, 60), name: r(0, 40, 100, 60) }, { full: r(200, 0, 300, 60), name: r(200, 40, 300, 60) }]);
    expect(p).toEqual([{ mode: 'full', shift: 0 }, { mode: 'full', shift: 0 }]);
  });
  it('撞到時先試左右移，再退成只寫名稱，最後只留色點', () => {
    const p = pickCardModes([
      { full: r(100, 0, 200, 60), name: r(100, 40, 200, 60) },
      // 置中撞、往右移 40（半寬 50 − 10）後與第一張仍撞；往左移 40 → 20..120 撞；名稱置中 110..190 y50..70 撞第一張；名稱右移 → 150..230 撞；左移 → 70..150 撞 → 點
      { full: r(110, 10, 210, 70), name: r(110, 50, 210, 70) },
      // 置中撞第一張；往右移 40 → 210..310 不撞
      { full: r(170, 0, 270, 60), name: r(170, 40, 270, 60) },
    ], 3, 10);
    expect(p).toEqual([{ mode: 'full', shift: 0 }, { mode: 'dot', shift: 0 }, { mode: 'full', shift: 40 }]);
  });
  it('完整卡放不下、只寫名稱放得下', () => {
    const p = pickCardModes([
      { full: r(0, 0, 300, 50), name: r(0, 30, 300, 50) },
      { full: r(100, 20, 200, 120), name: r(100, 100, 200, 120) },
    ]);
    expect(p[1]).toEqual({ mode: 'name', shift: 0 });
  });
  it('給了可見範圍時，超出右邊的卡改往左移', () => {
    const p = pickCardModes([{ full: r(920, 0, 1020, 60), name: r(920, 40, 1020, 60) }], 3, 10, r(0, 0, 1000, 800));
    expect(p).toEqual([{ mode: 'full', shift: -40 }]);
  });
});
