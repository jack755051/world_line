import {
  afterNextRender,
  afterRenderEffect,
  Injector,
  untracked,
  ChangeDetectionStrategy,
  Component,
  DestroyRef,
  ElementRef,
  computed,
  inject,
  input,
  output,
  signal,
  viewChild,
} from '@angular/core';
import { DOCUMENT } from '@angular/common';
import { LucideCalendar, LucideEllipsis, LucideInfo, LucidePause, LucidePlay } from '@lucide/angular';
import type { TimelineSnapshotDto } from '../../core/api/api-types';
import type { LoadStatus } from '../../core/atlas-data';
import { addDays, addMonths, clampDate, isIsoDate, toDayNumber } from '../../core/dates';
import { DATA_RANGE, clampToRange } from '../../core/date-range';
import { t, type I18nKey, type Lang } from '../../core/i18n';
import { COMPLETE_FROM, dateAt, fraction, labelStep, monthTicks, nextSnapshotDate, prevSnapshotDate, rangeFor, yearTicks, type Range } from './timeline-scale';
import { timelineShortcut } from './timeline-keys';

export type TimelineSpeed = 'day' | 'week' | 'month';
/** 陣營視角的時間軸縮放：domain＝可選範圍；war＝戰爭起訖；shadeFrom＝兩方陣營都正式存在的起日。 */
export interface TimelineFocus {
  domain: Range;
  war: Range;
  shadeFrom: string;
}
const SPEEDS: readonly TimelineSpeed[] = ['day', 'week', 'month'];

/**
 * 時間軸（PRD §8.3 方案 A，Tai 2026-11-03 16:35 選定；ARCHITECTURE M3-a）。
 * 單行約 48px：播放鍵、日期按鈕（可直接輸入）、全寬滑桿（每 5 年文字刻度＋每年小點）、「⋯」選單（速度，預設每秒 1 週；上一個／下一個快照）。
 * 資料不完整改為日期旁的 ⓘ（首次造訪的 toast 由頁面負責）。分洲軌道與事件色帶已拿掉。
 * 拖曳、點擊都只送 `dateChange`，冷跳／熱跳沿用頁面 `setDate` 的既有邏輯。
 */
@Component({
  selector: 'wl-timeline',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [LucidePlay, LucidePause, LucideCalendar, LucideInfo, LucideEllipsis],
  host: { class: 'block h-full' },
  styles: `
    .rail { position: absolute; left: 0; right: 0; top: 50%; height: 4px; margin-top: -8px; border-radius: 2px; background: var(--wl-color-surface-container-high); }
    .rail-incomplete { position: absolute; left: 0; top: 50%; height: 4px; margin-top: -8px; border-radius: 2px 0 0 2px;
      background: repeating-linear-gradient(135deg, var(--wl-color-surface-container-high) 0 3px, var(--wl-color-surface-dim) 3px 6px); }
    .dot { position: absolute; top: 50%; width: 3px; height: 3px; margin: 1px 0 0 -1.5px; border-radius: 9999px; background: var(--wl-color-outline-variant); }
    .dot.major { width: 1px; height: 5px; margin: 0 0 0 -0.5px; border-radius: 0; background: var(--wl-color-outline); }
    .dot.month { width: 1px; height: 3px; margin: 1px 0 0 -0.5px; border-radius: 0; }
    /* 陣營視角（Tai 2026-11-25）：兩方陣營都正式存在的區段淡朱紅底；開戰／結束各一條朱紅短線 */
    .war-band { position: absolute; top: 50%; height: 10px; margin-top: -11px; border-radius: 2px; background: color-mix(in srgb, var(--wl-color-primary) 16%, transparent); }
    .war-mark { position: absolute; top: 50%; width: 2px; height: 14px; margin: -13px 0 0 -1px; border-radius: 1px; background: var(--wl-color-primary); }
  `,
  template: `
    @if (compact()) {
      <!-- §12 手機：56px 兩行（上行 24px：播放 32px、日期 YYYY-MM、⋯；下行 32px：滑桿左右 16px、把手 24px、每 10 年一個年份）；M1：不加上一步／下一步 -->
      <section data-testid="timeline" data-compact="true" class="relative flex h-full flex-col border-t border-wl-outline-variant bg-wl-surface"
        [attr.aria-label]="lang() === 'en' ? 'Timeline' : '時間軸'">
        <div class="flex h-[24px] flex-none items-center gap-2 px-3 pt-1">
          <button type="button" class="wl-icon-btn wl-outlined flex-none" [class.!size-8]="compact()" [class.relative]="compact()" [class.wl-hit44]="compact()" data-testid="timeline-play" [attr.aria-pressed]="playing()" [attr.data-playing]="playing() ? 'true' : null"
            [attr.aria-label]="playing() ? tr('timeline.pause') : tr('timeline.play')" [attr.title]="(playing() ? tr('timeline.pause') : tr('timeline.play')) + '（' + tr('timeline.key.space') + '）'"
            (click)="togglePlay()">
            @if (playing()) { <svg lucidePause class="size-3.5"></svg> } @else { <svg lucidePlay class="size-3.5"></svg> }
          </button>

          <!-- 日期按鈕：外觀是按鈕，點了可直接輸入 YYYY-MM-DD（沿用既有日期欄，Enter／離開時送出） -->
          <label data-testid="timeline-date-button" class="flex h-7 flex-none cursor-text items-center gap-1.5 rounded-wl-md border border-wl-outline bg-wl-surface-bright px-2 hover:bg-wl-surface-container"
            [class.relative]="compact()" [class.wl-hit44]="compact()">
            <svg lucideCalendar class="size-3.5 flex-none text-wl-on-surface-variant" aria-hidden="true"></svg>
            <span class="sr-only">{{ tr('timeline.dateInput') }}</span>
            <input data-testid="timeline-date-input" type="text" inputmode="numeric" placeholder="YYYY-MM-DD" maxlength="10"
              [class.w-[84px]]="!compact() || editing()" [class.w-[60px]]="compact() && !editing()" class="wl-date-input bg-transparent wl-text2 font-semibold text-wl-on-surface tabular-nums"
              [value]="inputValue()" (focus)="onInputFocus($event)" (keydown.enter)="commitInput($event)" (blur)="editing.set(false); commitInput($event)" (keydown.escape)="cancelInput($event)" />
          </label>
          @if (incomplete()) {
            <span data-testid="timeline-incomplete-info" tabindex="0" role="img" class="flex size-6 flex-none items-center justify-center rounded-full text-wl-on-surface-variant hover:bg-wl-surface-container focus-visible:outline-2 focus-visible:outline-wl-primary"
              [class.relative]="compact()" [class.wl-hit44]="compact()" [attr.aria-label]="tr('map.incomplete')" [attr.title]="tr('map.incomplete')"><svg lucideInfo class="size-4" aria-hidden="true"></svg></span>
          }

          <span class="flex-1"></span>
          <!-- ⋯ 選單 -->
          <div class="relative flex-none">
            <button type="button" #menuBtn class="wl-icon-btn" data-testid="timeline-menu-button" aria-haspopup="menu" [attr.aria-expanded]="menuOpen()"
              [attr.aria-label]="tr('timeline.menu')" [attr.title]="tr('timeline.menu')" (click)="toggleMenu()"><svg lucideEllipsis class="size-4"></svg></button>
            @if (menuOpen()) {
              <div data-testid="timeline-menu" role="menu" class="wl-paper absolute bottom-full right-0 z-30 mb-2 w-[220px] p-1 wl-text2 shadow-[var(--wl-shadow-panel)]">
                <div class="px-2 pt-1 pb-0.5 wl-label text-wl-on-surface-variant">{{ tr('timeline.speed') }}</div>
                @for (sp of speeds; track sp) {
                  <button type="button" role="menuitemradio" data-testid="timeline-speed-option" [attr.data-speed]="sp" [attr.aria-checked]="speed() === sp"
                    class="flex w-full items-center justify-between rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container" (click)="setSpeed(sp)">
                    <span class="tabular-nums">{{ speedText(sp) }}</span>@if (speed() === sp) { <span aria-hidden="true">✓</span> }
                  </button>
                }
                <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
                <button type="button" role="menuitem" data-testid="timeline-prev-snapshot" [disabled]="!prevDate()"
                  class="flex w-full rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container disabled:opacity-40" (click)="goPrev()">{{ tr('timeline.prev') }}</button>
                <button type="button" role="menuitem" data-testid="timeline-next-snapshot" [disabled]="!nextDate()"
                  class="flex w-full rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container disabled:opacity-40" (click)="goNext()">{{ tr('timeline.next') }}</button>
                @if (snapshotsStatus() === 'error') {
                  <div data-testid="timeline-error" class="px-2 py-1 text-wl-error">{{ tr('timeline.error') }}・<button type="button" class="wl-link" (click)="retry.emit()">{{ tr('map.retry') }}</button></div>
                }
                <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
                <div data-testid="timeline-keys-help" class="px-2 py-1 text-[11px] leading-[16px] text-wl-on-surface-variant">{{ tr('timeline.keys') }}</div>
              </div>
            }
          </div>
        </div>
        <div class="flex h-[32px] flex-none items-stretch">
          <!-- 全寬滑桿 -->
          <div #bar data-testid="timeline-slider" class="relative h-full min-w-0 flex-1 cursor-pointer select-none touch-none" [class.mx-2]="!compact()" [class.mx-4]="compact()" (pointerdown)="onPointerDown($event)">
            <div class="rail"></div>
            @if (incompleteWidth() > 0) {
              <div data-testid="timeline-incomplete" class="rail-incomplete" [style.width.%]="incompleteWidth() * 100"></div>
            }
            @if (warBand(); as wb) {
              <div data-testid="timeline-war-band" class="war-band pointer-events-none" [style.left.%]="wb.from * 100" [style.width.%]="(wb.to - wb.from) * 100" [attr.title]="wb.bandTitle"></div>
              <div data-testid="timeline-war-start" class="war-mark pointer-events-none" [style.left.%]="wb.start * 100" [attr.title]="wb.startTitle"></div>
              <div data-testid="timeline-war-end" class="war-mark pointer-events-none" [style.left.%]="wb.end * 100" [attr.title]="wb.endTitle"></div>
            }
            @for (m of months(); track m.date) {
              <div class="dot month pointer-events-none" data-testid="timeline-month-dot" [style.left.%]="m.f * 100"></div>
            }
            @for (y of years(); track y.date) {
              <div class="dot pointer-events-none" data-testid="timeline-year-dot" [class.major]="!!y.label" [style.left.%]="y.f * 100"></div>
              @if (y.label) {
                <span data-testid="timeline-year-label" [class.mt-[6px]]="!compact()" [class.mt-[1px]]="compact()" class="pointer-events-none absolute top-1/2 -translate-x-1/2 font-wl-serif text-[12px] leading-[14px] text-wl-on-surface-variant tabular-nums"
                  [style.left.%]="y.f * 100">{{ y.label }}</span>
              }
            }
            @if (startLabel(); as sl) {
              <span data-testid="timeline-start-label" [class.mt-[6px]]="!compact()" [class.mt-[1px]]="compact()" class="pointer-events-none absolute left-0 top-1/2 font-wl-serif text-[12px] leading-[14px] text-wl-on-surface-variant tabular-nums">{{ sl }}</span>
            }
            <div data-testid="timeline-handle" role="slider" tabindex="0"
              [class.-mt-[12px]]="!compact()" [class.-ml-[6px]]="!compact()" [class.size-3]="!compact()" [class.-mt-[20px]]="compact()" [class.-ml-[12px]]="compact()" [class.size-6]="compact()" [class.wl-hit44]="compact()"
              class="absolute top-1/2 rounded-full border-2 border-wl-surface bg-wl-primary shadow outline-offset-2 focus-visible:outline-2 focus-visible:outline-wl-primary"
              [style.left.%]="handleF() * 100" [attr.aria-label]="tr('timeline.handle')" [attr.aria-valuemin]="dayMin()" [attr.aria-valuemax]="dayMax()"
              [attr.aria-valuenow]="dayNow()" [attr.aria-valuetext]="date()" (keydown)="onKey($event)" (pointerdown)="onPointerDown($event)"></div>
            @if (dragging()) {
              <!-- 拖動時把手上方浮出 YYYY-MM（§12-2） -->
              <span data-testid="timeline-drag-tip" class="wl-paper pointer-events-none absolute bottom-full z-30 mb-1 -translate-x-1/2 whitespace-nowrap px-1.5 py-0.5 font-mono text-[12px] tabular-nums"
                [style.left.%]="handleF() * 100">{{ date().slice(0, 7) }}</span>
            }
          </div>

        </div>
      </section>
    } @else {
    <section data-testid="timeline" class="relative flex h-full items-center gap-2 border-t border-wl-outline-variant bg-wl-surface px-3"
      [attr.aria-label]="lang() === 'en' ? 'Timeline' : '時間軸'">
      <button type="button" class="wl-icon-btn wl-outlined flex-none" [class.!size-8]="compact()" [class.relative]="compact()" [class.wl-hit44]="compact()" data-testid="timeline-play" [attr.aria-pressed]="playing()" [attr.data-playing]="playing() ? 'true' : null"
        [attr.aria-label]="playing() ? tr('timeline.pause') : tr('timeline.play')" [attr.title]="(playing() ? tr('timeline.pause') : tr('timeline.play')) + '（' + tr('timeline.key.space') + '）'"
        (click)="togglePlay()">
        @if (playing()) { <svg lucidePause class="size-3.5"></svg> } @else { <svg lucidePlay class="size-3.5"></svg> }
      </button>

      <!-- 日期按鈕：外觀是按鈕，點了可直接輸入 YYYY-MM-DD（沿用既有日期欄，Enter／離開時送出） -->
      <label data-testid="timeline-date-button" class="flex h-7 flex-none cursor-text items-center gap-1.5 rounded-wl-md border border-wl-outline bg-wl-surface-bright px-2 hover:bg-wl-surface-container"
            [class.relative]="compact()" [class.wl-hit44]="compact()">
        <svg lucideCalendar class="size-3.5 flex-none text-wl-on-surface-variant" aria-hidden="true"></svg>
        <span class="sr-only">{{ tr('timeline.dateInput') }}</span>
        <input data-testid="timeline-date-input" type="text" inputmode="numeric" placeholder="YYYY-MM-DD" maxlength="10"
          [class.w-[84px]]="!compact() || editing()" [class.w-[60px]]="compact() && !editing()" class="wl-date-input bg-transparent wl-text2 font-semibold text-wl-on-surface tabular-nums"
          [value]="inputValue()" (focus)="onInputFocus($event)" (keydown.enter)="commitInput($event)" (blur)="editing.set(false); commitInput($event)" (keydown.escape)="cancelInput($event)" />
      </label>
      @if (incomplete()) {
        <span data-testid="timeline-incomplete-info" tabindex="0" role="img" class="flex size-6 flex-none items-center justify-center rounded-full text-wl-on-surface-variant hover:bg-wl-surface-container focus-visible:outline-2 focus-visible:outline-wl-primary"
          [attr.aria-label]="tr('map.incomplete')" [attr.title]="tr('map.incomplete')"><svg lucideInfo class="size-4" aria-hidden="true"></svg></span>
      }

      <!-- 全寬滑桿 -->
      <div #bar data-testid="timeline-slider" class="relative h-full min-w-0 flex-1 cursor-pointer select-none touch-none" [class.mx-2]="!compact()" [class.mx-4]="compact()" (pointerdown)="onPointerDown($event)">
        <div class="rail"></div>
        @if (incompleteWidth() > 0) {
          <div data-testid="timeline-incomplete" class="rail-incomplete" [style.width.%]="incompleteWidth() * 100"></div>
        }
        @if (warBand(); as wb) {
          <div data-testid="timeline-war-band" class="war-band pointer-events-none" [style.left.%]="wb.from * 100" [style.width.%]="(wb.to - wb.from) * 100" [attr.title]="wb.bandTitle"></div>
          <div data-testid="timeline-war-start" class="war-mark pointer-events-none" [style.left.%]="wb.start * 100" [attr.title]="wb.startTitle"></div>
          <div data-testid="timeline-war-end" class="war-mark pointer-events-none" [style.left.%]="wb.end * 100" [attr.title]="wb.endTitle"></div>
        }
        @for (m of months(); track m.date) {
          <div class="dot month pointer-events-none" data-testid="timeline-month-dot" [style.left.%]="m.f * 100"></div>
        }
        @for (y of years(); track y.date) {
          <div class="dot pointer-events-none" data-testid="timeline-year-dot" [class.major]="!!y.label" [style.left.%]="y.f * 100"></div>
          @if (y.label) {
            <span data-testid="timeline-year-label" [class.mt-[6px]]="!compact()" [class.mt-[1px]]="compact()" class="pointer-events-none absolute top-1/2 -translate-x-1/2 font-wl-serif text-[12px] leading-[14px] text-wl-on-surface-variant tabular-nums"
              [style.left.%]="y.f * 100">{{ y.label }}</span>
          }
        }
        @if (startLabel(); as sl) {
          <span data-testid="timeline-start-label" [class.mt-[6px]]="!compact()" [class.mt-[1px]]="compact()" class="pointer-events-none absolute left-0 top-1/2 font-wl-serif text-[12px] leading-[14px] text-wl-on-surface-variant tabular-nums">{{ sl }}</span>
        }
        <div data-testid="timeline-handle" role="slider" tabindex="0"
          [class.-mt-[12px]]="!compact()" [class.-ml-[6px]]="!compact()" [class.size-3]="!compact()" [class.-mt-[20px]]="compact()" [class.-ml-[12px]]="compact()" [class.size-6]="compact()" [class.wl-hit44]="compact()"
          class="absolute top-1/2 rounded-full border-2 border-wl-surface bg-wl-primary shadow outline-offset-2 focus-visible:outline-2 focus-visible:outline-wl-primary"
          [style.left.%]="handleF() * 100" [attr.aria-label]="tr('timeline.handle')" [attr.aria-valuemin]="dayMin()" [attr.aria-valuemax]="dayMax()"
          [attr.aria-valuenow]="dayNow()" [attr.aria-valuetext]="date()" (keydown)="onKey($event)" (pointerdown)="onPointerDown($event)"></div>
        @if (dragging()) {
          <!-- 拖動時把手上方浮出 YYYY-MM（§12-2） -->
          <span data-testid="timeline-drag-tip" class="wl-paper pointer-events-none absolute bottom-full z-30 mb-1 -translate-x-1/2 whitespace-nowrap px-1.5 py-0.5 font-mono text-[12px] tabular-nums"
            [style.left.%]="handleF() * 100">{{ date().slice(0, 7) }}</span>
        }
      </div>

      <!-- ⋯ 選單 -->
      <div class="relative flex-none">
        <button type="button" #menuBtn class="wl-icon-btn" data-testid="timeline-menu-button" aria-haspopup="menu" [attr.aria-expanded]="menuOpen()"
          [attr.aria-label]="tr('timeline.menu')" [attr.title]="tr('timeline.menu')" (click)="toggleMenu()"><svg lucideEllipsis class="size-4"></svg></button>
        @if (menuOpen()) {
          <div data-testid="timeline-menu" role="menu" class="wl-paper absolute bottom-full right-0 z-30 mb-2 w-[220px] p-1 wl-text2 shadow-[var(--wl-shadow-panel)]">
            <div class="px-2 pt-1 pb-0.5 wl-label text-wl-on-surface-variant">{{ tr('timeline.speed') }}</div>
            @for (sp of speeds; track sp) {
              <button type="button" role="menuitemradio" data-testid="timeline-speed-option" [attr.data-speed]="sp" [attr.aria-checked]="speed() === sp"
                class="flex w-full items-center justify-between rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container" (click)="setSpeed(sp)">
                <span class="tabular-nums">{{ speedText(sp) }}</span>@if (speed() === sp) { <span aria-hidden="true">✓</span> }
              </button>
            }
            <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
            <button type="button" role="menuitem" data-testid="timeline-prev-snapshot" [disabled]="!prevDate()"
              class="flex w-full rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container disabled:opacity-40" (click)="goPrev()">{{ tr('timeline.prev') }}</button>
            <button type="button" role="menuitem" data-testid="timeline-next-snapshot" [disabled]="!nextDate()"
              class="flex w-full rounded-wl-sm px-2 py-1 text-left hover:bg-wl-surface-container disabled:opacity-40" (click)="goNext()">{{ tr('timeline.next') }}</button>
            @if (snapshotsStatus() === 'error') {
              <div data-testid="timeline-error" class="px-2 py-1 text-wl-error">{{ tr('timeline.error') }}・<button type="button" class="wl-link" (click)="retry.emit()">{{ tr('map.retry') }}</button></div>
            }
            <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
            <div data-testid="timeline-keys-help" class="px-2 py-1 text-[11px] leading-[16px] text-wl-on-surface-variant">{{ tr('timeline.keys') }}</div>
          </div>
        }
      </div>
    </section>
    }
  `,
})
export class Timeline {
  readonly date = input.required<string>();
  readonly snapshots = input<TimelineSnapshotDto[]>([]);
  readonly snapshotsStatus = input<LoadStatus>('idle');
  /** 其他資料（事件）的最早日期；早於預設起點時，時間軸起點往前延伸。 */
  readonly earliestData = input<string | null>(null);
  readonly lang = input<Lang>('zh-Hant');
  /** 地圖資料與繪製都完成（播放等它為真才前進下一格，不會一路閃載入中）。 */
  readonly ready = input(true);
  readonly dateChange = output<string>();
  /** 播放開始／停止（頁面據此在播放時不顯示地圖載入指示）。 */
  readonly playingChange = output<boolean>();
  readonly retry = output<void>();
  readonly invalidInput = output<string>();
  /** 輸入的日期超出資料支援範圍（DATA_RANGE），已夾到範圍內（dateChange 送的是 date）；頁面顯示提示。 */
  readonly rangeAdjusted = output<{ requested: string; date: string }>();
  /** 陣營視角中輸入了這場戰爭時間軸以外的日期（原值；未送 dateChange）；頁面決定關閉陣營圖層並提示。 */
  readonly focusExit = output<string>();
  /** §12：手機（或高度 <500px）兩行精簡版。 */
  readonly compact = input(false);
  /**
   * 陣營視角（Tai 2026-11-25）：時間軸縮到那場戰爭（domain＝戰爭起訖前後各 3 個月），拖曳／播放／鍵盤／輸入都夾在 domain 內；
   * 淡底標出兩方陣營都正式存在的區段 [shadeFrom, war.end]，並標開戰／結束。null＝完整時間軸。
   */
  readonly focus = input<TimelineFocus | null>(null);
  protected readonly editing = signal(false);
  private readonly injector = inject(Injector);
  protected readonly dragging = signal(false);
  /** 滑桿實際寬度（年份標籤避讓用）。 */
  private readonly barWidth = signal(0);
  /** 精簡版平常只顯示 YYYY-MM，編輯時顯示完整日期。 */
  protected readonly inputValue = computed(() => (this.compact() && !this.editing() ? this.date().slice(0, 7) : this.date()));

  protected readonly speeds = SPEEDS;
  protected readonly playing = signal(false);
  protected readonly speed = signal<TimelineSpeed>('week');
  protected readonly menuOpen = signal(false);
  private readonly bar = viewChild.required<ElementRef<HTMLDivElement>>('bar');
  private readonly menuBtn = viewChild<ElementRef<HTMLButtonElement>>('menuBtn');
  private readonly host = inject<ElementRef<HTMLElement>>(ElementRef);
  private timer: ReturnType<typeof setInterval> | undefined;

  protected readonly range = computed(() => {
    const dates = this.snapshots().map((s) => s.attestedPeriod?.start ?? s.asOf);
    const extra = this.earliestData();
    if (extra && isIsoDate(extra)) dates.push(extra);
    const earliest = dates.length ? dates.reduce((a, b) => (a < b ? a : b)) : null;
    return this.focus()?.domain ?? rangeFor(earliest);
  });
  /** 陣營視角的戰爭區段（比例座標＋說明文字）。 */
  protected readonly warBand = computed(() => {
    const f = this.focus();
    if (!f) return null;
    const r = this.range();
    return {
      from: fraction(f.shadeFrom, r), to: fraction(f.war.end, r), start: fraction(f.war.start, r), end: fraction(f.war.end, r),
      bandTitle: t('timeline.bothCamps', this.lang(), { from: f.shadeFrom, to: f.war.end }),
      startTitle: t('timeline.warStart', this.lang(), { date: f.war.start }),
      endTitle: t('timeline.warEnd', this.lang(), { date: f.war.end }),
    };
  });
  /** 縮放到單場戰爭時每月一個小刻點（每月至少 4px 才畫）。 */
  protected readonly months = computed(() => {
    if (!this.focus()) return [];
    const r = this.range();
    const months = (toDayNumber(r.end) - toDayNumber(r.start)) / 30.44;
    const w = this.barWidth();
    return w > 0 && w / months < 4 ? [] : monthTicks(r);
  });
  /**
   * 年份文字刻度（§12）：每個標籤至少 36px，間隔從 1／5／10／20 年挑放得下的最小者（手機至少 10 年）；每年一個小點。
   * 有起點標籤時，離左端不到 72px 的年份不標字（避免疊字，刻點照畫）。
   */
  protected readonly labelEvery = computed(() => {
    const w = this.barWidth();
    // 手機完整時間軸至少每 10 年一個；縮到單場戰爭時（只有幾年）每年都可以標
    const minStep = this.compact() && !this.focus() ? 10 : 1;
    return w > 0 ? labelStep(w, this.range(), minStep) : this.focus() ? 1 : this.compact() ? 10 : 5;
  });
  private readonly rawYears = computed(() => yearTicks(this.range(), 16, this.labelEvery()));
  /**
   * 起點標籤佔用的寬度（比例）：左端這麼近的年份標籤會與它疊字。
   * YYYY-MM 標籤約 48px（靠左）、年份標籤置中約半寬 15px，再留 8px 間距 → 72px（原 48px 在手機上仍會黏成「1914-041915」）。
   */
  private readonly startGap = computed(() => {
    const w = this.barWidth();
    return w > 0 ? 72 / w : 0.05;
  });
  protected readonly years = computed(() => {
    const ys = this.rawYears();
    const w = this.barWidth();
    const minF = this.startLabel() ? this.startGap() : -1;
    return ys.map((y) => (y.label && (y.f < minF || (w > 0 && (1 - y.f) * w < 14)) ? { ...y, label: undefined } : y));
  });
  /**
   * 起點不是 1 月 1 日時左端標 YYYY-MM。陣營視角（縮到單場戰爭，起點常在年中，如 1939-06）改成年份優先：
   * 左端 72px 內有年份標籤就不標起點，免得手機上把下一個年份（1940）擠掉（Tai 2026-11-25）。
   */
  protected readonly startLabel = computed(() => {
    const r = this.range();
    if (r.start.slice(5) === '01-01') return null;
    if (this.focus() && this.rawYears().some((y) => y.label && y.f < this.startGap())) return null;
    return r.start.slice(0, 7);
  });
  protected readonly handleF = computed(() => fraction(this.date(), this.range()));
  /** 1937-07 以前「資料不保證完整」的斜線底與 ⓘ：只在一般地圖；陣營視角（focus）不標（Tai 2026-11-25）。 */
  protected readonly incompleteWidth = computed(() => (!this.focus() && this.range().start < COMPLETE_FROM ? fraction(COMPLETE_FROM, this.range()) : 0));
  protected readonly incomplete = computed(() => !this.focus() && this.date() < COMPLETE_FROM);
  protected readonly dayMin = computed(() => toDayNumber(this.range().start));
  protected readonly dayMax = computed(() => toDayNumber(this.range().end));
  protected readonly dayNow = computed(() => toDayNumber(this.date()));
  private readonly snapDates = computed(() => this.snapshots().map((s) => s.asOf));
  protected readonly prevDate = computed(() => prevSnapshotDate(this.snapDates(), this.date()));
  protected readonly nextDate = computed(() => nextSnapshotDate(this.snapDates(), this.date()));

  constructor() {
    // 滑桿寬度（換斷點時 #bar 會重建，所以每次渲染後重新觀察）
    let ro: ResizeObserver | undefined;
    let observed: Element | undefined;
    afterRenderEffect(() => {
      const el = this.bar().nativeElement;
      if (el === observed || typeof ResizeObserver === 'undefined') return;
      ro?.disconnect();
      observed = el;
      ro = new ResizeObserver(() => this.barWidth.set(el.getBoundingClientRect().width));
      ro.observe(el);
      untracked(() => this.barWidth.set(el.getBoundingClientRect().width));
    });
    inject(DestroyRef).onDestroy(() => ro?.disconnect());
    const doc = inject(DOCUMENT);
    const onKeydown = (e: KeyboardEvent) => this.onGlobalKey(e);
    const onPointer = (e: PointerEvent) => {
      if (this.menuOpen() && !this.host.nativeElement.querySelector('[data-testid=timeline-menu]')?.parentElement?.contains(e.target as Node)) this.closeMenu(false);
    };
    // capture：地圖 canvas 有焦點時也由時間軸處理方向鍵（攔下 MapLibre 的鍵盤平移，避免同時移地圖又換日期）
    doc.addEventListener('keydown', onKeydown, true);
    doc.addEventListener('pointerdown', onPointer, true);
    inject(DestroyRef).onDestroy(() => {
      clearInterval(this.timer);
      doc.removeEventListener('keydown', onKeydown, true);
      doc.removeEventListener('pointerdown', onPointer, true);
    });
  }

  protected tr(key: I18nKey): string {
    return t(key, this.lang());
  }
  protected speedText(sp: TimelineSpeed): string {
    return this.tr(sp === 'day' ? 'timeline.speed.day' : sp === 'week' ? 'timeline.speed.week' : 'timeline.speed.month');
  }

  protected toggleMenu(): void {
    this.menuOpen.set(!this.menuOpen());
  }
  protected closeMenu(refocus: boolean): void {
    this.menuOpen.set(false);
    if (refocus) this.menuBtn()?.nativeElement.focus();
  }
  protected setSpeed(sp: TimelineSpeed): void {
    this.speed.set(sp);
  }

  protected goPrev(): void {
    const d = this.prevDate();
    if (d) this.emit(d);
  }
  protected goNext(): void {
    const d = this.nextDate();
    if (d) this.emit(d);
  }

  private emit(d: string): void {
    const r = this.range();
    this.dateChange.emit(clampDate(d, r.start, r.end));
  }

  /** 全域快捷鍵：空白鍵播放、←／→ 一週、Shift＋←／→ 一年；輸入框、選單、修飾鍵一律不作用（timeline-keys.ts）。 */
  private onGlobalKey(e: KeyboardEvent): void {
    if (e.key === 'Escape' && this.menuOpen()) {
      e.preventDefault();
      this.closeMenu(true);
      return;
    }
    const s = timelineShortcut(e);
    if (!s) return;
    e.preventDefault();
    e.stopPropagation();
    if (s.kind === 'toggle') this.togglePlay();
    else this.step(s.unit, s.dir);
  }

  private step(unit: 'week' | 'year', dir: 1 | -1): void {
    const cur = this.date();
    this.emit(unit === 'week' ? addDays(cur, 7 * dir) : addMonths(cur, 12 * dir));
  }

  protected togglePlay(): void {
    if (this.playing()) {
      this.stop();
      return;
    }
    this.playing.set(true);
    this.playingChange.emit(true);
    // 每 100ms 檢查一次：距上一格至少 1 秒「而且」上一格的地圖已畫好才前進（資料慢時等資料，不跳過、不閃載入中）
    let last = Date.now();
    this.timer = setInterval(() => {
      if (Date.now() - last < Timeline.STEP_MS || !this.ready()) return;
      last = Date.now();
      const cur = this.date();
      const sp = this.speed();
      const next = sp === 'day' ? addDays(cur, 1) : sp === 'week' ? addDays(cur, 7) : addMonths(cur, 1);
      if (next > this.range().end) {
        this.emit(this.range().end);
        this.stop();
        return;
      }
      this.emit(next);
    }, 100);
  }

  static readonly STEP_MS = 1000;

  private stop(): void {
    clearInterval(this.timer);
    this.timer = undefined;
    if (this.playing()) this.playingChange.emit(false);
    this.playing.set(false);
  }

  /**
   * 日期輸入框取得焦點：進入編輯並全選文字，手機點進去直接輸入就覆蓋舊值。
   * 精簡版 editing 變 true 後值會從 YYYY-MM 換成完整日期（重設 value 會清掉選取），所以先選一次、畫面更新後（afterNextRender）再選一次。
   */
  protected onInputFocus(e: Event): void {
    const el = e.target as HTMLInputElement;
    this.editing.set(true);
    el.select();
    afterNextRender({ read: () => el.ownerDocument.activeElement === el && el.select() }, { injector: this.injector });
  }

  protected commitInput(e: Event): void {
    const el = e.target as HTMLInputElement;
    const v = el.value.trim();
    if (v === this.date() || (this.compact() && v === this.date().slice(0, 7))) return;
    if (isIsoDate(v)) {
      // 陣營視角：輸入日期在這場戰爭的時間軸外 → 交給頁面（關閉陣營圖層並提示，不默默夾日期）
      const f = this.focus();
      if (f && (v < f.domain.start || v > f.domain.end)) {
        el.value = this.inputValue();
        this.focusExit.emit(v);
        return;
      }
      // 完整時間軸：夾到資料支援範圍（DATA_RANGE），有調整時通知頁面顯示提示
      const { date, adjusted } = clampToRange(v, f?.domain ?? DATA_RANGE);
      if (adjusted) {
        el.value = date;
        this.rangeAdjusted.emit({ requested: v, date });
      }
      this.dateChange.emit(date);
    } else {
      el.value = this.date();
      this.invalidInput.emit(v);
    }
  }
  protected cancelInput(e: Event): void {
    const el = e.target as HTMLInputElement;
    el.value = this.date();
    el.blur();
  }

  /** 把手的鍵盤操作和全域快捷鍵一致：←／→ 一週，Shift 一年；PageUp／PageDown 上一個／下一個快照；Home／End 頭尾。 */
  protected onKey(e: KeyboardEvent): void {
    const cur = this.date();
    let next: string | null = null;
    switch (e.key) {
      case ' ':
        e.preventDefault();
        this.togglePlay();
        return;
      case 'ArrowLeft':
        next = e.shiftKey ? addMonths(cur, -12) : addDays(cur, -7);
        break;
      case 'ArrowRight':
        next = e.shiftKey ? addMonths(cur, 12) : addDays(cur, 7);
        break;
      case 'PageUp':
        next = this.prevDate();
        break;
      case 'PageDown':
        next = this.nextDate();
        break;
      case 'Home':
        next = this.range().start;
        break;
      case 'End':
        next = this.range().end;
        break;
      default:
        return;
    }
    e.preventDefault();
    if (next) this.emit(next);
  }

  protected onPointerDown(e: PointerEvent): void {
    const el = this.bar().nativeElement;
    const at = (clientX: number) => {
      const rect = el.getBoundingClientRect();
      if (rect.width <= 0) return;
      this.emit(dateAt((clientX - rect.left) / rect.width, this.range()));
    };
    at(e.clientX);
    el.setPointerCapture?.(e.pointerId);
    this.dragging.set(true);
    const move = (ev: PointerEvent) => at(ev.clientX);
    const up = () => {
      this.dragging.set(false);
      el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up);
      el.removeEventListener('pointercancel', up);
    };
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
  }
}
