import { expect, test, type APIRequestContext, type Page } from '@playwright/test';

/**
 * 陣營視角時間軸連動（Tai 2026-11-25）：進陣營依日期選體系、切換體系跳到落地日、時間軸縮到戰爭起訖、離開還原。
 * 跑真實 API（不 mock）。預期日期一律由 GET /alignments/systems 推出，不寫死：之後補上一戰陣營資料
 * （ww1 bothCampsFrom 由 null 變成日期）或調整戰爭起訖時不必改測試。
 */

interface Period { system: string; start: string; end: string; bothCampsFrom: string | null }

const day = (iso: string) => Date.UTC(+iso.slice(0, 4), +iso.slice(5, 7) - 1, +iso.slice(8, 10)) / 86400000;
/** 落地日＝兩方陣營都正式存在的起日；沒有就用開戰日（faction-view campLandingDay）。 */
const landing = (p: Period) => p.bothCampsFrom ?? p.start;
/** 進入陣營視角時的體系與日期（faction-view campEntry 的同一規則）。 */
function entry(date: string, ps: Period[]): { system: string; date: string } {
  const inside = ps.find((p) => date >= p.start && date <= p.end);
  if (inside) return { system: inside.system, date };
  const d = day(date);
  const best = [...ps].sort((a, b) => Math.min(Math.abs(d - day(a.start)), Math.abs(d - day(a.end))) - Math.min(Math.abs(d - day(b.start)), Math.abs(d - day(b.end))))[0];
  return { system: best.system, date: landing(best) };
}

async function periods(request: APIRequestContext): Promise<Period[]> {
  const res = await request.get('/api/v1/alignments/systems');
  expect(res.ok()).toBeTruthy();
  const list = ((await res.json()) as { data: Period[] }).data;
  expect(list.map((p) => p.system).sort()).toEqual(['ww1', 'ww2']);
  return list;
}

async function open(page: Page, date: string): Promise<void> {
  await page.goto(`/?date=${date}`);
  await expect(page.getByTestId('map-canvas')).toHaveAttribute('data-map-ready', 'true', { timeout: 60_000 });
}

const dateInput = (page: Page) => page.getByTestId('timeline-date-input');
const handle = (page: Page) => page.getByTestId('timeline-handle');

/** 時間軸縮到這場戰爭：範圍＝起訖前後約 3 個月，開戰／結束標記的說明文字是起訖日。 */
async function expectZoomed(page: Page, p: Period): Promise<void> {
  await expect(page.getByTestId('timeline-war-band')).toBeVisible();
  await expect(page.getByTestId('timeline-war-start')).toHaveAttribute('title', new RegExp(p.start));
  await expect(page.getByTestId('timeline-war-end')).toHaveAttribute('title', new RegExp(p.end));
  const min = Number(await handle(page).getAttribute('aria-valuemin'));
  const max = Number(await handle(page).getAttribute('aria-valuemax'));
  expect(day(p.start) - min).toBeGreaterThanOrEqual(85);
  expect(day(p.start) - min).toBeLessThanOrEqual(95);
  expect(max - day(p.end)).toBeGreaterThanOrEqual(85);
  expect(max - day(p.end)).toBeLessThanOrEqual(95);
  // 陣營視角不標 1937-07 以前「資料不保證完整」
  await expect(page.getByTestId('timeline-incomplete')).toHaveCount(0);
  await expect(page.getByTestId('timeline-incomplete-info')).toHaveCount(0);
}

test.describe('陣營視角時間軸', () => {
  test('戰爭期間內進入：選該體系、日期不動、時間軸縮放；切一戰跳落地日；離開還原完整時間軸', async ({ page, request }) => {
    const ps = await periods(request);
    const ww1 = ps.find((p) => p.system === 'ww1')!;
    await open(page, '1944-03-01');
    const fullMin = Number(await handle(page).getAttribute('aria-valuemin'));
    await expect(page.getByTestId('timeline-war-band')).toHaveCount(0);

    const want = entry('1944-03-01', ps);
    await page.getByTestId('camp-layer-toggle').click();
    await expect(page.getByTestId('camp-panel')).toBeVisible();
    await expect(page.getByTestId('camp-system-select')).toHaveAttribute('data-value', want.system);
    await expect(dateInput(page)).toHaveValue(want.date);
    await expectZoomed(page, ps.find((p) => p.system === want.system)!);

    // 用下拉切到一戰 → 日期跳到一戰的落地日（一戰陣營資料建好後是兩方都存在的第一天）
    await page.getByTestId('camp-system-select').click();
    await page.getByTestId('camp-system-ww1').click();
    await expect(page.getByTestId('camp-system-select')).toHaveAttribute('data-value', 'ww1');
    await expect(dateInput(page)).toHaveValue(landing(ww1));
    await expectZoomed(page, ww1);
    // 一戰整段早於 1937-07，陣營視角不跳「資料不保證完整」提示
    await page.waitForTimeout(800);
    await expect(page.getByTestId('toast')).not.toContainText('1937 年 7 月以前');

    // 離開陣營視角：回完整時間軸、日期不動
    await page.getByTestId('view-mode-map').click();
    await expect(page.getByTestId('camp-panel')).toHaveCount(0);
    await expect(page.getByTestId('timeline-war-band')).toHaveCount(0);
    await expect(dateInput(page)).toHaveValue(landing(ww1));
    const min = Number(await handle(page).getAttribute('aria-valuemin'));
    expect(min).toBeLessThanOrEqual(Math.min(fullMin, day(landing(ww1))));
    expect(Number(await handle(page).getAttribute('aria-valuemax'))).toBeLessThan(day(ps.find((p) => p.system === 'ww2')!.end) + 85);
    // 1937-07 以前的斜線底已拿掉（Tai 2026-12-03 選 A），一般地圖也不畫
    await expect(page.getByTestId('timeline-incomplete')).toHaveCount(0);
  });

  test('戰爭期間外進入：選時間上最近的戰爭、跳到它的落地日', async ({ page, request }) => {
    const ps = await periods(request);
    await open(page, '1937-07-07');
    const want = entry('1937-07-07', ps);
    await page.getByTestId('camp-layer-toggle').click();
    await expect(page.getByTestId('camp-system-select')).toHaveAttribute('data-value', want.system);
    await expect(dateInput(page)).toHaveValue(want.date);
    await expectZoomed(page, ps.find((p) => p.system === want.system)!);
  });
});
