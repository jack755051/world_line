import { clampDate } from './dates';
import { t, type Lang } from './i18n';

/**
 * 資料支援範圍（憲法 §1 第一階段，2026-11-03 拍板）：1908-01-01～1945-09-30。
 * 網址 `?date=`、時間軸日期輸入超出時夾到這個範圍並提示（不默默改掉）。
 */
export const DATA_RANGE = { start: '1908-01-01', end: '1945-09-30' } as const;

export interface DateRange {
  start: string;
  end: string;
}

/** 夾到範圍內；`adjusted` 表示有被改動（呼叫端據此顯示提示）。 */
export function clampToRange(iso: string, range: DateRange = DATA_RANGE): { date: string; adjusted: boolean } {
  const date = clampDate(iso, range.start, range.end);
  return { date, adjusted: date !== iso };
}

/** 日期調整提示共用的 toast 樣式 class（Playwright 用 `.wl-date-notice` 找）。 */
export const DATE_NOTICE_CLASS = 'wl-date-notice';

/** 「日期 {requested} 超出資料範圍（{start}～{end}），已調整為 {date}」。 */
export function outOfRangeNotice(requested: string, date: string, lang: Lang, range: DateRange = DATA_RANGE): string {
  return t('notice.dateOutOfRange', lang, { requested, start: range.start, end: range.end, date });
}

/**
 * 陣營圖層的日期提示（陣營視角只涵蓋該場戰爭前後；例：二戰 1939-06-01 起）。
 * closed＝已關閉陣營圖層、保留使用者的日期；否則＝日期已夾回陣營圖層範圍。
 */
export function campRangeNotice(opts: { system: string; range: DateRange; date: string; closed: boolean }, lang: Lang): string {
  const vars = { system: opts.system, start: opts.range.start, end: opts.range.end, date: opts.date };
  return t(opts.closed ? 'notice.campClosed' : 'notice.campClamped', lang, vars);
}
