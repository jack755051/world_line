import { isMapEmpty, type MapEmptyInput } from './atlas-empty';

const base: MapEmptyInput = {
  controlStatus: 'ok', featureCount: 0, showingStale: false, boundarySource: 'tiles', tilesCoverage: ['1914-07-28', '1945-09-30'],
  date: '1908-01-01', axis: 'control', sovereigntyLoading: false, sovereigntyCount: 0,
};

describe('isMapEmpty（主地圖空狀態）', () => {
  it('圖磚模式、實際控制軸、日期早於控制區涵蓋範圍 → 空狀態', () => {
    expect(isMapEmpty(base)).toBe(true);
  });

  it('改看主權軸（日期不變）→ 不是空狀態（國界圖磚涵蓋整個資料範圍）', () => {
    expect(isMapEmpty({ ...base, axis: 'sovereignty' })).toBe(false);
  });

  it('涵蓋範圍內、範圍未載入、有控制區、載入失敗 → 不是空狀態', () => {
    expect(isMapEmpty({ ...base, date: '1941-06-01' })).toBe(false);
    expect(isMapEmpty({ ...base, tilesCoverage: null })).toBe(false);
    expect(isMapEmpty({ ...base, featureCount: 3 })).toBe(false);
    expect(isMapEmpty({ ...base, controlStatus: 'error' })).toBe(false);
    expect(isMapEmpty({ ...base, showingStale: true })).toBe(false);
  });

  it('GeoJSON 模式：沒有控制區也沒有主權資料才是空狀態', () => {
    const g = { ...base, boundarySource: 'geojson', tilesCoverage: null };
    expect(isMapEmpty(g)).toBe(true);
    expect(isMapEmpty({ ...g, sovereigntyCount: 5 })).toBe(false);
    expect(isMapEmpty({ ...g, sovereigntyLoading: true })).toBe(false);
  });
});
