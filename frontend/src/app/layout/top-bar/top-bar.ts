import { afterRenderEffect, ChangeDetectionStrategy, Component, computed, DestroyRef, ElementRef, inject, input, output, signal, untracked, viewChild } from '@angular/core';
import { DOCUMENT, NgTemplateOutlet } from '@angular/common';
import { LucideBookOpen, LucideEllipsis } from '@lucide/angular';
import type { Breakpoint } from '../../core/viewport';
import { SkeletonDirective } from '../../components/ui/skeleton';
import type { TheaterStateDto } from '../../core/api/api-types';
import type { LoadStatus } from '../../core/atlas-data';
import type { Axis } from '../../core/atlas-state';
import { formatDisplayDate } from '../../core/dates';
import { MOTION_DURATION, MotionService } from '../../core/motion';
import { t, type I18nKey, type Lang } from '../../core/i18n';
import { InterpChip } from '../../shared/interp-chip/interp-chip';
import { ReleaseInfoService } from '../../core/release-info';

/**
 * 頂部列（PRD §8.1，`layout/top-bar`）。
 * 紀年：目前沒有紀年 API（`/eras` 未實作），依 §8.1 empty 規則只顯示西元，不顯示空白括號。
 * 檢視切換（實際控制／主權）：選取底塊經 MotionService（GSAP）用 translateX＋scaleX 滑動，不 tween width（§17.5；prefers-reduced-motion 時直接到位）。
 */
@Component({
  selector: 'wl-top-bar',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [LucideBookOpen, LucideEllipsis, NgTemplateOutlet, InterpChip, SkeletonDirective],
  host: { class: 'block' },
  template: `
    @if (compact()) {
      <!-- §12 手機（xs、sm）或高度 <500px：48px，只放 logo＋Sanring World Line、日期（H1）、⋯ 選單 -->
      <header data-testid="topbar" data-compact="true" class="flex h-[var(--wl-topbar-height)] items-center gap-2 border-b border-wl-outline-variant bg-wl-surface px-3">
        <span class="flex flex-none items-center gap-1.5 whitespace-nowrap">
          <img src="logo.svg" alt="" width="24" height="24" class="size-6 flex-none rounded-[5px]" aria-hidden="true" />
          <span data-testid="topbar-brand" class="hidden font-wl-serif text-[16px] font-semibold text-wl-on-surface min-[520px]:inline">Sanring World Line</span>
        </span>
        <button type="button" data-testid="topbar-date" class="mx-auto h-10 min-w-0 whitespace-nowrap px-1 font-mono text-[16px] font-bold tabular-nums text-wl-on-surface"
          [attr.datetime]="date()" [attr.aria-label]="(lang() === 'en' ? 'Date ' : '日期 ') + date()" (click)="datePick.emit()">{{ date() }}</button>
        <!-- 地圖｜陣營（Tai 2026-11-24：陣營視角是主角，手機也留在頂列，不收進選單） -->
        <ng-container [ngTemplateOutlet]="viewSeg" />
        <div class="relative flex-none" #menuWrap>
          <button type="button" data-testid="topbar-menu-button" class="wl-icon-btn size-10" aria-haspopup="menu" [attr.aria-expanded]="menuOpen()"
            [attr.aria-label]="lang() === 'en' ? 'Menu' : '選單'" (click)="menuOpen.set(!menuOpen())"><svg lucideEllipsis class="size-5"></svg></button>
          @if (menuOpen()) {
            <!-- 手機選單（Tai 2026-11-15 重新設計）：每一列「標籤＋控制項」，切換鈕縮成一般大小；版本號放最下面一小列 -->
            <div data-testid="topbar-menu" role="menu" class="wl-paper absolute right-0 top-full z-40 mt-1 flex w-[272px] flex-col py-1 wl-text2 shadow-[var(--wl-shadow-panel)]">
              <div class="flex min-h-14 items-center justify-between gap-3 px-3">
                <span class="flex-none text-wl-on-surface-variant">{{ lang() === 'en' ? 'View' : '檢視' }}</span>
                <span class="w-[168px] flex-none"><ng-container [ngTemplateOutlet]="axisSeg" /></span>
              </div>
              <div class="flex min-h-14 items-center justify-between gap-3 px-3">
                <span class="flex-none text-wl-on-surface-variant">{{ lang() === 'en' ? 'Language' : '語言' }}</span>
                <span class="w-[168px] flex-none"><ng-container [ngTemplateOutlet]="langSeg" /></span>
              </div>
              <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
              <button type="button" role="menuitem" data-testid="topbar-menu-legend" class="flex min-h-12 items-center justify-between gap-3 px-3 text-left hover:bg-wl-surface-container"
                (click)="menuOpen.set(false); legendToggle.emit()"><span>{{ tr('legend.title') }}</span><svg lucideBookOpen class="size-4 text-wl-on-surface-variant"></svg></button>
              <div class="my-1 h-px bg-wl-outline-variant" aria-hidden="true"></div>
              <a [attr.href]="versionHref()" role="menuitem" data-testid="topbar-menu-version" class="flex min-h-11 items-center justify-between gap-3 px-3 text-[12px] text-wl-on-surface-variant hover:bg-wl-surface-container"
                [attr.aria-label]="versionTitle()"><span>{{ lang() === 'en' ? 'Version' : '版本' }}</span><span class="font-mono">{{ versionText() }}</span></a>
              <div data-testid="topbar-menu-credit" class="px-3 pb-2 pt-1 text-[10px] leading-[16px] tracking-[0.04em] text-wl-on-surface-variant/75">{{ tr('app.copyright') }}<br />{{ tr('app.credit') }}</div>
            </div>
          }
        </div>
      </header>
    } @else {
    <!-- 平板（md，768–1023px）頂列放不下（768px 時右側群組超出約 14px）：間距縮小（gap-2、px-3、右側 gap-2）、
         品牌文字只留 logo（文字改 sr-only 給螢幕閱讀器）、紀錄 chip 可縮（min-w-0）；≥1024 與手機版不變 -->
    <header data-testid="topbar" class="flex h-[var(--wl-topbar-height)] min-w-0 items-center border-b border-wl-outline-variant bg-wl-surface"
      [class.gap-4]="bp() !== 'md'" [class.px-4]="bp() !== 'md'" [class.gap-2]="bp() === 'md'" [class.px-3]="bp() === 'md'">
      <span class="flex flex-none items-center gap-2">
        <img src="logo.svg" alt="" width="28" height="28" class="size-7 flex-none rounded-[6px]" aria-hidden="true" />
        <span data-testid="topbar-brand" class="whitespace-nowrap font-wl-serif text-[17px] font-semibold tracking-wide text-wl-on-surface" [class.sr-only]="bp() === 'md'">Sanring World Line</span>
        <!-- 版本號（Tai 2026-11-15：一眼看得出目前版本）：只寫版本號，與 logo 同高置中；點了到「版本資訊」頁。平板寬度（md，768–1023px）頂列放不下，不顯示 -->
        @if (bp() !== 'md') {
        <a [attr.href]="versionHref()" data-testid="topbar-version" class="inline-flex h-7 items-center whitespace-nowrap font-mono text-[11px] leading-none text-wl-on-surface-variant hover:text-wl-on-surface hover:underline"
          [attr.title]="versionTitle()" [attr.aria-label]="versionTitle()">{{ versionText() }}</a>
        }
      </span>
      <span class="h-6 w-px bg-wl-outline-variant" aria-hidden="true"></span>
      @if (loading()) {
        <div sanringSkeleton class="h-8 w-48"></div>
      } @else {
        <h1 data-testid="topbar-date" class="whitespace-nowrap tabular-nums" [class.wl-display]="bp() !== 'md'" [class.wl-title1]="bp() === 'md'" [attr.datetime]="date()">{{ display() }}</h1>
      }
      <!-- md：chip 顯示短文案（全文在 aria-label／title），真的放不下時裁切而不是壓到右側按鈕 -->
      <wl-interp-chip class="min-w-0 shrink" [class.overflow-hidden]="bp() === 'md'" [short]="bp() === 'md'" [status]="controlStatus()" [theaters]="theaters()" [featureCount]="featureCount()" [lang]="lang()" (jump)="jump.emit($event)" />
      <div data-testid="topbar-actions" class="ml-auto flex flex-none items-center" [class.gap-3]="bp() !== 'md'" [class.gap-1.5]="bp() === 'md'">
        <ng-container [ngTemplateOutlet]="axisSeg" />
        <ng-container [ngTemplateOutlet]="langSeg" />
        <!-- 地圖｜陣營（Tai 2026-11-24：陣營視角是主角）；體系與取景是第二層，放在地圖上的陣營面板 -->
        <ng-container [ngTemplateOutlet]="viewSeg" />
        <button type="button" data-testid="legend-toggle" class="wl-icon-btn wl-outlined size-8" [attr.aria-pressed]="legendOpen()"
          [attr.aria-label]="tr('legend.toggle')" [attr.title]="tr('legend.toggle')" (click)="legendToggle.emit()"><svg lucideBookOpen class="size-4"></svg></button>
      </div>
    </header>
    }
    <!-- 平板（md）：軸切換不再固定 120px（英文「Control｜Sovereignty」約 155px，舊版會溢出蓋住語言切換的「中」），
         改成依文字自然寬度（flex-none、w-auto），並把三組分段切換的按鈕左右內距從 10px 縮到 6px（px-1.5）、右側群組間距縮到 6px 補回空間。
         按鈕不用 flex-1：容器寬度自動時 flex-basis 0 會讓兩顆等寬（＝較長那顆的兩倍），反而更寬。≥1024 與手機不變。 -->
    <ng-template #axisSeg>
      <div class="wl-seg wl-seg-anim" role="group" data-testid="axis-toggle" [attr.data-axis]="axis()" [attr.aria-label]="lang() === 'en' ? 'View' : '檢視'"
        [class.flex-none]="bp() === 'md'" [class.w-full]="compact()">
        <span #thumb class="wl-seg-thumb" data-testid="axis-toggle-thumb" aria-hidden="true"></span>
        <button #btnControl type="button" class="whitespace-nowrap" data-testid="axis-toggle-control" [class.flex-1]="bp() !== 'md'" [class.flex-none]="bp() === 'md'" [class.px-1.5]="bp() === 'md'" [class.!h-11]="compact()" [attr.aria-pressed]="axis() === 'control'" (click)="pick('control')">{{ tr('axis.control') }}</button>
        <button #btnSov type="button" class="whitespace-nowrap" data-testid="axis-toggle-sovereignty" [class.flex-1]="bp() !== 'md'" [class.flex-none]="bp() === 'md'" [class.px-1.5]="bp() === 'md'" [class.!h-11]="compact()" [attr.aria-pressed]="axis() === 'sovereignty'" (click)="pick('sovereignty')">{{ tr('axis.sovereignty') }}</button>
      </div>
    </ng-template>
    <ng-template #viewSeg>
      <div class="wl-seg flex-none" role="group" data-testid="view-mode-toggle" [attr.data-mode]="showCamps() ? 'camps' : 'map'" [attr.aria-label]="tr('view.mode')">
        <!-- 手機：視覺高度不變，可點範圍用 ::before 擴到 44×44（.wl-hit44，§12／WCAG 2.5.8） -->
        <button type="button" class="whitespace-nowrap" data-testid="view-mode-map" [class.px-1.5]="bp() === 'md'" [class.relative]="compact()" [class.wl-hit44]="compact()" [attr.aria-pressed]="!showCamps()" (click)="setCamps(false)">{{ tr('view.map') }}</button>
        <button type="button" class="whitespace-nowrap" data-testid="camp-layer-toggle" [class.px-1.5]="bp() === 'md'" [class.relative]="compact()" [class.wl-hit44]="compact()" [attr.aria-pressed]="showCamps()" (click)="setCamps(true)"><span data-testid="view-mode-camps">{{ tr('view.camps') }}</span></button>
      </div>
    </ng-template>
    <ng-template #langSeg>
      <div class="wl-seg" role="group" aria-label="語言 Language" [class.w-[72px]]="bp() === 'md'" [class.flex-none]="bp() === 'md'" [class.w-full]="compact()">
        <button type="button" class="flex-1" data-testid="lang-toggle-zh" [class.px-1.5]="bp() === 'md'" [class.!h-11]="compact()" [attr.aria-pressed]="lang() === 'zh-Hant'" (click)="langChange.emit('zh-Hant')" lang="zh-Hant">中</button>
        <button type="button" class="flex-1" data-testid="lang-toggle-en" [class.px-1.5]="bp() === 'md'" [class.!h-11]="compact()" [attr.aria-pressed]="lang() === 'en'" (click)="langChange.emit('en')" lang="en">EN</button>
      </div>
    </ng-template>
  `,
})
export class TopBar {
  /** 頁首的版本字樣：只寫版本號（v0.0.1；Tai 2026-11-15：不需要提交編號）。版本以正式站的 /version.json 為準（部署腳本更新），抓不到時用建置時的 core/version.ts；提示列出資料庫／overlay 發佈時間與映像提交。 */
  private readonly release = inject(ReleaseInfoService);
  protected readonly versionText = computed(() => `v${this.release.version()}`);
  protected readonly versionTitle = this.release.title;
  readonly date = input.required<string>();
  readonly lang = input<Lang>('zh-Hant');
  /** 版本頁連結（PRD §8.14）：英文介面帶 ?lang=en，版本紀錄跟著顯示英文。 */
  protected readonly versionHref = computed(() => (this.lang() === 'en' ? 'version?lang=en' : 'version'));
  readonly loading = input(false);
  readonly legendOpen = input(true);
  readonly controlStatus = input<LoadStatus>('idle');
  readonly theaters = input<TheaterStateDto[] | null>(null);
  readonly featureCount = input(0);
  readonly axis = input<Axis>('control');
  readonly axisChange = output<Axis>();
  readonly langChange = output<Lang>();
  readonly legendToggle = output<void>();
  readonly jump = output<string>();
  /** §12：斷點與精簡版（手機或高度 <500px）。 */
  readonly bp = input<Breakpoint>('xl');
  readonly compact = input(false);
  readonly showCamps = input(false);
  readonly campsToggle = output<void>();
  /** 手機版點日期：開啟時間軸的日期輸入（同一個日期選擇器）。 */
  readonly datePick = output<void>();
  protected readonly menuOpen = signal(false);
  private readonly menuWrap = viewChild<ElementRef<HTMLElement>>('menuWrap');

  protected readonly display = computed(() => formatDisplayDate(this.date(), this.lang()));
  private readonly motion = inject(MotionService);
  private readonly thumb = viewChild<ElementRef<HTMLElement>>('thumb');
  private readonly btnControl = viewChild<ElementRef<HTMLElement>>('btnControl');
  private readonly btnSov = viewChild<ElementRef<HTMLElement>>('btnSov');
  private placed: { x: number; width: number } | null = null;

  constructor() {
    // ⋯ 選單：點外面或 Esc 收起
    const doc = inject(DOCUMENT);
    const onDown = (e: PointerEvent) => {
      if (this.menuOpen() && !this.menuWrap()?.nativeElement.contains(e.target as Node)) this.menuOpen.set(false);
    };
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && this.menuOpen()) this.menuOpen.set(false);
    };
    doc.addEventListener('pointerdown', onDown, true);
    doc.addEventListener('keydown', onKey);
    inject(DestroyRef).onDestroy(() => {
      doc.removeEventListener('pointerdown', onDown, true);
      doc.removeEventListener('keydown', onKey);
    });
    // 選取底塊：第一次直接到位；之後 width 立即設成終值，視覺上用 translateX＋scaleX 從舊位置／寬度補間（只動 transform）
    afterRenderEffect(() => {
      const axis = this.axis();
      this.lang();
      this.bp(); // 斷點切換時按鈕寬度會變（md 縮內距），底塊要跟著重算
      const thumb = this.thumb()?.nativeElement;
      const btn = (axis === 'control' ? this.btnControl() : this.btnSov())?.nativeElement;
      if (!thumb || !btn) return;
      untracked(() => {
        const to = { x: btn.offsetLeft, width: btn.offsetWidth };
        const from = this.placed;
        this.placed = to;
        const settle = () => {
          thumb.style.transform = `translateX(${to.x}px)`;
          thumb.style.width = `${to.width}px`;
        };
        if (!from || this.motion.reduced()) return settle();
        thumb.style.width = `${to.width}px`;
        void this.motion
          .animate(thumb, { x: [from.x, to.x], scaleX: [to.width ? from.width / to.width : 1, 1] }, { duration: MOTION_DURATION.fast, ease: 'power2.out', transformOrigin: '0% 50%' })
          .then(settle);
      });
    });
  }

  /** 地圖｜陣營：點已選的那一段不動作，點另一段才切換。 */
  protected setCamps(on: boolean): void {
    if (on !== this.showCamps()) this.campsToggle.emit();
  }
  protected pick(axis: Axis): void {
    if (axis !== this.axis()) this.axisChange.emit(axis);
  }
  protected tr(key: I18nKey): string {
    return t(key, this.lang());
  }
}
