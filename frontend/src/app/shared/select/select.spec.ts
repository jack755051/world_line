import { TestBed } from '@angular/core/testing';
import { WlSelect } from './select';

const OPTS = [
  { id: 'ww1', label: '第一次世界大戰' },
  { id: 'ww2', label: '第二次世界大戰' },
];

async function setup(value = 'ww2') {
  const fixture = TestBed.createComponent(WlSelect);
  fixture.componentRef.setInput('options', OPTS);
  fixture.componentRef.setInput('value', value);
  fixture.componentRef.setInput('testId', 'sys');
  fixture.componentRef.setInput('optionPrefix', 'sys-');
  fixture.componentRef.setInput('ariaLabel', '體系');
  document.body.appendChild(fixture.nativeElement);
  await fixture.whenStable();
  const el = fixture.nativeElement as HTMLElement;
  const q = (id: string) => el.querySelector<HTMLElement>(`[data-testid="${id}"]`);
  const key = (target: HTMLElement, k: string) => target.dispatchEvent(new KeyboardEvent('keydown', { key: k, bubbles: true, cancelable: true }));
  const changes: string[] = [];
  fixture.componentInstance.value.subscribe((v) => changes.push(v));
  return { fixture, el, q, key, changes };
}

describe('WlSelect（自製下拉，Tai 2026-11-25）', () => {
  afterEach(() => document.body.querySelectorAll('wl-select').forEach((n) => n.remove()));

  it('關著：觸發鈕顯示目前選項、aria-haspopup=listbox、aria-expanded=false，沒有清單', async () => {
    const { q } = await setup();
    const btn = q('sys')!;
    expect(btn.tagName).toBe('BUTTON');
    expect(btn.textContent).toContain('第二次世界大戰');
    expect(btn.getAttribute('aria-haspopup')).toBe('listbox');
    expect(btn.getAttribute('aria-expanded')).toBe('false');
    expect(q('sys-list')).toBeNull();
  });

  it('點開：role=listbox／option，目前選項 aria-selected；點選項改值並收合', async () => {
    const { fixture, q, changes } = await setup();
    q('sys')!.click();
    await fixture.whenStable();
    expect(q('sys')!.getAttribute('aria-expanded')).toBe('true');
    expect(q('sys-list')!.getAttribute('role')).toBe('listbox');
    expect(q('sys-ww2')!.getAttribute('role')).toBe('option');
    expect(q('sys-ww2')!.getAttribute('aria-selected')).toBe('true');
    expect(q('sys-ww1')!.getAttribute('aria-selected')).toBe('false');
    q('sys-ww1')!.click();
    await fixture.whenStable();
    expect(changes).toEqual(['ww1']);
    expect(q('sys-list')).toBeNull();
    expect(q('sys')!.textContent).toContain('第一次世界大戰');
    expect(document.activeElement).toBe(q('sys'));
  });

  it('鍵盤：↓ 展開、↑ 移動、Enter 選取；Esc 收合並把焦點還給觸發鈕', async () => {
    const { fixture, q, key, changes } = await setup();
    key(q('sys')!, 'ArrowDown');
    await fixture.whenStable();
    const list = q('sys-list')!;
    expect(list).not.toBeNull();
    expect(list.getAttribute('aria-activedescendant')).toBe(q('sys-ww2')!.id);
    key(list, 'ArrowUp');
    await fixture.whenStable();
    expect(list.getAttribute('aria-activedescendant')).toBe(q('sys-ww1')!.id);
    key(list, 'Enter');
    await fixture.whenStable();
    expect(changes).toEqual(['ww1']);
    expect(q('sys-list')).toBeNull();

    key(q('sys')!, 'Enter');
    await fixture.whenStable();
    key(q('sys-list')!, 'Escape');
    await fixture.whenStable();
    expect(q('sys-list')).toBeNull();
    expect(changes).toEqual(['ww1']);
    expect(document.activeElement).toBe(q('sys'));
  });

  it('點外面收合、不改值', async () => {
    const { fixture, q, changes } = await setup();
    q('sys')!.click();
    await fixture.whenStable();
    document.body.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
    await fixture.whenStable();
    expect(q('sys-list')).toBeNull();
    expect(changes).toEqual([]);
  });
});
