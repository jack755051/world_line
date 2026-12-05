import { TestBed } from '@angular/core/testing';
import { Timeline, type TimelineFocus } from './timeline';

const WW2: TimelineFocus = { domain: { start: '1939-06-01', end: '1945-12-02' }, war: { start: '1939-09-01', end: '1945-09-02' }, shadeFrom: '1942-01-01' };

async function setup(date: string, focus: TimelineFocus | null) {
  const fixture = TestBed.createComponent(Timeline);
  fixture.componentRef.setInput('date', date);
  fixture.componentRef.setInput('focus', focus);
  const emitted: string[] = [];
  fixture.componentInstance.dateChange.subscribe((d) => {
    emitted.push(d);
    fixture.componentRef.setInput('date', d);
  });
  await fixture.whenStable();
  const el = fixture.nativeElement as HTMLElement;
  const q = (id: string) => el.querySelector<HTMLElement>(`[data-testid="${id}"]`);
  const all = (id: string) => [...el.querySelectorAll<HTMLElement>(`[data-testid="${id}"]`)];
  const key = async (k: string, shiftKey = false) => {
    q('timeline-handle')!.dispatchEvent(new KeyboardEvent('keydown', { key: k, shiftKey, bubbles: true, cancelable: true }));
    await fixture.whenStable();
  };
  return { fixture, el, q, all, key, emitted };
}

describe('Timeline 陣營視角縮放（Tai 2026-11-25）', () => {
  it('沒有 focus：完整時間軸，沒有戰爭區段與月刻點', async () => {
    const { q, all } = await setup('1942-06-01', null);
    expect(q('timeline-handle')!.getAttribute('aria-valuemin')).toBe(String(Date.UTC(1937, 6, 1) / 86400000));
    expect(q('timeline-war-band')).toBeNull();
    expect(all('timeline-month-dot').length).toBe(0);
  });

  it('有 focus：範圍縮到 domain，畫兩方陣營區段、開戰／結束標記、每月刻點、每年標字', async () => {
    const { q, all } = await setup('1944-03-01', WW2);
    const h = q('timeline-handle')!;
    expect(h.getAttribute('aria-valuemin')).toBe(String(Date.UTC(1939, 5, 1) / 86400000));
    expect(h.getAttribute('aria-valuemax')).toBe(String(Date.UTC(1945, 11, 2) / 86400000));
    const band = q('timeline-war-band')!;
    // 1942-01-01 在 1939-06-01～1945-12-02 的 40.0%；1945-09-02 在 96.1%
    expect(parseFloat(band.style.left)).toBeCloseTo(40.0, 0);
    expect(parseFloat(band.style.left) + parseFloat(band.style.width)).toBeCloseTo(96.1, 0);
    expect(band.getAttribute('title')).toContain('1942-01-01');
    expect(parseFloat(q('timeline-war-start')!.style.left)).toBeCloseTo(3.9, 0);
    expect(q('timeline-war-end')!.getAttribute('title')).toContain('1945-09-02');
    expect(all('timeline-month-dot').length).toBeGreaterThan(60);
    expect(all('timeline-year-label').map((e) => e.textContent?.trim())).toEqual(['1940', '1941', '1942', '1943', '1944', '1945']);
  });

  it('有 focus：鍵盤、Home／End 夾在 domain 內；輸入 domain 外的日期不夾，改送 focusExit（頁面關閉陣營圖層並提示）', async () => {
    const { q, key, emitted, fixture } = await setup('1945-11-30', WW2);
    await key('ArrowRight');
    expect(emitted.at(-1)).toBe('1945-12-02');
    await key('Home');
    expect(emitted.at(-1)).toBe('1939-06-01');
    await key('ArrowLeft', true);
    expect(emitted.at(-1)).toBe('1939-06-01');
    const exits: string[] = [];
    fixture.componentInstance.focusExit.subscribe((d) => exits.push(d));
    const count = emitted.length;
    const input = q('timeline-date-input') as HTMLInputElement;
    input.value = '1914-08-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await fixture.whenStable();
    expect(exits).toEqual(['1914-08-01']);
    expect(emitted.length).toBe(count); // 沒有默默夾到 1939-06-01
    // domain 內的日期照常
    input.value = '1945-11-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await fixture.whenStable();
    expect(emitted.at(-1)).toBe('1945-11-01');
  });

  it('沒有 focus：輸入超出資料範圍（1908-01-01～1945-09-30）→ 夾到範圍內並送 rangeAdjusted', async () => {
    const { q, emitted, fixture } = await setup('1941-06-01', null);
    const adj: { requested: string; date: string }[] = [];
    fixture.componentInstance.rangeAdjusted.subscribe((a) => adj.push(a));
    const input = q('timeline-date-input') as HTMLInputElement;
    input.value = '1900-01-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await fixture.whenStable();
    expect(emitted.at(-1)).toBe('1908-01-01');
    expect(input.value).toBe('1908-01-01');
    input.value = '2030-01-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await fixture.whenStable();
    expect(emitted.at(-1)).toBe('1945-09-30');
    expect(adj).toEqual([{ requested: '1900-01-01', date: '1908-01-01' }, { requested: '2030-01-01', date: '1945-09-30' }]);
    // 範圍內：不提示
    input.value = '1914-08-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await fixture.whenStable();
    expect(emitted.at(-1)).toBe('1914-08-01');
    expect(adj.length).toBe(2);
  });

  it('focus 拿掉：回到完整時間軸', async () => {
    const { fixture, q } = await setup('1944-03-01', WW2);
    fixture.componentRef.setInput('focus', null);
    await fixture.whenStable();
    expect(q('timeline-war-band')).toBeNull();
    expect(q('timeline-handle')!.getAttribute('aria-valuemax')).toBe(String(Date.UTC(1945, 8, 30) / 86400000));
  });
});

describe('Timeline 陣營視角：起點標籤與資料不完整標示（Tai 2026-11-25）', () => {
  const WW1: TimelineFocus = { domain: { start: '1914-04-28', end: '1919-03-28' }, war: { start: '1914-07-28', end: '1918-12-28' }, shadeFrom: '1914-07-28' };
  const setWidth = async (fixture: Awaited<ReturnType<typeof setup>>['fixture'], w: number) => {
    (fixture.componentInstance as unknown as { barWidth: { set(v: number): void } }).barWidth.set(w);
    await fixture.whenStable();
  };
  const labels = (all: Awaited<ReturnType<typeof setup>>['all']) => all('timeline-year-label').map((x) => x.textContent?.trim());

  it('手機寬度（起點 1939-06 離 1940 不到 48px）：不標 YYYY-MM 起點，1940 照標', async () => {
    const { fixture, q, all } = await setup('1944-03-01', WW2);
    await setWidth(fixture, 350);
    expect(q('timeline-start-label')).toBeNull();
    expect(labels(all)).toContain('1940');
  });

  it('桌機寬度（放得下）：起點 YYYY-MM 與 1940 都標', async () => {
    const { fixture, q, all } = await setup('1944-03-01', WW2);
    await setWidth(fixture, 1200);
    expect(q('timeline-start-label')!.textContent?.trim()).toBe('1939-06');
    expect(labels(all)).toContain('1940');
  });

  it('一般地圖不變：起點標籤優先，太近的年份不標', async () => {
    const { fixture, q } = await setup('1942-06-01', null);
    await setWidth(fixture, 350);
    // 完整時間軸起點 1937-07-01（非 1 月 1 日）照標
    expect(q('timeline-start-label')!.textContent?.trim()).toBe('1937-07');
  });

  it('陣營視角不畫 1937-07 以前的「資料不保證完整」斜線底與 ⓘ；一般地圖照畫', async () => {
    const camp = await setup('1916-06-01', WW1);
    expect(camp.q('timeline-incomplete')).toBeNull();
    expect(camp.q('timeline-incomplete-info')).toBeNull();
    const plain = await setup('1936-06-01', null);
    plain.fixture.componentRef.setInput('earliestData', '1914-01-01');
    await plain.fixture.whenStable();
    expect(plain.q('timeline-incomplete')).not.toBeNull();
    expect(plain.q('timeline-incomplete-info')).not.toBeNull();
  });
});

describe('Timeline 焦點樣式與手機觸控目標', () => {
  it('日期輸入框兩版都用 wl-date-input（:focus-visible 外框），不再 outline-none', async () => {
    for (const compact of [false, true]) {
      const t = await setup('1936-03-07', null);
      t.fixture.componentRef.setInput('compact', compact);
      await t.fixture.whenStable();
      const input = t.q('timeline-date-input')!;
      expect(input.classList.contains('wl-date-input')).toBe(true);
      expect(input.classList.contains('outline-none')).toBe(false);
    }
  });

  it('手機（compact）：播放、日期、把手、ⓘ 掛 wl-hit44（可點範圍 ≥44×44）；桌機不掛', async () => {
    const ids = ['timeline-play', 'timeline-date-button', 'timeline-handle', 'timeline-incomplete-info'];
    const mobile = await setup('1936-03-07', null);
    mobile.fixture.componentRef.setInput('compact', true);
    await mobile.fixture.whenStable();
    for (const id of ids) expect(mobile.q(id)!.classList.contains('wl-hit44'), id).toBe(true);
    const desk = await setup('1936-03-07', null);
    for (const id of ids) expect(desk.q(id)!.classList.contains('wl-hit44'), id).toBe(false);
  });
});

describe('Timeline 日期輸入框：focus 時全選', () => {
  it('精簡版：focus 後值換成完整日期且整段被選取（直接輸入就覆蓋舊值）；commitInput 行為不變', async () => {
    const tl = await setup('1941-06-22', null);
    tl.fixture.componentRef.setInput('compact', true);
    await tl.fixture.whenStable();
    const input = tl.q('timeline-date-input') as HTMLInputElement;
    expect(input.value).toBe('1941-06');
    input.focus();
    input.dispatchEvent(new FocusEvent('focus'));
    await tl.fixture.whenStable();
    expect(input.value).toBe('1941-06-22');
    expect([input.selectionStart, input.selectionEnd]).toEqual([0, 10]);
    input.value = '1942-01-01';
    input.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter' }));
    await tl.fixture.whenStable();
    expect(tl.emitted.at(-1)).toBe('1942-01-01');
  });
});
