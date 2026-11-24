import { factionCards, type FactionInputs } from './faction-view';

const pt = (x: number, y: number) => ({ type: 'Point', coordinates: [x, y] });

function inputs(over: Partial<FactionInputs> = {}): FactionInputs {
  const camps: Record<string, 'axis' | 'allies' | 'neutral'> = { de: 'axis', uk: 'allies', ch: 'neutral' };
  const joined: Record<string, string> = { de: '1940-09-27', uk: '1942-01-01' };
  return {
    campOf: (id) => camps[id] ?? null,
    joinedOn: (id) => joined[id] ?? null,
    colorOf: (id) => `#${id}`,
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
