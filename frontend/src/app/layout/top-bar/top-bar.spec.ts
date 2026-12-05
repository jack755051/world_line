import { TestBed } from '@angular/core/testing';
import { MotionService } from '../../core/motion';
import { TopBar } from './top-bar';

function setup(reduced: boolean) {
  const calls: { el: Element; kf: Record<string, unknown> }[] = [];
  const fake = { reduced: () => reduced, animate: async (el: Element, kf: Record<string, unknown>) => void calls.push({ el, kf }) };
  TestBed.configureTestingModule({ providers: [{ provide: MotionService, useValue: fake }] });
  const fixture = TestBed.createComponent(TopBar);
  fixture.componentRef.setInput('date', '1939-10-15');
  return { fixture, calls };
}

describe('TopBar：實際控制／主權切換', () => {
  it('兩個鈕都可用；aria-pressed 跟著 axis；點另一個才發 axisChange', async () => {
    const { fixture } = setup(true);
    const emitted: string[] = [];
    fixture.componentInstance.axisChange.subscribe((a) => emitted.push(a));
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    const ctl = el.querySelector<HTMLButtonElement>('[data-testid="axis-toggle-control"]')!;
    const sov = el.querySelector<HTMLButtonElement>('[data-testid="axis-toggle-sovereignty"]')!;
    expect(sov.disabled).toBe(false);
    expect(ctl.getAttribute('aria-pressed')).toBe('true');
    ctl.click();
    sov.click();
    expect(emitted).toEqual(['sovereignty']);
    fixture.componentRef.setInput('axis', 'sovereignty');
    await fixture.whenStable();
    expect(sov.getAttribute('aria-pressed')).toBe('true');
    expect(el.querySelector('[data-testid="axis-toggle"]')?.getAttribute('data-axis')).toBe('sovereignty');
  });

  it('切換時選取底塊滑動：只動 transform（x＋scaleX），不 tween width（§17.5）', async () => {
    const { fixture, calls } = setup(false);
    await fixture.whenStable();
    expect(calls.length).toBe(0); // 第一次直接到位
    fixture.componentRef.setInput('axis', 'sovereignty');
    await fixture.whenStable();
    expect(calls.length).toBe(1);
    expect((calls[0].el as HTMLElement).dataset['testid']).toBe('axis-toggle-thumb');
    expect(Object.keys(calls[0].kf).sort()).toEqual(['scaleX', 'x']);
  });

  it('prefers-reduced-motion：不播動畫，底塊直接到位', async () => {
    const { fixture, calls } = setup(true);
    await fixture.whenStable();
    fixture.componentRef.setInput('axis', 'sovereignty');
    await fixture.whenStable();
    expect(calls.length).toBe(0);
    const thumb = (fixture.nativeElement as HTMLElement).querySelector<HTMLElement>('[data-testid="axis-toggle-thumb"]')!;
    expect(thumb.style.transform).toMatch(/^translateX\(/);
  });
});

describe('TopBar：§12 手機精簡版', () => {
  it('只放 World Line、ISO 日期（H1）、⋯ 選單；選單裡有檢視、語言、陣營外框、圖例', async () => {
    const { fixture } = setup(true);
    fixture.componentRef.setInput('compact', true);
    fixture.componentRef.setInput('bp', 'xs');
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    const q = (id: string) => el.querySelector<HTMLElement>(`[data-testid="${id}"]`);
    expect(q('topbar')?.getAttribute('data-compact')).toBe('true');
    expect(q('topbar-date')?.textContent?.trim()).toBe('1939-10-15');
    expect(q('axis-toggle')).toBeNull();
    let picks = 0;
    let legends = 0;
    let camps = 0;
    fixture.componentInstance.datePick.subscribe(() => picks++);
    fixture.componentInstance.legendToggle.subscribe(() => legends++);
    fixture.componentInstance.campsToggle.subscribe(() => camps++);
    q('topbar-date')!.click();
    expect(picks).toBe(1);
    q('topbar-menu-button')!.click();
    await fixture.whenStable();
    expect(q('axis-toggle')).not.toBeNull();
    expect(q('lang-toggle-en')).not.toBeNull();
    // 地圖｜陣營留在頂列（不在選單裡）：點「陣營」切換一次，再點已選的「地圖」不動作
    expect(q('topbar-menu')!.querySelector('[data-testid="camp-layer-toggle"]')).toBeNull();
    q('camp-layer-toggle')!.click();
    expect(camps).toBe(1);
    q('view-mode-map')!.click();
    expect(camps).toBe(1);
    q('topbar-menu-legend')!.click();
    await fixture.whenStable();
    expect(legends).toBe(1);
    expect(q('topbar-menu')).toBeNull();
  });

  it('頁首顯示版本號，連到版本資訊頁', async () => {
    const fixture = TestBed.createComponent(TopBar);
    fixture.componentRef.setInput('date', '1940-06-01');
    await fixture.whenStable();
    const a = (fixture.nativeElement as HTMLElement).querySelector('[data-testid="topbar-version"]') as HTMLAnchorElement | null;
    expect(a?.textContent?.trim()).toMatch(/^v\d+\.\d+\.\d+$/); // 只寫版本號，不帶提交編號
    expect(a?.getAttribute('href')).toBe('version');
  });

  it('地圖｜陣營分段切換；體系選單不在頂列', async () => {
    const fixture = TestBed.createComponent(TopBar);
    fixture.componentRef.setInput('date', '1942-06-01');
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    const q = (id: string) => el.querySelector<HTMLElement>(`[data-testid="${id}"]`);
    let camps = 0;
    fixture.componentInstance.campsToggle.subscribe(() => camps++);
    expect(q('view-mode-map')?.getAttribute('aria-pressed')).toBe('true');
    q('view-mode-camps')!.click();
    expect(camps).toBe(1);
    fixture.componentRef.setInput('showCamps', true);
    await fixture.whenStable();
    expect(q('camp-layer-toggle')?.getAttribute('aria-pressed')).toBe('true');
    expect(q('camp-system-select')).toBeNull();
    q('view-mode-map')!.click();
    expect(camps).toBe(2);
  });
});

describe('TopBar：平板（md）頂列不溢位、手機觸控目標', () => {
  it('md：品牌文字只留給螢幕閱讀器、間距縮小；xl 維持原樣', async () => {
    const { fixture } = setup(true);
    fixture.componentRef.setInput('bp', 'md');
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    const header = el.querySelector('[data-testid="topbar"]')!;
    expect(el.querySelector('[data-testid="topbar-brand"]')!.classList.contains('sr-only')).toBe(true);
    expect(header.classList.contains('gap-2')).toBe(true);
    expect(header.classList.contains('px-3')).toBe(true);
    expect(header.classList.contains('gap-4')).toBe(false);
    expect(el.querySelector('[data-testid="topbar-actions"]')!.classList.contains('gap-1.5')).toBe(true);
    expect(el.querySelector('[data-testid="legend-toggle"]')).not.toBeNull();
    fixture.componentRef.setInput('bp', 'xl');
    await fixture.whenStable();
    expect(el.querySelector('[data-testid="topbar-brand"]')!.classList.contains('sr-only')).toBe(false);
    expect(header.classList.contains('gap-4')).toBe(true);
    expect(header.classList.contains('px-4')).toBe(true);
  });

  it('md 英文：軸切換不固定 120px（舊版 Sovereignty 溢出蓋住「中」），按鈕依文字寬度、縮內距；chip 用短文案；xl 不變', async () => {
    const { fixture } = setup(true);
    fixture.componentRef.setInput('bp', 'md');
    fixture.componentRef.setInput('lang', 'en');
    fixture.componentRef.setInput('controlStatus', 'ready');
    fixture.componentRef.setInput('featureCount', 3);
    fixture.componentRef.setInput('theaters', [{ theaterCode: 'west', state: 'interpolated', prevSnapshot: null, nextSnapshot: null }] as never);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    const axis = el.querySelector('[data-testid="axis-toggle"]')!;
    const sov = el.querySelector('[data-testid="axis-toggle-sovereignty"]')!;
    expect(axis.classList.contains('w-[120px]')).toBe(false);
    expect(axis.classList.contains('flex-none')).toBe(true);
    expect(sov.textContent!.trim()).toBe('Sovereignty'); // 文案維持完整字
    for (const id of ['axis-toggle-control', 'axis-toggle-sovereignty', 'view-mode-map', 'camp-layer-toggle', 'lang-toggle-zh', 'lang-toggle-en']) {
      expect(el.querySelector(`[data-testid="${id}"]`)!.classList.contains('px-1.5')).toBe(true);
    }
    expect(sov.classList.contains('flex-1')).toBe(false);
    const chip = el.querySelector('[data-testid="interp-chip"]')!;
    expect(chip.textContent!.trim()).toBe('Interp. · 1');
    expect(chip.getAttribute('aria-label')).toBe('Interpolated · 1 theaters');
    expect(el.querySelector('wl-interp-chip')!.classList.contains('overflow-hidden')).toBe(true);

    fixture.componentRef.setInput('bp', 'xl');
    await fixture.whenStable();
    expect(sov.classList.contains('flex-1')).toBe(true);
    expect(sov.classList.contains('px-1.5')).toBe(false);
    expect(chip.textContent!.trim()).toBe('Interpolated · 1 theaters');
    expect(chip.getAttribute('aria-label')).toBeNull();
  });

  it('手機（compact）：地圖／陣營切換掛 wl-hit44；桌機不掛', async () => {
    const { fixture } = setup(true);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelector('[data-testid="view-mode-map"]')!.classList.contains('wl-hit44')).toBe(false);
    fixture.componentRef.setInput('compact', true);
    await fixture.whenStable();
    expect(el.querySelector('[data-testid="view-mode-map"]')!.classList.contains('wl-hit44')).toBe(true);
    expect(el.querySelector('[data-testid="camp-layer-toggle"]')!.classList.contains('wl-hit44')).toBe(true);
  });
});
