import { effect, Injectable, signal } from '@angular/core';
import { clampToRange } from './date-range';
import { isIsoDate } from './dates';
import type { Lang } from './i18n';

export type Axis = 'control' | 'sovereignty';

/**
 * 主地圖頁的全域狀態（PRD §5「前端狀態管理」：Signals＋Service，同步到 query string）。
 * URL 同步由 AtlasPage 負責（讀一次 query、之後以 replaceUrl 寫回）。
 */
@Injectable({ providedIn: 'root' })
export class AtlasState {
  /** 預設日期：1941-06-01（波蘭，德蘇戰爭前夕；Tai 2026-11-05）。URL ?date= 優先。 */
  static readonly defaultDate = '1941-06-01';

  readonly date = signal(AtlasState.defaultDate);
  readonly axis = signal<Axis>('control');
  readonly lang = signal<Lang>('zh-Hant');
  /** 圖例開關（§10-3：預設關閉，狀態記在 localStorage）。 */
  readonly legendOpen = signal(readLegendOpen());
  constructor() {
    effect(() => writeLegendOpen(this.legendOpen()));
  }
  /** 目前地圖縮放（由 AtlasMap zoomend 更新）；主權 API 依此選擇簡化容差。 */
  readonly mapZoom = signal(4.8);

  setDate(value: string): boolean {
    if (!isIsoDate(value)) return false;
    this.date.set(value);
    return true;
  }
}

export interface ParsedQuery {
  date: string;
  lang: Lang;
  axis: Axis;
  invalidDate: boolean;
  /** 網址日期格式正確但超出資料範圍（1908-01-01～1945-09-30）時的原始值；`date` 已夾到範圍內。 */
  adjustedFrom: string | null;
  /** §19.2.2 Q4＝b：選取政權（regime id）與面板分頁；重新整理、分享連結時還原。 */
  regime: string | null;
  tab: 'events' | 'leaders' | null;
}

/** 解析 `?date=&axis=&lang=`；日期格式錯時回預設日期並標記 invalidDate（PRD §8.11）；超出資料範圍時夾到範圍內並記下 adjustedFrom。 */
export function parseAtlasQuery(q: Record<string, string | undefined>): ParsedQuery {
  const rawDate = q['date'];
  const clamped = isIsoDate(rawDate) ? clampToRange(rawDate) : null;
  return {
    date: clamped ? clamped.date : AtlasState.defaultDate,
    invalidDate: rawDate !== undefined && !clamped,
    adjustedFrom: clamped?.adjusted ? (rawDate ?? null) : null,
    lang: q['lang'] === 'en' ? 'en' : 'zh-Hant',
    // 主權檢視（國界試驗 1938–1940）：只認得 sovereignty，其他一律實際控制
    axis: q['axis'] === 'sovereignty' ? 'sovereignty' : 'control',
    regime: q['regime'] && /^[0-9a-f-]{36}$/i.test(q['regime']) ? q['regime'] : null,
    tab: q['tab'] === 'events' || q['tab'] === 'leaders' ? q['tab'] : null,
  };
}

const LEGEND_KEY = 'wl.legendOpen';
function readLegendOpen(): boolean {
  try {
    return globalThis.localStorage?.getItem(LEGEND_KEY) === '1';
  } catch {
    return false;
  }
}
function writeLegendOpen(open: boolean): void {
  try {
    globalThis.localStorage?.setItem(LEGEND_KEY, open ? '1' : '0');
  } catch {
    /* 無 localStorage：只在本次執行期間記住 */
  }
}
