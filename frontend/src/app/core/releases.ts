import type { LocalizedText } from './api/api-types';

/**
 * 使用者版本紀錄（PRD §8.14，Tai 2026-12-03）：`public/releases.json`，跟網頁一起建置。
 * 只寫正式站看得到的改動，中英雙語；開發者版仍是 CHANGELOG.md，不在頁面顯示。
 */
export interface ReleaseSection {
  title: LocalizedText;
  items: LocalizedText[];
}

export interface ReleaseNote {
  version: string;
  date: string;
  sections: ReleaseSection[];
}

export const RELEASES_URL = '/releases.json';

const obj = (v: unknown): Record<string, unknown> | null => (v && typeof v === 'object' && !Array.isArray(v) ? (v as Record<string, unknown>) : null);

function text(v: unknown): LocalizedText | null {
  const o = obj(v);
  if (!o) return null;
  const out: Record<string, string> = {};
  for (const k of ['zh-Hant', 'en']) if (typeof o[k] === 'string' && o[k]) out[k] = o[k] as string;
  return Object.keys(out).length ? (out as LocalizedText) : null;
}

/** 解析 releases.json：格式不對的那一版略過，不讓整頁壞掉；整份不是 `{releases: []}` 回 null（顯示錯誤）。最新在上。 */
export function parseReleases(raw: unknown): ReleaseNote[] | null {
  const list = obj(raw)?.['releases'];
  if (!Array.isArray(list)) return null;
  const out: ReleaseNote[] = [];
  for (const r of list) {
    const o = obj(r);
    if (!o) continue;
    const version = typeof o['version'] === 'string' ? o['version'].replace(/^v/, '') : '';
    const date = typeof o['date'] === 'string' ? o['date'] : '';
    if (!/^\d+\.\d+\.\d+$/.test(version) || !/^\d{4}-\d{2}-\d{2}$/.test(date) || !Array.isArray(o['sections'])) continue;
    const sections: ReleaseSection[] = [];
    for (const s of o['sections'] as unknown[]) {
      const so = obj(s);
      const title = text(so?.['title']);
      const items = Array.isArray(so?.['items']) ? (so['items'] as unknown[]).map(text).filter((t): t is LocalizedText => !!t) : [];
      if (title && items.length) sections.push({ title, items });
    }
    if (sections.length) out.push({ version, date, sections });
  }
  const num = (v: string) => v.split('.').map(Number);
  return out.sort((a, b) => {
    const [x, y] = [num(a.version), num(b.version)];
    return y[0] - x[0] || y[1] - x[1] || y[2] - x[2];
  });
}
