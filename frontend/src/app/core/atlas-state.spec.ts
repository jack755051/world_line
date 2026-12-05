import { AtlasState, parseAtlasQuery } from './atlas-state';

describe('parseAtlasQuery', () => {
  it('有效日期與語言', () => {
    expect(parseAtlasQuery({ date: '1940-08-15', lang: 'en' })).toEqual({ date: '1940-08-15', lang: 'en', axis: 'control', invalidDate: false, adjustedFrom: null, regime: null, tab: null });
  });

  it('日期超出資料範圍（1908-01-01～1945-09-30）→ 夾到範圍內並記下原值（提示用）', () => {
    const early = parseAtlasQuery({ date: '1900-01-01' });
    expect(early.date).toBe('1908-01-01');
    expect(early.adjustedFrom).toBe('1900-01-01');
    expect(early.invalidDate).toBe(false);
    const late = parseAtlasQuery({ date: '2030-01-01' });
    expect(late.date).toBe('1945-09-30');
    expect(late.adjustedFrom).toBe('2030-01-01');
    // 邊界日不算超出
    expect(parseAtlasQuery({ date: '1908-01-01' }).adjustedFrom).toBeNull();
    expect(parseAtlasQuery({ date: '1945-09-30' }).adjustedFrom).toBeNull();
    // 格式錯不算「超出範圍」
    expect(parseAtlasQuery({ date: 'abc' }).adjustedFrom).toBeNull();
  });

  it('日期格式錯 → 預設日期並標記（PRD §8.11）', () => {
    const q = parseAtlasQuery({ date: '1940-13-99' });
    expect(q.date).toBe(AtlasState.defaultDate);
    expect(q.invalidDate).toBe(true);
  });

  it('沒帶日期不算錯；axis=sovereignty 進主權檢視，其他值回到實際控制', () => {
    const q = parseAtlasQuery({ axis: 'sovereignty' });
    expect(q.invalidDate).toBe(false);
    expect(q.axis).toBe('sovereignty');
    expect(q.lang).toBe('zh-Hant');
    expect(parseAtlasQuery({ axis: 'whatever' }).axis).toBe('control');
  });
});
