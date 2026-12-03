import { TestBed } from '@angular/core/testing';
import { provideRouter, ActivatedRoute, convertToParamMap } from '@angular/router';
import { vi } from 'vitest';
import { versionInfo } from '../../core/version';
import { VersionPage } from './version.page';

const RELEASES = {
  releases: [
    { version: '0.0.1', date: '2026-11-05', sections: [{ title: { 'zh-Hant': '第一版上線', en: 'First release' }, items: [{ 'zh-Hant': '世界地圖', en: 'World map' }] }] },
    { version: '0.0.2', date: '2026-11-23', sections: [{ title: { 'zh-Hant': '人物', en: 'People' }, items: [{ 'zh-Hant': '只有中文' }] }] },
  ],
};

/** 依網址回應：/releases.json 給 body（字串或物件），其他（/version.json）給 404 讓版號退回建置時的值。每次給新的 Response（body 只能讀一次）。 */
function mockFetch(body: unknown, status = 200) {
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input: RequestInfo | URL) => {
    const url = String(input);
    if (url.includes('releases.json')) return new Response(typeof body === 'string' ? body : JSON.stringify(body), { status });
    return new Response('', { status: 404 });
  });
}

async function render(lang: string | null = null) {
  TestBed.configureTestingModule({
    imports: [VersionPage],
    providers: [provideRouter([]), { provide: ActivatedRoute, useValue: { snapshot: { queryParamMap: convertToParamMap(lang ? { lang } : {}) } } }],
  });
  const fixture = TestBed.createComponent(VersionPage);
  fixture.detectChanges();
  await fixture.whenStable();
  await new Promise((r) => setTimeout(r));
  fixture.detectChanges();
  return fixture.nativeElement as HTMLElement;
}

describe('VersionPage', () => {
  afterEach(() => vi.restoreAllMocks());

  it('顯示目前的版號（沒有 /version.json 時退回建置時產生的 core/version.ts）', async () => {
    mockFetch(RELEASES);
    const el = await render();
    expect(el.querySelector('[data-testid="version-number"]')?.textContent).toContain(versionInfo.version);
  });

  it('回主地圖連結 href="/"', async () => {
    mockFetch(RELEASES);
    const el = await render();
    expect(el.querySelector('[data-testid="version-back"]')?.getAttribute('href')).toBe('/');
  });

  it('讀 /releases.json，不再抓 CHANGELOG.md', async () => {
    mockFetch(RELEASES);
    await render();
    const urls = vi.mocked(globalThis.fetch).mock.calls.map((c) => String(c[0]));
    expect(urls).toContain('/releases.json');
    expect(urls.some((u) => u.includes('CHANGELOG'))).toBe(false);
  });

  it('版本紀錄最新在上，列出分類與條目', async () => {
    mockFetch(RELEASES);
    const el = await render();
    const entries = [...el.querySelectorAll('[data-testid="release-entry"]')];
    expect(entries.map((e) => e.getAttribute('data-version'))).toEqual(['0.0.2', '0.0.1']);
    expect(entries[1].textContent).toContain('第一版上線');
    expect(entries[1].textContent).toContain('世界地圖');
  });

  it('?lang=en 顯示英文；缺英文的條目顯示中文並標未翻譯，回地圖帶 lang=en', async () => {
    mockFetch(RELEASES);
    const el = await render('en');
    const entries = [...el.querySelectorAll('[data-testid="release-entry"]')];
    expect(entries[1].textContent).toContain('First release');
    expect(entries[0].textContent).toContain('只有中文');
    expect(entries[0].textContent).toContain('Untranslated');
    expect(el.querySelector('[data-testid="version-back"]')?.getAttribute('href')).toBe('/?lang=en');
  });

  it('讀不到 releases.json 時顯示錯誤，上半部照常', async () => {
    mockFetch('not found', 404);
    const el = await render();
    expect(el.querySelector('[data-testid="release-error"]')).not.toBeNull();
    expect(el.querySelector('[data-testid="version-number"]')).not.toBeNull();
  });

  it('不是 JSON 時顯示錯誤', async () => {
    mockFetch('<html>');
    const el = await render();
    expect(el.querySelector('[data-testid="release-error"]')).not.toBeNull();
  });

  it('沒有任何版本時顯示「尚無版本紀錄」', async () => {
    mockFetch({ releases: [] });
    const el = await render();
    expect(el.querySelector('[data-testid="release-empty"]')).not.toBeNull();
  });
});
