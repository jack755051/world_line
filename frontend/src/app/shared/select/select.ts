import { DOCUMENT } from '@angular/common';
import { ChangeDetectionStrategy, Component, computed, DestroyRef, ElementRef, inject, input, model, signal, viewChild } from '@angular/core';

export interface WlSelectOption {
  id: string;
  label: string;
}

let nextId = 0;

/**
 * 自製下拉選單（Tai 2026-11-25：原生 <select> 展開是 macOS 藍底打勾選單，不合設計系統）。
 * 觸發鈕沿用 .wl-select 外觀；展開清單是 .wl-paper 浮層（同時間軸／頂列選單），選取項朱紅、滑過 surface-container-high。
 * 無障礙：button[aria-haspopup=listbox] ＋ role=listbox／option（aria-activedescendant）。
 * 鍵盤：Enter／Space／↓ 展開，↑↓ Home End 移動，Enter／Space 選取，Esc 收合並把焦點還給觸發鈕；點外面收合。
 */
@Component({
  selector: 'wl-select',
  changeDetection: ChangeDetectionStrategy.OnPush,
  host: { class: 'wl-select-wrap' },
  template: `
    <button #trigger type="button" class="wl-select text-left" aria-haspopup="listbox"
      [attr.data-testid]="testId()" [attr.aria-expanded]="open()" [attr.aria-controls]="open() ? listId : null"
      [attr.aria-label]="ariaLabel() || null" [attr.data-value]="value()"
      (click)="toggle()" (keydown)="onTriggerKey($event)">
      <span class="block truncate">{{ selectedLabel() }}</span>
    </button>
    <svg class="wl-select-chevron" [class.wl-select-chevron-open]="open()" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" /></svg>
    @if (open()) {
      <div #list role="listbox" tabindex="-1" class="wl-paper wl-select-list wl-text2" [id]="listId"
        [attr.data-testid]="testId() ? testId() + '-list' : null" [attr.aria-label]="ariaLabel() || null"
        [attr.aria-activedescendant]="listId + '-' + active()" (keydown)="onListKey($event)">
        @for (opt of options(); track opt.id; let i = $index) {
          <div role="option" class="wl-select-option" [id]="listId + '-' + i" [attr.data-testid]="optionPrefix() + opt.id"
            [attr.aria-selected]="opt.id === value()" [class.wl-select-option-active]="i === active()"
            (pointerenter)="active.set(i)" (click)="choose(i)">
            <span class="truncate">{{ opt.label }}</span>
            @if (opt.id === value()) {
              <svg class="size-3.5 flex-none" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 6.2 5 8.6l4.5-5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" /></svg>
            }
          </div>
        }
      </div>
    }
  `,
})
export class WlSelect {
  readonly options = input.required<readonly WlSelectOption[]>();
  readonly value = model<string>('');
  readonly ariaLabel = input<string>('');
  /** 觸發鈕的 data-testid；清單是 `<testId>-list` */
  readonly testId = input<string>('');
  /** 選項 data-testid 前綴（`<prefix><id>`） */
  readonly optionPrefix = input<string>('');

  protected readonly listId = `wl-select-${nextId++}`;
  protected readonly open = signal(false);
  protected readonly active = signal(0);
  protected readonly selectedIndex = computed(() => Math.max(0, this.options().findIndex((o) => o.id === this.value())));
  protected readonly selectedLabel = computed(() => this.options()[this.selectedIndex()]?.label ?? '');

  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private readonly trigger = viewChild.required<ElementRef<HTMLButtonElement>>('trigger');
  private readonly list = viewChild<ElementRef<HTMLElement>>('list');

  constructor() {
    const doc = inject(DOCUMENT);
    const onPointer = (e: PointerEvent) => {
      if (this.open() && !this.host.nativeElement.contains(e.target as Node)) this.open.set(false);
    };
    doc.addEventListener('pointerdown', onPointer, true);
    inject(DestroyRef).onDestroy(() => doc.removeEventListener('pointerdown', onPointer, true));
  }

  protected toggle(): void {
    if (this.open()) this.close(true);
    else this.show();
  }

  private show(): void {
    this.active.set(this.selectedIndex());
    this.open.set(true);
    // 清單渲染後把焦點移進去（方向鍵由清單處理）
    setTimeout(() => {
      if (this.open()) this.list()?.nativeElement.focus({ preventScroll: true });
    });
  }

  private close(refocus: boolean): void {
    this.open.set(false);
    if (refocus) this.trigger().nativeElement.focus({ preventScroll: true });
  }

  protected choose(i: number): void {
    const opt = this.options()[i];
    if (opt && opt.id !== this.value()) this.value.set(opt.id);
    this.close(true);
  }

  protected onTriggerKey(e: KeyboardEvent): void {
    if (this.open()) return;
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp' || e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      e.stopPropagation();
      this.show();
    }
  }

  protected onListKey(e: KeyboardEvent): void {
    const n = this.options().length;
    let handled = true;
    switch (e.key) {
      case 'ArrowDown': this.active.set(Math.min(n - 1, this.active() + 1)); break;
      case 'ArrowUp': this.active.set(Math.max(0, this.active() - 1)); break;
      case 'Home': this.active.set(0); break;
      case 'End': this.active.set(n - 1); break;
      case 'Enter':
      case ' ': this.choose(this.active()); break;
      case 'Escape': this.close(true); break;
      case 'Tab': this.open.set(false); handled = false; break;
      default: handled = false;
    }
    if (handled) {
      e.preventDefault();
      e.stopPropagation();
    }
  }
}
