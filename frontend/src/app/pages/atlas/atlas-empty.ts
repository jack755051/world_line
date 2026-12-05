import type { LoadStatus } from '../../core/atlas-data';
import type { Axis } from '../../core/atlas-state';

export interface MapEmptyInput {
  controlStatus: LoadStatus;
  featureCount: number;
  showingStale: boolean;
  boundarySource: string;
  /** 圖磚模式：控制區 overlay 涵蓋的日期範圍（尚未載入＝null）。 */
  tilesCoverage: [string, string] | null;
  date: string;
  axis: Axis;
  sovereigntyLoading: boolean;
  sovereigntyCount: number;
}

/**
 * 主地圖「此日期尚無資料」空狀態（PRD §8.2）。
 * 圖磚模式不取 /sovereignty，以控制區 overlay 涵蓋範圍判斷；主權軸的國界圖磚涵蓋整個資料範圍，主權軸不算無資料
 * （所以空狀態可以提示「改看主權軸」，切過去後空狀態消失、日期不動）。
 */
export function isMapEmpty(i: MapEmptyInput): boolean {
  if (i.controlStatus !== 'ok' || i.featureCount !== 0 || i.showingStale) return false;
  if (i.boundarySource === 'tiles') {
    if (i.axis === 'sovereignty') return false;
    if (!i.tilesCoverage) return false; // 範圍尚未載入，避免閃空態
    return i.date < i.tilesCoverage[0] || i.date > i.tilesCoverage[1];
  }
  return !i.sovereigntyLoading && i.sovereigntyCount === 0;
}
