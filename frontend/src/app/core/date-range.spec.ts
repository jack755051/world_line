import { DATA_RANGE, campRangeNotice, clampToRange, outOfRangeNotice } from './date-range';

describe('資料支援範圍（憲法 §1：1908-01-01～1945-09-30）', () => {
  it('範圍常數', () => {
    expect(DATA_RANGE).toEqual({ start: '1908-01-01', end: '1945-09-30' });
  });

  it('clampToRange：範圍內不動；範圍外夾到端點並標記 adjusted', () => {
    expect(clampToRange('1941-06-01')).toEqual({ date: '1941-06-01', adjusted: false });
    expect(clampToRange('1900-01-01')).toEqual({ date: '1908-01-01', adjusted: true });
    expect(clampToRange('2030-01-01')).toEqual({ date: '1945-09-30', adjusted: true });
    expect(clampToRange('1914-08-01', { start: '1939-06-01', end: '1946-02-02' })).toEqual({ date: '1939-06-01', adjusted: true });
  });

  it('超出範圍提示：中英雙語，含原日期、範圍與調整後日期', () => {
    const zh = outOfRangeNotice('1900-01-01', '1908-01-01', 'zh-Hant');
    expect(zh).toContain('超出資料範圍（1908-01-01～1945-09-30）');
    expect(zh).toContain('已調整為 1908-01-01');
    expect(zh).toContain('1900-01-01');
    const en = outOfRangeNotice('2030-01-01', '1945-09-30', 'en');
    expect(en).toContain('outside the data range (1908-01-01 – 1945-09-30)');
    expect(en).toContain('adjusted to 1945-09-30');
  });

  it('陣營圖層提示：關閉圖層（保留日期）與夾回範圍兩種說法', () => {
    const range = { start: '1939-06-01', end: '1945-12-02' };
    const closed = campRangeNotice({ system: '第二次世界大戰', range, date: '1914-08-01', closed: true }, 'zh-Hant');
    expect(closed).toContain('陣營圖層（第二次世界大戰）僅涵蓋 1939-06-01～1945-12-02');
    expect(closed).toContain('已關閉陣營圖層');
    expect(closed).toContain('1914-08-01');
    const clamped = campRangeNotice({ system: 'World War II', range, date: '1939-06-01', closed: false }, 'en');
    expect(clamped).toBe('The camp layer (World War II) only covers 1939-06-01 – 1945-12-02; date adjusted to 1939-06-01');
  });
});
