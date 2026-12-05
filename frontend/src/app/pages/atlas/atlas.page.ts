import { NgTemplateOutlet } from '@angular/common';
import { ChangeDetectionStrategy, Component, DestroyRef, ElementRef, Injector, afterNextRender, computed, effect, inject, linkedSignal, signal, untracked, viewChild, isDevMode } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { ActivatedRoute, Router } from '@angular/router';
import type { FeatureCollection, Geometry } from 'geojson';
import { LucideCircleAlert, LucideCloudOff, LucideRotateCw } from '@lucide/angular';
import { SkeletonDirective } from '../../components/ui/skeleton';
import { SpinnerComponent } from '../../components/ui/spinner';
import { ToastService } from '../../components/ui/toast';
import type { ConflictFeatureProperties, SovereigntyFeatureProperties } from '../../core/api/api-types';
import { WorldLineApi, type LeaderRecord } from '../../core/api/world-line-api';
import { AtlasData } from '../../core/atlas-data';
import { AtlasState, parseAtlasQuery } from '../../core/atlas-state';
import { CampaignReturn, RETURN_STATE_KEY, type ReturnSnapshot } from '../../core/campaign-return';
import { t, type I18nKey, type Lang } from '../../core/i18n';
import { regimeSelfName } from '../../core/regime-names';
import { TopBar } from '../../layout/top-bar/top-bar';
import { GapCard } from '../../shared/gap-card/gap-card';
import { Legend, type LegendRegime } from '../../shared/legend/legend';
import { ViewportService } from '../../core/viewport';
import { MotionService } from '../../core/motion';
import { placeCard, type CardPlacement } from '../../shared/map/card-placement';
import { conflictArc } from '../../shared/map/conflict-arc';
import { AtlasMap, type MapConflictEvent, type MapConflictIcon, type MapFeatureEvent, type MapGapEvent, type MapSovereigntyEvent } from '../../shared/map/atlas-map';
import { ConflictCard } from '../../shared/conflict-card/conflict-card';
import { decorateSovereignty, occupationTint, regimeColor, sovereigntyLabels } from '../../shared/map/sovereignty-style';
import { DelayedFlag } from '../../core/delayed-flag';
import { SovereigntyCard, type ControlZoneSection, type SovereigntyTab } from '../../shared/sovereignty-card/sovereignty-card';
import { RegimeSheet } from '../../shared/regime-sheet/regime-sheet';
import { PersonDialog, type PersonDialogState } from '../../shared/person-dialog/person-dialog';
import { OverlayHistory } from '../../core/overlay-history';
import { geometryBounds, nearestSnap, sheetLayout, type FocusInset, type LngLatBounds, type SheetSnap } from '../../shared/map/focus';
import { CAMP_SYSTEMS, campDomain, campEntry, campLandingDay, campPeriods, defaultCampSystem, factionCards, factionFills, factionLegend, factionMembers, factionSupplementLabel, factionSupplementPatterns, factionSupplements, type CampSystem, type CampView, type FactionMember, type FactionSupplement } from '../../shared/map/faction-view';
import { CAMP_FILL, campOf, campTonesFrom, controlLabels, darken, decorateFeatures, gapFeatures } from '../../shared/map/map-style';
import { Timeline, type TimelineFocus } from '../../shared/timeline/timeline';
import { WlSelect } from '../../shared/select/select';
import { COMPLETE_FROM, nearestDate } from '../../shared/timeline/timeline-scale';
import { ScanRevealComponent, type ScanPhase, type ScanSnapshot } from '../../shared/map/scan-reveal';
import { DATE_NOTICE_CLASS, campRangeNotice, clampToRange, outOfRangeNotice } from '../../core/date-range';
import { isMapEmpty } from './atlas-empty';
import { syncDocumentLang } from '../../core/doc-lang';

interface SheetInfo {
  kind: 'sov' | 'conflict' | 'control';
  title: string;
  description: string;
  descriptionLang: string;
  sov: { props: SovereigntyFeatureProperties; name: string; original: string; originalLang: string; occupierName: string } | null;
  conflict: { props: ConflictFeatureProperties; nameA: string; nameB: string } | null;
  control: ControlZoneSection | null;
}

/**
 * 主地圖頁（`/`，PRD §8.0）。版面：頂部列 56px＋全幅地圖＋左下圖例 280px＋底部時間軸 112px。
 * 地圖只顯示後端 API 的資料；每個控制區都帶 API 回傳的引用（I6），點區塊 → 卡片 → 「來源」popover。
 */
import { CampaignCard } from '../../shared/campaign-card/campaign-card';
import { CampaignService, campaignsForConflict, campaignsForRegime, type CampaignIndexEntry, splitCampaignName } from '../../core/campaign';
/**
 * 新版戰役頁（/battle/）的戰役：主線戰役代號 → 戰役編號。
 * 正式入口（NEW_BATTLE_PAGE）只放通過憲法 Decision 5「戰役頁的最低上線標準」與設計規則 R1–R7 的戰役；目前沒有。
 * 還在補資料的放 PREVIEW_BATTLE_PAGE：開發環境的入口預設開新版；正式環境要網址加 ?battlePage=new（這個分頁之後都算）才會。
 */
const NEW_BATTLE_PAGE: Record<string, string> = {};
const PREVIEW_BATTLE_PAGE: Record<string, string> = { dunkirk_1940: 'dunkirk-1940' };

/** 網址帶 ?battlePage=classic｜new 時（這個分頁之後都算）：classic＝一律開原本的 /campaign/:slug；new＝還在補資料的戰役也開新版。 */
function battlePageMode(): string | null {
  try {
    const q = new URLSearchParams(location.search).get('battlePage');
    if (q) sessionStorage.setItem('wl.battlePage', q);
    // 開發環境預設開新版（還在補資料，方便邊做邊看）；正式環境沒有指定時走原本的戰役頁
    return sessionStorage.getItem('wl.battlePage') ?? (isDevMode() ? 'new' : null);
  } catch { return null; }
}
battlePageMode(); // 開頁當下就記住（之後網址會被改寫）

@Component({
  selector: 'wl-atlas-page',
  changeDetection: ChangeDetectionStrategy.OnPush,
  imports: [NgTemplateOutlet, TopBar, AtlasMap, ScanRevealComponent, Legend, Timeline, GapCard, SovereigntyCard, ConflictCard, RegimeSheet, PersonDialog, CampaignCard, WlSelect, SkeletonDirective, SpinnerComponent, LucideCircleAlert, LucideRotateCw, LucideCloudOff],
  host: { class: 'block h-full' },
  template: `
    <main data-testid="atlas-page" class="relative h-full" [attr.lang]="lang()" aria-label="主地圖">
      @switch (data.health()) {
        @case ('checking') {
          <!-- Stitch W7-1：頂部列骨架＋紙色地圖區＋時間軸框架骨架（不畫任何資料） -->
          <div data-testid="app-skeleton" class="flex h-full flex-col" aria-busy="true">
            <div class="flex h-[var(--wl-topbar-height)] items-center gap-4 border-b border-wl-outline-variant bg-wl-surface px-4">
              <div sanringSkeleton class="h-4 w-24"></div><span class="h-6 w-px bg-wl-outline-variant" aria-hidden="true"></span>
              <div sanringSkeleton class="h-6 w-48"></div><div sanringSkeleton class="h-4 w-14"></div>
              <div class="ml-auto flex items-center gap-3"><div sanringSkeleton class="h-7 w-36"></div><div sanringSkeleton class="h-7 w-16"></div><div sanringSkeleton class="size-7"></div></div>
            </div>
            <div class="flex-1 bg-[#ece4d2]"></div>
            <div class="flex h-[var(--wl-timeline-height)] items-center gap-2 border-t border-wl-outline-variant bg-wl-surface px-3">
              <div sanringSkeleton class="size-7"></div><div sanringSkeleton class="h-7 w-28"></div>
              <div sanringSkeleton class="mx-2 h-[4px] flex-1"></div><div sanringSkeleton class="size-7"></div>
            </div>
            <div class="h-[var(--wl-footer-height)] flex-none border-t border-wl-outline-variant bg-wl-surface" aria-hidden="true"></div>
          </div>
        }
        @case ('down') {
          <div data-testid="app-offline" class="flex h-full items-center justify-center bg-wl-background">
            <div class="wl-paper flex w-[420px] flex-col items-center gap-2 px-8 py-10 text-center" role="alert">
              <svg lucideCloudOff class="size-6 text-wl-error" aria-hidden="true"></svg>
              <h1 class="mt-2 wl-title1">{{ tr('offline.title') }}</h1>
              <p data-testid="app-offline-status" class="wl-text2 text-wl-on-surface-variant">{{ tr('offline.health', { status: data.healthStatus() ?? tr('offline.noResponse') }) }}</p>
              <button type="button" data-testid="app-retry" class="wl-btn-primary mt-4 inline-flex h-9 min-w-[132px] items-center justify-center gap-2 px-6 wl-text1 font-semibold" (click)="boot()">
                <svg lucideRotateCw class="size-4"></svg>{{ tr('map.retry') }}</button>
            </div>
          </div>
        }
        @default {
          <div class="flex h-full flex-col">
            @if (!campaignFull()) {
            <wl-top-bar [date]="state.date()" [lang]="lang()" [legendOpen]="state.legendOpen()" [controlStatus]="data.controlStatus()"
              [theaters]="data.control()?.theaters ?? null" [featureCount]="featureCount()" [axis]="state.axis()" (axisChange)="setAxis($event)"
              (langChange)="state.lang.set($event)" (legendToggle)="toggleLegend()" (jump)="setDate($event)"
              [bp]="vp.bp()" [compact]="vp.compact()" [showCamps]="showCamps()" (campsToggle)="toggleCamps()" (datePick)="openDatePicker()" />
            }
            <div #mapArea data-testid="map-area" [attr.data-ready-for]="mapReady() ? state.date() : null" class="relative flex-1 overflow-hidden bg-[#cfdbe0]">
              <wl-atlas-map [collection]="collection()" [labels]="allLabels()" [gaps]="gaps()" [disputeZones]="disputeZonesFc()" [selectedVersionId]="selected()?.versionId ?? null" [engineErrorCopy]="engineErrorCopy()"
 [axis]="state.axis()" [reducedMotion]="motion.reduced()"
                [fadeArmed]="fadeArmed()" (fadeConsumed)="fadeArmed.set(false)" (renderBusy)="mapRenderBusy.set($event)" (userMove)="onMapUserMove()"
                [conflicts]="conflictIcons()" [popupEl]="mobile() ? null : conflictPopEl()?.nativeElement ?? null" [popupLngLat]="conflictLngLat()" (conflictClick)="onConflictClick($event)"
                [capitals]="capitalsGeoJson()"
                [sovereignty]="sovereigntyFc()" [boundarySource]="data.boundarySource" [date]="state.date()" [changePoints]="data.changePoints()" [regimeColors]="tileRegimeColors()" [tileSovPaint]="tileSovPaint()" [regimeNames]="tileRegimeNames()" (tileRegimeIds)="data.loadRegimes($event)" [showCamps]="showCamps()" [factionView]="showCamps() && !campaignMode()" [factionCards]="factionCardList()" [factionFills]="factionFillMap()" [factionSupplements]="factionSuppPatterns()" [factionPreset]="campView()" (factionCardClick)="onFactionCardClick($event)" [selectedRecordId]="campaignMode() ? null : focusRecord()"
                [focusRecordId]="campaignMode() ? null : focusRecord()" [focusInset]="focusInset()" [uiPadding]="uiPadding()" [scalePos]="scalePos()" [campaign]="campaigns.campaign()" [campaignPhase]="campaigns.phase()" [campaignInset]="campaignInset()" [focusFitBounds]="focusFitBounds()"
                (featureClick)="onFeatureClick($event)" (gapClick)="onGapClick($event)" (sovereigntyClick)="onSovereigntyClick($event)"
                (emptyClick)="clearSelection(); state.legendOpen.set(false)" (featureHover)="onFeatureHover($event)" />


              @if (firstLoad()) {
                <div data-testid="map-loading" class="pointer-events-none absolute inset-0 flex items-center justify-center">
                  <span class="wl-paper flex items-center gap-2 px-4 py-2 wl-text1"><sanring-spinner size="sm" ariaLabel="loading" />{{ tr('map.loading', { date: state.date() }) }}</span>
                </div>
              }

              <!-- 掃描揭露覆蓋層（plan B，Tai 2026-11-03）：跳年立即拍快照，亮線從左往右掃出新圖 -->
              @if (scanPhase() !== 'idle') {
                <wl-scan-reveal
                  [snapshot]="scanSnapshot()"
                  [phase]="scanPhase()"
                  [busyText]="tr('map.busy')"
                  (done)="onScanDone()" />
              }

              @if (data.controlStatus() === 'error') {
                <div data-testid="map-error" class="absolute left-1/2 top-4 -translate-x-1/2">
                  <div class="wl-alert-error shadow-[var(--wl-shadow-panel)]" role="alert">
                    <svg lucideCircleAlert class="size-4 flex-none"></svg>
                    <span class="font-semibold">{{ tr('map.error') }}</span>
                    @if (data.controlDate(); as shown) { <span data-testid="map-error-showing" class="wl-text2 text-wl-on-surface-variant">{{ tr('map.errorShowing', { date: shown }) }}</span> }
                    <button type="button" data-testid="map-retry" class="wl-btn-secondary ml-4 h-7 px-3 wl-text2 text-wl-error" (click)="reloadControl()">{{ tr('map.retry') }}</button>
                  </div>
                </div>
              }

              <!-- 陣營面板（Tai 2026-11-24）：陣營視角的第二層控制——體系下拉、取景預設（歐洲｜太平洋｜全球）、無資料提示。
                   桌機在地圖左上；手機是頂列下方一條精簡列。 -->
              @if (showCamps() && !campaignMode()) {
                <section data-testid="camp-panel" class="wl-paper absolute z-30 flex wl-text2" [attr.aria-label]="tr('camp.panel')"
                  [class]="mobile() ? 'inset-x-2 top-2 flex-wrap items-center gap-x-2 gap-y-1 px-2 py-1.5' : 'left-4 top-4 w-[248px] flex-col gap-2 px-3 py-2.5'">
                  @if (!mobile()) { <h2 class="wl-label">{{ tr('camp.panel') }}</h2> }
                  <wl-select [class.flex-1]="mobile()" testId="camp-system-select" optionPrefix="camp-system-" [ariaLabel]="tr('camp.system')"
                    [options]="campSystemOptions()" [value]="campSystem()" (valueChange)="setCampSystem($event)" />
                  <div class="wl-seg flex-none" role="group" data-testid="camp-view-toggle" [attr.data-view]="campView()" [attr.aria-label]="tr('camp.view')">
                    @for (v of campViews; track v) {
                      <button type="button" class="whitespace-nowrap" [class.flex-1]="!mobile()" [attr.data-testid]="'camp-view-' + v" [attr.aria-pressed]="campView() === v" (click)="campView.set(v)">{{ tr(campViewKey(v)) }}</button>
                    }
                  </div>
                  <!-- 當日該體系沒有陣營切片（一戰資料尚未建置）時的小提示 -->
                  @if (factionEmptyNote(); as note) {
                    <p data-testid="faction-empty" class="w-full text-wl-on-surface-variant">{{ note }}</p>
                  }
                </section>
              }

              @if (isEmpty()) {
                <div data-testid="map-empty" class="absolute inset-0 flex items-center justify-center">
                  <div class="wl-paper flex max-w-[calc(100%-24px)] flex-col items-center gap-3 p-6 text-center">
                    <p class="wl-title2">{{ tr('map.empty') }}</p>
                    @if (nearest(); as n) {
                      <button type="button" data-testid="map-empty-jump" class="wl-btn-primary h-9 px-4" (click)="setDate(n)">{{ tr('map.emptyJump') }}（{{ n }}）</button>
                    }
                    <!-- 實際控制軸在早期日期沒有資料：提示可改看主權軸（日期不動） -->
                    @if (state.axis() === 'control') {
                      <p data-testid="map-empty-sovereignty-hint" class="wl-text2 text-wl-on-surface-variant">{{ tr('map.emptySovereigntyHint') }}</p>
                      <button type="button" data-testid="map-empty-sovereignty" class="wl-btn-secondary h-9 px-4" (click)="setAxis('sovereignty')">{{ tr('map.emptySovereignty') }}</button>
                    }
                  </div>
                </div>
              }

              <!-- 「本時段資料不保證完整」改為時間軸日期旁的 ⓘ＋首次造訪一次 toast（M3-a 方案 A） -->

              @if (hoverInfo(); as h) {
                <div data-testid="map-tooltip" role="tooltip" class="wl-paper pointer-events-none absolute z-10 px-3 py-2 wl-text2"
                  [style.left.px]="h.x + 12" [style.top.px]="h.y + 12">
                  <div class="wl-sub-title">{{ h.name }}・{{ h.type }}</div>
                  <div [class.text-wl-tertiary]="h.attested" [class.text-wl-on-surface-variant]="!h.attested">{{ h.evidence }}</div>
                </div>
              }

              <!-- 政權／衝突／控制區資訊：側邊滑出面板（桌面右側、窄螢幕底部；參考 sanring Sheet），衝突卡也在同一個面板內 -->
              <wl-regime-sheet [open]="sheetOpen() && !campaignMode()" [suspended]="!!personId()" [side]="layout().side" [size]="layout().size" [lang]="lang()"
                [snap]="sheetSnap()" [snapFor]="snapFor" (snapChange)="sheetSnap.set($event)"
                [title]="sheetTitle()" [subtitle]="sheetCapital()" [description]="sheet()?.description ?? ''" [descriptionLang]="sheet()?.descriptionLang ?? ''"
                [titleTestId]="sheet()?.kind === 'conflict' ? 'conflict-card-title' : sheet()?.kind === 'control' ? 'feature-card-title' : 'sovereignty-card-title'"
                [closeTestId]="sheet()?.kind === 'conflict' ? 'conflict-card-close' : sheet()?.kind === 'control' ? 'feature-card-close' : 'sovereignty-card-close'"
                (closed)="onSheetClosed()" (hidden)="onSheetHidden()">
                @if (sheet(); as sh) {
                  @if (sh.sov; as s) {
                    @for (cp of regimeCampaigns(); track cp.key) {
                      <!-- 戰役簡報入口：列點顯示戰役名稱／行動代號（有才列）／時間（Tai 2026-11-14） -->
                      @if (mobile()) {
                      <!-- 手機：縮成一行（戰役名稱＋時間），行動代號進戰役簡報頁再看 -->
                      <button type="button" data-testid="campaign-entry" class="mb-2 flex min-h-11 flex-none items-center gap-2 self-stretch rounded border border-wl-outline-variant px-3 text-left wl-text2 hover:bg-wl-surface-container" (click)="openCampaign(cp.key)">
                        <span class="flex-none font-semibold">⚔</span>
                        <span data-testid="campaign-entry-name" class="min-w-0 flex-1 truncate font-semibold">{{ campaignName(cp.name_zh).name }}</span>
                        <span data-testid="campaign-entry-dates" class="flex-none text-[12px] tabular-nums text-wl-on-surface-variant">{{ cp.start }} – {{ cp.end.slice(5) }}</span>
                        <span class="flex-none text-wl-on-surface-variant" aria-hidden="true">›</span>
                      </button>
                      } @else {
                      <button type="button" data-testid="campaign-entry" class="mb-2 flex flex-none flex-col items-start gap-0.5 self-stretch rounded border border-wl-outline-variant px-3 py-2 text-left wl-text2 hover:bg-wl-surface-container" (click)="openCampaign(cp.key)">
                        <span class="font-semibold">⚔ {{ lang() === 'en' ? 'Battle briefing' : '戰役簡報' }}</span>
                        <ul class="list-disc pl-5">
                          <li data-testid="campaign-entry-name"><span class="text-wl-on-surface-variant">{{ lang() === 'en' ? 'Battle' : '戰役名稱' }}：</span>{{ campaignName(cp.name_zh).name }}</li>
                          @if (campaignName(cp.name_zh).codename; as code) {
                            <li data-testid="campaign-entry-codename"><span class="text-wl-on-surface-variant">{{ lang() === 'en' ? 'Codename' : '行動代號' }}：</span>{{ code }}</li>
                          }
                          <li data-testid="campaign-entry-dates"><span class="text-wl-on-surface-variant">{{ lang() === 'en' ? 'Dates' : '時間' }}：</span><span class="tabular-nums">{{ cp.start }} – {{ cp.end }}</span></li>
                        </ul>
                      </button>
                      }
                    }
                    <!-- 主權卡（含控制區卡在概要頂部，若 sh.control 有值） -->
                    <wl-sovereignty-card [embedded]="true" class="flex min-h-0 flex-1 flex-col" [props]="s.props" [claimantNames]="regimeDisplayNames()" [regimeName]="s.name" [originalName]="s.original" [originalLang]="s.originalLang" [occupierName]="s.occupierName" [lang]="lang()"
                      [conflicts]="sovConflicts()" [regimeEvents]="data.regimeEvents()[s.props.regimeId] ?? null" [eventsStatus]="data.regimeEventsStatus()[s.props.regimeId] ?? 'loading'"
                      [currentDate]="state.date()" [capital]="selectedCapital()" [leaders]="selectedLeaders()" [inheritedLeaders]="inheritedLeaders().leaders" [inheritedFrom]="inheritedLeaders().from" (personOpen)="openPerson($event)" [tab]="sovTab()" (tabChange)="sovTab.set($event)" (conflictSelect)="selectConflict($event)" (eventJump)="jumpToEvent($event)" [highlightEvent]="conflictHighlight()"
                      [controlZone]="sh.control" [factionSupplement]="selectedFactionSupp()" />
                  } @else if (sh.conflict; as c) {
                    @if (returnSov(); as back) {
                      <button type="button" data-testid="regime-sheet-back" class="mb-2 flex flex-none items-center gap-1 self-start wl-text2 text-wl-on-surface-variant hover:text-wl-on-surface" (click)="backToRegime()">
                        ← {{ lang() === 'en' ? 'Back to' : '返回' }} {{ back.name }}</button>
                    }
                    <wl-conflict-card [embedded]="true" class="flex min-h-0 flex-1 flex-col" [props]="c.props" [nameA]="c.nameA" [nameB]="c.nameB" [lang]="lang()" />
                  } @else if (sh.control) {
                    <!-- 找不到政權主權紀錄：只顯示控制區資訊（無主權相關欄位） -->
                    <p class="mt-3 wl-text2 text-wl-on-surface-variant">{{ lang() === 'en' ? 'No border record for this regime on this date.' : '此政權當日無主權國界紀錄。' }}</p>
                  }
                }
              </wl-regime-sheet>

              @if (selectedGapInfo(); as g) {
                <div data-testid="gap-card-anchor" class="absolute z-20 overflow-y-auto" [style.left.px]="g.pos.left" [style.top.px]="g.pos.top" [style.bottom.px]="g.pos.bottom" [style.max-height.px]="g.pos.maxHeight">
                  <wl-gap-card [note]="g.note" [lang]="lang()" (closed)="selectedGap.set(null)" />
                </div>
              }

              <!-- §13 K1：衝突小卡（桌面：MapLibre Popup 錨定在圖示上；手機：衝突用底部面板 peek 140px／half） -->
              <div class="hidden"><div #conflictPop class="flex max-h-[min(55vh,480px)] flex-col">
                @if (!mobile() && !campaignMode()) { @if (selectedConflictInfo(); as c) { <ng-container [ngTemplateOutlet]="conflictTpl" [ngTemplateOutletContext]="{ $implicit: c }" /> } }
              </div></div>
              @if (mobile() && !campaignMode()) {
                @if (selectedConflictInfo(); as c) {
                  <div data-testid="conflict-sheet" class="absolute inset-x-0 bottom-0 z-[45] flex flex-col overflow-hidden rounded-t-xl bg-wl-surface shadow-[var(--wl-shadow-panel)]"
                    [style.height]="conflictHalf() ? '50%' : '140px'" [attr.data-snap]="conflictHalf() ? 'half' : 'peek'">
                    <button type="button" data-testid="conflict-sheet-handle" class="flex h-5 flex-none items-center justify-center" [attr.aria-label]="conflictHalf() ? '收合' : '展開'" (click)="conflictHalf.set(!conflictHalf())">
                      <span class="h-1 w-10 rounded-full bg-wl-outline-variant"></span></button>
                    <div class="min-h-0 flex-1 overflow-y-auto px-1"><ng-container [ngTemplateOutlet]="conflictTpl" [ngTemplateOutletContext]="{ $implicit: c }" /></div>
                  </div>
                }
              }
              <ng-template #conflictTpl let-c>
                <wl-conflict-card class="flex min-h-0 max-h-[inherit] flex-col" [props]="c.props" [nameA]="c.nameA" [nameB]="c.nameB" [lang]="lang()" [peek]="mobile() && !conflictHalf()" [inSheet]="mobile()"
                  [colorA]="tileRegimeColors()[c.props.regimeAId] ?? slugColor(c.props.regimeASlug)" [colorB]="tileRegimeColors()[c.props.regimeBId] ?? slugColor(c.props.regimeBSlug)"
                  [campaigns]="conflictCampaigns()" (closed)="closeConflict()" (regimeSelect)="openConflictRegime($event)"
                  (timelineShow)="showConflictInTimeline()" (campaignOpen)="closeConflict(); openCampaign($event)" />
              </ng-template>
              @if (campaignMode()) {
                <div data-testid="campaign-anchor" class="absolute z-40 flex"
                  [class]="campaignFull() ? 'inset-x-0 bottom-0 h-[40vh]' : 'left-4 top-4 bottom-3 w-[360px]'">
                  <wl-campaign-card class="min-h-0 flex-1" [campaign]="campaigns.campaign()" [status]="campaigns.status()" [phase]="campaigns.phase()"
                    (closed)="closeCampaign()" (play)="campaigns.play()" (prev)="campaigns.prev()" (next)="campaigns.next()" (go)="campaigns.go($event)" />
                </div>
              }
              <!-- 圖例（§10-3）：時間軸上方 12px、距左邊 12px；§12 L1 手機：從頂列 ⋯ 選單打開的獨立 bottom sheet（ⓘ 不顯示） -->
              <div data-testid="legend-anchor" class="absolute z-30" [class.bottom-3]="!mobile()" [class.left-3]="!mobile()" [class.inset-x-0]="mobile()" [class.bottom-0]="mobile()">
                <wl-legend [mode]="mobile() ? 'sheet' : 'floating'" [open]="state.legendOpen()" [lang]="lang()" [regimes]="legendRegimes()" [regimesStatus]="data.regimesStatus()"
                  [axis]="state.axis()" [faction]="factionLegendRows()"
                  (toggle)="toggleLegend()" />
              </div>
            </div>
            <div class="h-[var(--wl-timeline-height)] flex-none" [class.hidden]="campaignFull()" [class.pointer-events-none]="campaignMode()" [class.opacity-60]="campaignMode()" [attr.aria-disabled]="campaignMode() || null" data-testid="timeline-wrap">
              <wl-timeline [compact]="vp.compact()" [focus]="timelineFocus()" [date]="state.date()" [snapshots]="data.snapshots()" [earliestData]="data.earliestEvent()" [snapshotsStatus]="data.snapshotsStatus()" [lang]="lang()"
                [ready]="mapReady()" (playingChange)="playing.set($event)"
                (dateChange)="setDate($event)" (retry)="data.loadSnapshots()" (invalidInput)="onInvalidInput()"
                (rangeAdjusted)="notifyDate(outOfRange($event.requested, $event.date))" (focusExit)="onCampFocusExit($event)" />
            </div>
            <!-- 署名列（Tai 2026-11-05）：時間軸正下方獨立一列，矮、低調；不疊在地圖、圖例、出處或面板上 -->
            <footer data-testid="app-footer" class="flex h-[var(--wl-footer-height)] flex-none items-start justify-center gap-2 border-t border-wl-outline-variant/70 bg-wl-surface px-3 pb-[var(--wl-safe-bottom)] text-[10px] leading-[17px] tracking-[0.04em] whitespace-nowrap text-wl-on-surface-variant/75 select-none md:justify-between md:px-4 md:text-[10.5px] md:leading-[19px] md:tracking-[0.06em]" [class.hidden]="campaignFull()" [class.border-t-0]="vp.compact()">
              <!-- 手機（精簡版）：這一列只剩底部安全區，署名在 ⋯ 選單底部 -->
              @if (!vp.compact()) {
              <span data-testid="app-footer-copyright">{{ tr('app.copyright') }}</span>
              <span class="text-wl-outline-variant md:hidden" aria-hidden="true">·</span>
              <span data-testid="app-footer-credit">{{ tr('app.credit') }}</span>
              }
            </footer>
          </div>
          <!-- 全畫面載入蒙版（Tai 2026-11-02）：蓋住整個視窗（含時間軸與側欄），擋住操作；資料就緒後淡出 -->
          <!-- 全畫面遮罩：僅限 firstLoad（第一次載入阻擋操作）或 reducedMotion（維持既有行為）時顯示 -->
          @if ((busyVisible() || busyFading()) && (firstLoad() || motion.reduced())) {
            <div data-testid="map-busy-scrim" [class.wl-scrim-hiding]="!busyVisible() && busyFading()"
              class="wl-map-scrim absolute inset-0 z-50 flex items-center justify-center">
              <div data-testid="map-busy" role="status" aria-live="polite"
                class="wl-paper pointer-events-none flex items-center gap-2 px-4 py-2 wl-text1 shadow-[var(--wl-shadow-panel)]">
                <sanring-spinner size="sm" speed="normal" [ariaLabel]="tr('map.busy')" />
                <span>{{ tr('map.busy') }}</span>
              </div>
            </div>
          }
        }
      }
      <!-- 人物閱讀對話框（設計 §3.1-2）：?person=<leader_bios.id>；開關不動底下面板的選取、分頁、捲動，也不動地圖日期與鏡頭 -->
      <!-- §17 P1：關閉時先播退場（open=false），播完 hidden 才卸載；換另一人則以 track 立即換掉舊實例 -->
      @for (pid of personMounted(); track pid) {
        <wl-person-dialog [open]="personId() === pid" [state]="personState()" [lang]="lang()" (closed)="closePerson()" (hidden)="onPersonHidden(pid)" />
      }
    </main>
  `,
})
export class AtlasPage {
  protected readonly state = inject(AtlasState);
  protected readonly data = inject(AtlasData);
  private readonly api = inject(WorldLineApi);
  private readonly overlay = inject(OverlayHistory);
  private readonly personInjector = inject(Injector);
  /** 人物對話框：由 URL `person` 參數決定（上一頁／下一頁會開關對話框）。 */
  protected readonly personId = signal<string | null>(null);
  protected readonly personState = signal<PersonDialogState>({ status: 'loading' });
  /** 目前掛載的對話框（0 或 1 個）：personId 變 null 時保留到退場動畫結束（onPersonHidden）。 */
  protected readonly personMounted = linkedSignal<string | null, string[]>({
    source: this.personId,
    computation: (id, prev) => (id ? [id] : (prev?.value ?? [])),
  });
  /** 開對話框前記下：觸發元素（關閉後還原焦點）、面板捲動位置。 */
  private personReturn: { trigger: HTMLElement | null; personId: string; scroll: number | null } | null = null;
  private readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);
  private readonly toast = inject(ToastService, { optional: true });

  protected readonly completeFrom = COMPLETE_FROM;
  protected readonly lang = this.state.lang;
  protected readonly selected = signal<MapFeatureEvent | null>(null);
  protected readonly hover = signal<MapFeatureEvent | null>(null);
  protected readonly selectedGap = signal<MapGapEvent | null>(null);
  protected readonly selectedSov = signal<MapSovereigntyEvent | null>(null);
  /**
   * 衝突圖示的焦點政權（Tai 2026-10-31）：平時不顯示衝突圖示；點選某個政權（開出資訊卡）後，
   * 只顯示與該政權相關的衝突；關掉資訊卡（或點空白處、換日期）就清掉焦點、圖示隱藏。
   */
  protected readonly focusRegimeId = signal<string | null>(null);
  protected readonly selectedConflict = signal<MapConflictEvent | null>(null);
  /** 地圖區（時間軸上方）大小：資訊卡依此避開時間軸與視窗邊緣。 */
  private readonly mapArea = viewChild<ElementRef<HTMLElement>>('mapArea');
  private readonly atlasMapComponent = viewChild(AtlasMap);
  private readonly areaSize = signal({ w: 0, h: 0 });
  private place(x: number, y: number, cardW = 340): CardPlacement {
    const { w, h } = this.areaSize();
    return placeCard(x, y, w || window.innerWidth, h || window.innerHeight, cardW);
  }
  /** 陣營視角開關（頂列「地圖｜陣營」）。 */
  protected readonly showCamps = signal(false);
  /** 陣營視角的體系（陣營面板下拉）：進入陣營視角時依日期預設，之後可自己切換。 */
  protected readonly campSystem = signal<CampSystem>('ww2');
  protected readonly campSystemOptions = computed(() => CAMP_SYSTEMS.map((s) => ({ id: s.id, label: this.lang() === 'en' ? s.en : s.zh })));
  /** 陣營視角的取景預設（陣營面板「歐洲｜太平洋｜全球」）：進入陣營視角時一律從歐洲開始。 */
  protected readonly campView = signal<CampView>('europe');
  protected readonly campViews: readonly CampView[] = ['europe', 'pacific', 'global'];
  protected campViewKey(v: CampView): I18nKey {
    return `camp.view.${v}` as I18nKey;
  }
  /** 陣營體系的戰爭期間（GET /alignments/systems，開頁就預先取一次）。 */
  private readonly campPeriodList = computed(() => campPeriods(this.data.campSystems()));
  private readonly campPeriod = computed(() => this.campPeriodList().find((p) => p.system === this.campSystem()) ?? null);
  /** 陣營視角時時間軸縮到那場戰爭（Tai 2026-11-25 規則 3）；離開陣營視角回完整時間軸、日期不動。 */
  protected readonly timelineFocus = computed<TimelineFocus | null>(() => {
    const p = this.showCamps() && !this.campaignMode() ? this.campPeriod() : null;
    return p ? { domain: campDomain(p), war: { start: p.start, end: p.end }, shadeFrom: campLandingDay(p) } : null;
  });
  /** 規則 2：用下拉切換體系 → 日期跳到該體系的落地日（兩方陣營都正式存在的起日；沒有就用開戰日）。 */
  protected setCampSystem(id: string): void {
    const sys = CAMP_SYSTEMS.find((x) => x.id === id);
    if (!sys || sys.id === this.campSystem()) return;
    this.campSystem.set(sys.id);
    const p = this.campPeriod();
    if (p && this.state.date() !== campLandingDay(p)) this.setDate(campLandingDay(p));
  }
  /**
   * 規則 1：進入陣營視角時依日期選體系——在某場戰爭期間內就選它、日期不動；都不在就選最近的戰爭、日期跳到它的落地日。
   * 體系起訖還沒取到時先等它（已預先載入，通常立即可用）；取不到則退回 defaultCampSystem、不跳日期。
   */
  protected async toggleCamps(): Promise<void> {
    if (this.showCamps()) {
      this.showCamps.set(false);
      return;
    }
    const list = campPeriods(await this.data.loadCampSystems());
    if (this.showCamps()) return; // 等待期間已被別的操作打開
    const entry = campEntry(this.state.date(), list);
    this.campSystem.set(entry?.system ?? defaultCampSystem(this.state.date()));
    this.campView.set('europe');
    if (entry && entry.date !== this.state.date()) this.setDate(entry.date);
    this.showCamps.set(true);
  }
  protected readonly vp = inject(ViewportService);
  /** §12 L1：手機開頁時圖例 sheet 一律關著（桌機記住的開關狀態不套用）。 */
  private readonly phoneLegendReset = this.vp.phone() ? this.state.legendOpen.set(false) : undefined;
  /** 手機頂列點日期：聚焦時間軸的日期輸入（同一個日期選擇器）。 */
  protected openDatePicker(): void {
    const el = document.querySelector<HTMLInputElement>('[data-testid="timeline-date-input"]');
    el?.focus();
    el?.select();
  }
  protected readonly motion = inject(MotionService);
  /** 主權圖層（國界）：填色依政權；陣營只作補充。 */
  protected readonly sovereigntyFc = computed(() => decorateSovereignty(this.data.sovereignty()));
  /** 已載入政權的顯示名稱（regimeId → 自稱，依語系）；爭議各方的名稱用。沒載入的政權卡片上顯示代號。 */
  protected readonly regimeDisplayNames = computed(() => {
    const out: Record<string, string> = {};
    for (const [id, r] of Object.entries(this.data.regimes())) {
      const n = regimeSelfName(r, this.lang())?.display;
      if (n) out[id] = n;
    }
    return out;
  });
  /** 主權爭議範圍（憲法 R6、I3）：API 給什麼畫什麼，前端不推導。 */
  protected readonly disputeZonesFc = computed(() => (this.data.disputeZones()?.featureCollection ?? null) as unknown as FeatureCollection<Geometry> | null);
  /** tiles 模式（§9 步驟 4）：已載入政權的填色（依 slug 用與 geojson 模式相同的 regimeColor）。 */
  protected readonly tileRegimeColors = computed(() => {
    if (this.data.boundarySource !== 'tiles') return {};
    const out: Record<string, string> = {};
    for (const [id, r] of Object.entries(this.data.regimes())) out[id] = regimeColor(r.slug);
    return out;
  });
  /**
   * tiles 模式主權圖層的日期相關樣式（§9 步驟 5，與 decorateSovereignty 同一套算法）：
   * 佔領區斜線底色＝佔領國色依控制程度淡化、斜線＝佔領國色加深；陣營外框色＝陣營色。依 regime_id 對應。
   */
  protected readonly tileSovPaint = computed(() => {
    const base: Record<string, string> = {};
    const hatch: Record<string, string> = {};
    const camp: Record<string, string> = {};
    for (const r of this.data.tileSovStyle() ?? []) {
      if (r.occupation) {
        base[r.regimeId] = occupationTint(r.occupation.occupierSlug, r.occupation.controlKind);
        hatch[r.regimeId] = darken(regimeColor(r.occupation.occupierSlug), 0.3);
      }
      const c = campOf((r.camp ? { camp: r.camp } : null) as never);
      if (c) camp[r.regimeId] = CAMP_FILL[c];
    }
    return { base, hatch, camp };
  });
  /** tiles 模式的國名：與 geojson 模式 sovereigntyLabels 相同（API 政權自稱，依語系）。 */
  protected readonly tileRegimeNames = computed(() => {
    if (this.data.boundarySource !== 'tiles') return {};
    const lang = this.lang();
    const out: Record<string, string> = {};
    for (const [id, r] of Object.entries(this.data.regimes())) {
      const t = regimeSelfName(r, lang)?.display;
      if (t) out[id] = t;
    }
    return out;
  });
  /** 首都 GeoJSON：依目前語系選好 label，直接傳給地圖圖層。 */
  protected readonly capitalsGeoJson = computed<FeatureCollection>(() => {
    const dto = this.data.capitals();
    const lang = this.lang();
    if (!dto) return { type: 'FeatureCollection', features: [] };
    return {
      type: 'FeatureCollection',
      features: dto.features.map((f) => ({
        type: 'Feature',
        geometry: f.location,
        properties: {
          recordId: f.recordId,
          regimeId: f.regimeId,
          label: f.cityName[lang] ?? f.cityName.en ?? f.cityName['zh-Hant'] ?? f.regimeSlug,
        },
      })),
    };
  });
  protected readonly sovereigntyCount = computed(() => this.data.sovereignty()?.featureCollection.features.length ?? 0);
  protected readonly selectedSovInfo = computed(() => {
    const e = this.selectedSov();
    const f = e && this.data.sovereignty()?.featureCollection.features.find((x) => x.properties.recordId === e.recordId);
    if (!e || !f) return null;
    const reg = this.data.regimes()[f.properties.regimeId];
    const name = regimeSelfName(reg, this.lang());
    return {
      props: f.properties,
      name: name?.display ?? f.properties.regimeSlug,
      original: name?.original ?? '',
      originalLang: reg?.names.find((n) => n.nameKind === 'self')?.originalLang ?? '',
      occupierName: f.properties.occupation ? this.regimeName(f.properties.occupation.occupierRegimeId, f.properties.occupation.occupierSlug) : '',
    };
  });
  private regimeName(id: string, slug: string): string {
    return regimeSelfName(this.data.regimes()[id], this.lang())?.display ?? slug;
  }
  /** 點控制區時：依 controllerRegimeId 找出該政權的主權紀錄（供面板顯示）。 */
  protected readonly selectedControlSovInfo = computed(() => {
    const sel = this.selected();
    if (!sel) return null;
    const d = this.describe(sel.versionId);
    if (!d) return null;
    const regimeId = d.p.controllerRegimeId;
    const f = this.data.sovereignty()?.featureCollection.features.find(
      (x) => x.properties.regimeId === regimeId,
    );
    if (!f) return null;
    const reg = this.data.regimes()[f.properties.regimeId];
    const name = regimeSelfName(reg, this.lang());
    return {
      props: f.properties,
      name: name?.display ?? f.properties.regimeSlug,
      original: name?.original ?? '',
      originalLang: reg?.names.find((n) => n.nameKind === 'self')?.originalLang ?? '',
      occupierName: f.properties.occupation ? this.regimeName(f.properties.occupation.occupierRegimeId, f.properties.occupation.occupierSlug) : '',
    };
  });
  /** 目前選中政權的首都（直接從已載入的 capitals 圖層資料取出，不額外請求）。 */
  protected readonly selectedCapital = computed(() => {
    const s = this.selectedSovInfo() ?? this.selectedControlSovInfo();
    const caps = this.data.capitals();
    if (!s || !caps) return null;
    return caps.features.find((f) => f.regimeId === s.props.regimeId) ?? null;
  });
  /** 目前選中政權的領導人（直接從已載入的 leaders 資料過濾，不額外請求）。 */
  protected readonly selectedLeaders = computed(() => {
    const s = this.selectedSovInfo() ?? this.selectedControlSovInfo();
    const lea = this.data.leaders();
    if (!s || !lea) return [];
    return lea.features.filter((f) => f.regimeId === s.props.regimeId);
  });
  /**
   * 併入地沿用主要政權的人物（ARCHITECTURE §14.8）：依主權紀錄既有的 occupation 歸屬（occupation_attributions；
   * controlKind = 'annexed'、occupierRegimeId）判斷，不比對名稱。只在該地自己沒有領導人時沿用；佔領區（民政／軍事管理）不沿用。
   */
  protected readonly inheritedLeaders = computed((): { leaders: LeaderRecord[]; from: string } => {
    const none = { leaders: [], from: '' };
    const s = this.selectedSovInfo() ?? this.selectedControlSovInfo();
    const o = s?.props.occupation;
    const lea = this.data.leaders();
    if (!s || !o || o.controlKind !== 'annexed' || !lea || this.selectedLeaders().length > 0) return none;
    const leaders = lea.features.filter((f) => f.regimeId === o.occupierRegimeId);
    return leaders.length ? { leaders, from: this.regimeName(o.occupierRegimeId, o.occupierSlug) } : none;
  });
  protected readonly focusedConflicts = computed(() => {
    const focus = this.focusRegimeId();
    if (!focus) return [];
    return (this.data.conflicts()?.featureCollection.features ?? []).filter(
      (f) => f.properties.regimeAId === focus || f.properties.regimeBId === focus,
    );
  });
  protected readonly conflictIcons = computed<MapConflictIcon[]>(() =>
    this.focusedConflicts().map((f) => {
      const p = f.properties;
      const c = (f.geometry as { coordinates: number[] }).coordinates;
      const label = `${this.regimeName(p.regimeAId, p.regimeASlug)} — ${this.regimeName(p.regimeBId, p.regimeBSlug)}`;
      // 雙方當日不相鄰（API arc）：畫虛線弧，雙劍改放弧線中點
      const a = p.arc?.from?.length === 2 && p.arc.to?.length === 2 ? conflictArc([Number(p.arc.from[0]), Number(p.arc.from[1])], [Number(p.arc.to[0]), Number(p.arc.to[1])]) : null;
      if (a) return { recordId: p.recordId, lngLat: a.mid, arc: a.path, focusEnd: p.regimeAId === this.focusRegimeId() ? 0 : p.regimeBId === this.focusRegimeId() ? 1 : null, label };
      return { recordId: p.recordId, lngLat: [c[0], c[1]] as [number, number], label };
    }),
  );
  protected readonly selectedConflictInfo = computed(() => {
    const e = this.selectedConflict();
    const f = e && this.focusedConflicts().find((x) => x.properties.recordId === e.recordId);
    if (!e || !f) return null;
    const p = f.properties;
    return { props: p, nameA: this.regimeName(p.regimeAId, p.regimeASlug), nameB: this.regimeName(p.regimeBId, p.regimeBSlug) };
  });
  /** 從政權面板切到衝突詳情時記住原政權，可「返回」。 */
  protected readonly returnSov = signal<{ e: MapSovereigntyEvent; name: string } | null>(null);
  /** 點時間線事件跳日期後，要在新日期重新聚焦的政權。 */
  private readonly pendingRegime = signal<string | null>(null);
  protected readonly sovConflicts = computed(() =>
    this.focusedConflicts().map((f) => {
      const p = f.properties;
      return { recordId: p.recordId, title: `${this.regimeName(p.regimeAId, p.regimeASlug)} — ${this.regimeName(p.regimeBId, p.regimeBSlug)}`, since: p.startEvent.occurred.start ?? '' };
    }),
  );
  /** 聚焦的主權紀錄：點政權時設定；開衝突卡時保留（仍聚焦在該政權）；關閉、點空白、換日期時清掉。 */
  protected readonly focusRecord = signal<string | null>(null);
  /** 控制區點擊時的鏡頭 bounds override（點主權／清除時為 null）。 */
  protected readonly focusFitBounds = signal<LngLatBounds | null>(null);
  /** 底部 bottom sheet 段位（§10 v2 W1：右側面板寬度固定、不拖拉）。 */
  protected readonly sheetSnap = signal<SheetSnap>('half');
  /** §12：拖拉放開時吸附到最接近的一段。 */
  protected readonly snapFor = (px: number): SheetSnap =>
    nearestSnap(px, typeof window !== 'undefined' ? window.innerHeight : this.areaSize().h, this.areaSize().h || Infinity);
  protected readonly layout = computed(() =>
    sheetLayout(this.areaSize().w, typeof window !== 'undefined' ? window.innerHeight : this.areaSize().h, this.sheetSnap(), this.areaSize().h || Infinity));
  /**
   * 地圖 padding（§10-2、§10-3）：面板開啟時 right＝面板寬＋16（768–1023px 蓋在地圖上不推擠，不設），關閉歸零；
   * 標籤另由 UI 障礙符號避開面板。
   */
  protected readonly uiPadding = computed(
    () => {
      const l = this.layout();
      // §10-3：圖例開啟時 padding.left＝264（只有視窗寬 ≥1024px 才設）
      const left = this.state.legendOpen() && this.areaSize().w >= 1024 ? 264 : 0;
      // §12：手機底部面板開啟時 padding.bottom＝面板目前高度
      const so = this.sheetOpen() && !this.campaignMode();
      if (this.campaignMode()) return { left: 0, right: 0, bottom: 0 };
      return { left, right: so && l.side === 'right' && !l.overlay ? l.size + 16 : 0, bottom: this.sheetOpen() && l.side === 'bottom' ? l.size : 0 };
    },
    { equal: (a, b) => a.left === b.left && a.right === b.right && a.bottom === b.bottom },
  );
  protected readonly sheetNow = computed<SheetInfo | null>(() => {
    // 控制區優先（點控制區 → 開右側面板，比照主權卡流程）
    const sel = this.selected();
    if (sel) {
      const d = this.describe(sel.versionId);
      if (d) {
        const key = `control.${d.p.controlType}` as I18nKey;
        const type = this.tr(key);
        const name = d.name?.display ?? '—';
        const original = d.name?.original ?? '';
        const originalLang = this.data.regimes()[d.p.controllerRegimeId]?.names.find((n) => n.nameKind === 'self')?.originalLang ?? '';
        return {
          kind: 'control',
          title: `${name}・${type}`,
          description: original,
          descriptionLang: originalLang,
          sov: this.selectedControlSovInfo(),
          conflict: null,
          control: { props: d.p, evidence: d.evidence, theater: d.theater },
        };
      }
    }
    const s = this.selectedSovInfo();
    if (s) return { kind: 'sov', title: s.name, description: s.original, descriptionLang: s.originalLang, sov: s, conflict: null, control: null };
    // §13 K1：衝突改成地圖上的錨定小卡，不再取代政權面板
    return null;
  });
  /** 面板顯示的內容：關閉時保留最後一筆，讓滑出動畫期間內容不消失；面板移除後（hidden）才清掉。 */
  protected readonly sheet = signal<SheetInfo | null>(null);
  /** 政權面板目前分頁：面板開著時切換政權、跳日期、看完衝突返回都保留（方便連續比較事件）；面板完全關閉後回到「概要」。 */
  protected readonly sovTab = signal<SovereigntyTab>('overview');
  /** MapLibre 是否還在載入／切片（setData 後、平移到新區域時）。 */
  protected readonly mapRenderBusy = signal(false);
  /** 時間軸是否在播放：播放時等資料（mapReady）才前進，不顯示地圖載入指示。 */
  protected readonly playing = signal(false);
  /** 目前日期的地圖資料已到、地圖也畫完（含 120ms 去抖動期間：日期剛變但還沒開始載入也算未就緒）。 */
  private readonly loadsStartedFor = signal<string | null>(null);
  protected readonly mapReady = computed(
    () => this.loadsStartedFor() === this.state.date() && !this.data.mapDataLoading() && !this.mapRenderBusy(),
  );
  /** 全畫面載入蒙版：資料請求或地圖切片持續 300ms 以上才顯示（DelayedFlag），完成後淡出再移除。 */
  protected readonly busyVisible = signal(false);
  /** 淡出中（資料已到、正在播 wl-scrim-out 動畫，220ms 後從 DOM 移除）。 */
  protected readonly busyFading = signal(false);
  /** 載入指示出現過 → 下一次抵達的國界淡入；指示隱藏後短暫保留，讓同一輪的資料仍能淡入。 */
  protected readonly fadeArmed = signal(false);
  private fadeDisarm: ReturnType<typeof setTimeout> | undefined;
  private fadeOutTimer: ReturnType<typeof setTimeout> | undefined;
  /** 掃描揭露覆蓋層（plan B）：跳年時立即拍快照疊在新圖上，亮線掃出新圖。 */
  protected readonly scanPhase = signal<ScanPhase>('idle');
  protected readonly scanSnapshot = signal<ScanSnapshot | null>(null);
  private scanTargetDate = '';
  private scanRafHandle = 0;
  private readonly busyFlag = new DelayedFlag((v) => {
    clearTimeout(this.fadeDisarm);
    if (v) {
      clearTimeout(this.fadeOutTimer);
      this.busyFading.set(false);
      this.busyVisible.set(true);
      this.fadeArmed.set(true);
    } else {
      clearTimeout(this.fadeOutTimer);
      // 立刻停止遮擋（busyVisible→false 同時 busyFading→true）：
      // wl-scrim-hiding class 立即生效（pointer-events:none），CSS 淡出 220ms 後清除
      this.busyVisible.set(false);
      this.busyFading.set(true);
      this.fadeOutTimer = setTimeout(() => {
        this.busyFading.set(false);
      }, this.motion.reduced() ? 0 : 220);
      this.fadeDisarm = setTimeout(() => this.fadeArmed.set(false), 400);
    }
  }, 300);
  /** 小於 768px（§12 手機）：圖例是獨立 bottom sheet（L1）。 */
  protected readonly mobile = computed(() => this.areaSize().w > 0 && this.areaSize().w < 768);
  /** 戰役模式（§11.2）。 */
  protected readonly campaigns = inject(CampaignService);
  protected readonly campaignMode = computed(() => this.campaigns.status() !== 'idle');
  protected readonly campaignFull = computed(() => this.campaignMode() && this.mobile());
  protected readonly campaignInset = computed(() => this.mobile()
    ? { top: 16, right: 16, left: 16, bottom: Math.round((typeof window !== 'undefined' ? window.innerHeight : 800) * 0.4) + 16 }
    : { top: 24, right: 24, bottom: 24, left: 392 });
  /** 面板入口：交戰方的政權面板，且目前日期在戰役前後一年內。 */
  protected readonly regimeCampaigns = computed<CampaignIndexEntry[]>(() => {
    if (!this.campaigns.enabled) return []; // 戰役功能開關（production 關閉）
    const slug = this.sheet()?.sov?.props.regimeSlug;
    const y = Number(this.state.date().slice(0, 4));
    return campaignsForRegime(this.campaigns.index(), slug).filter((c) => Math.abs(Number(c.start.slice(0, 4)) - y) <= 1);
  });
  protected campaignName(name: string) { return splitCampaignName(name); }
  private campaignSaved: { date: string } | null = null;
  private readonly returns = inject(CampaignReturn);
  /** §19.2.5：從 URL（regime／tab）或返回快照還原時，等政權選上後再套分頁與面板捲動。 */
  private pendingTab: SovereigntyTab | null = null;
  private pendingScroll: number | null = null;
  /** C2：入口改連獨立頁 /campaign/:slug。離開前存 ReturnSnapshot（記憶體＋本頁 history.state），再 push 戰役頁。 */
  protected openCampaign(key: string): void {
    if (!this.campaigns.enabled) return;
    const snap: ReturnSnapshot = {
      route: 'atlas', date: this.state.date(), lang: this.state.lang(), axis: this.state.axis(),
      camera: this.atlasMapComponent()?.camera() ?? null,
      regimeId: this.sheetNow()?.sov?.props.regimeId ?? null,
      sheetTab: this.sheetNow()?.sov ? this.sovTab() : null,
      sheetScrollTop: this.sheetBody()?.scrollTop ?? null,
      personId: this.personId(),
    };
    this.returns.save(snap);
    if (typeof history !== 'undefined') history.replaceState({ ...(history.state ?? {}), [RETURN_STATE_KEY]: snap }, '');
    // 新版戰役頁（Tai 2026-11-15）：資料已全部改由主線匯入的戰役，改開 /battle/ 的動態地圖；其餘仍用原本的 /campaign/:slug
    const mode = battlePageMode();
    const battleId = mode === 'classic' ? undefined : NEW_BATTLE_PAGE[key] ?? (mode === 'new' ? PREVIEW_BATTLE_PAGE[key] : undefined);
    if (battleId && typeof location !== 'undefined') {
      const back = location.pathname + location.search;
      location.assign(new URL(`battle/index.html?battle=${battleId}&app=1&back=${encodeURIComponent(back)}`, document.baseURI).href);
      return;
    }
    void this.router.navigate(['/campaign', key], { state: { [RETURN_STATE_KEY]: snap } });
  }
  protected closeCampaign(): void {
    if (!this.campaignMode()) return;
    this.campaigns.close();
    const saved = this.campaignSaved;
    this.campaignSaved = null;
    if (saved && saved.date !== this.state.date()) this.state.setDate(saved.date);
  }
  /** §13 比例尺位置：圖例按鈕（12＋40）右邊 8px、底部對齊；戰役模式移到說明卡右邊；手機放在底部面板 peek 上方 8px，half 以上隱藏。 */
  protected readonly scalePos = computed(() => {
    if (this.campaignFull()) return { left: 12, bottom: Math.round((typeof window !== 'undefined' ? window.innerHeight : 800) * 0.4) + 8, hidden: false };
    if (this.campaignMode()) return { left: 16 + 360 + 12, bottom: 12, hidden: false };
    if (this.mobile()) {
      if (this.selectedConflictInfo()) return { left: 12, bottom: 140 + 8, hidden: this.conflictHalf() };
      if (this.sheetOpen()) return { left: 12, bottom: this.layout().size + 8, hidden: this.sheetSnap() !== 'peek' };
      return { left: 12, bottom: 12, hidden: false };
    }
    return { left: 60, bottom: 12, hidden: false };
  }, { equal: (a, b) => a.left === b.left && a.bottom === b.bottom && a.hidden === b.hidden });
  /** §13 衝突小卡。 */
  protected readonly conflictPopEl = viewChild<ElementRef<HTMLElement>>('conflictPop');
  protected readonly conflictHalf = signal(false);
  protected readonly conflictHighlight = signal<string | null>(null);
  protected readonly conflictLngLat = computed<[number, number] | null>(() => {
    const e = this.selectedConflict();
    if (!e || this.campaignMode() || this.mobile()) return null;
    return this.conflictIcons().find((i) => i.recordId === e.recordId)?.lngLat ?? null;
  });
  protected readonly conflictCampaigns = computed(() => {
    const c = this.selectedConflictInfo();
    if (!c || !this.campaigns.enabled) return [];
    const p = c.props;
    return campaignsForConflict(this.campaigns.index(), p.regimeASlug, p.regimeBSlug, p.startEvent.occurred.start ?? p.validPeriod.start ?? '', p.endEvent?.occurred?.start ?? p.validPeriod.end ?? null);
  });
  protected slugColor(slug: string): string { return regimeColor(slug); }
  protected closeConflict(): void {
    this.selectedConflict.set(null);
    this.conflictHalf.set(false);
  }
  /** 點交戰方名稱：切到該政權的面板（衝突小卡保留）。 */
  protected openConflictRegime(side: 'a' | 'b'): boolean {
    const c = this.selectedConflictInfo();
    if (!c) return false;
    const id = side === 'a' ? c.props.regimeAId : c.props.regimeBId;
    const rec = this.data.sovereignty()?.featureCollection.features.find((f) => f.properties.regimeId === id);
    if (this.selectedSovInfo()?.props.regimeId === id) return true;
    const keep = this.selectedConflict();
    this.onSovereigntyClick({ recordId: rec?.properties.recordId ?? '', regimeId: id } as MapSovereigntyEvent);
    this.selectedConflict.set(keep);
    return true;
  }
  /** 「在時間線上看」：在交戰方政權面板的事件分頁選取並捲到開戰事件；目前沒有選交戰方時先開 A 方。 */
  protected showConflictInTimeline(): void {
    const c = this.selectedConflictInfo();
    if (!c) return;
    const cur = this.selectedSovInfo()?.props.regimeId;
    if (cur !== c.props.regimeAId && cur !== c.props.regimeBId) this.openConflictRegime('a');
    this.sovTab.set('events');
    this.conflictHighlight.set(null);
    queueMicrotask(() => this.conflictHighlight.set(c.props.startEvent.id));
    if (this.mobile()) this.closeConflict();
  }
  protected readonly sheetOpen = computed(() => this.sheetNow() !== null);
  protected readonly sheetTitle = computed(() => this.sheet()?.title ?? '');
  /** §10：政權面板標頭顯示首都（只有主權政權、且當前日期有首都資料時）。 */
  protected readonly sheetCapital = computed(() => {
    if (this.sheet()?.kind !== 'sov') return '';
    const n = this.selectedCapital()?.cityName;
    if (!n) return '';
    const name = (this.lang() === 'en' ? n.en || n['zh-Hant'] : n['zh-Hant'] || n.en) ?? '';
    return name ? (this.lang() === 'en' ? `Capital: ${name}` : `首都・${name}`) : '';
  });
  protected toggleLegend(): void {
    this.state.legendOpen.set(!this.state.legendOpen());
  }
  protected onSheetClosed(): void {
    this.clearSelection();
  }
  protected readonly focusInset = computed<FocusInset>(
    () => {
      if (!this.sheetOpen()) return { right: 0, bottom: 0 };
      const l = this.layout();
      return l.side === 'right' ? { right: l.size, bottom: 0 } : { right: 0, bottom: l.size };
    },
    { equal: (a, b) => a.right === b.right && a.bottom === b.bottom },
  );
  private readonly everLoaded = signal(false);

  /** 載入失敗而顯示舊日期資料時，不沿用舊的史料判斷：一律以推估（不明）樣式呈現（PRD §8.5 error 保守原則）。 */
  /** 陣營色（憲法 §6「陣營」）：只依 API 回傳的 controllerAlignment；沒有就是「陣營未建置」色，不推定。 */
  private readonly campTones = computed(() => campTonesFrom(this.data.control()));
  /** 陣營視角的成員（Decision 6）：取自 GET /alignments?date=&system=（不取自控制區資料）；只用與目前日期、體系相符的那一份。 */
  private readonly factionMemberMap = computed<Map<string, FactionMember>>(() => {
    const a = this.data.alignments();
    if (!this.showCamps() || !a || a.date !== this.state.date() || a.system !== this.campSystem()) return new Map();
    return factionMembers(a.slices);
  });
  protected readonly factionFillMap = computed(() => factionFills(this.factionMemberMap()));
  /** 「2b」補充（已參戰、未簽宣言／未簽約）：與切片同一份回應（同日同體系）；不是成員，不出卡、不算成員數。 */
  private readonly factionSuppMap = computed<Map<string, FactionSupplement>>(() => {
    const a = this.data.alignments();
    if (!this.showCamps() || !a || a.date !== this.state.date() || a.system !== this.campSystem()) return new Map();
    return factionSupplements(a.supplements, this.factionMemberMap(), this.campSystem());
  });
  protected readonly factionSuppPatterns = computed(() => factionSupplementPatterns(this.factionSuppMap()));
  /** 陣營視角時圖例改列該體系的陣營（陣營視角色＋當日成員數）；不在陣營視角時為 null（顯示原本的圖例）。 */
  protected readonly factionLegendRows = computed(() =>
    this.showCamps() && !this.campaignMode() ? factionLegend(this.factionMemberMap(), this.campSystem(), this.lang(), this.factionSuppMap()) : null);
  /** 政權面板（陣營視角）：被選政權的「2b」補充——標示、交戰對象、依據事件（摘要、日期、引用）。 */
  protected readonly selectedFactionSupp = computed(() => {
    const id = this.selectedSovInfo()?.props.regimeId;
    const s = id && !this.campaignMode() ? this.factionSuppMap().get(id) : undefined;
    if (!id || !s) return null;
    const names = this.regimeDisplayNames();
    const against = [...new Set(s.events.flatMap((e) => e.participants.filter((p) => p.role === 'belligerent' && p.regimeId !== id).map((p) => p.regimeId)))];
    return {
      label: factionSupplementLabel(this.campSystem(), this.lang()),
      side: s.side,
      color: s.color,
      against: against.map((x) => names[x] ?? '').filter(Boolean),
      events: s.events,
    };
  });
  /** 當日該體系沒有任何陣營切片時的提示（一戰資料尚未建置）。 */
  protected readonly factionEmptyNote = computed(() => {
    const a = this.data.alignments();
    if (!this.showCamps() || this.campaignMode() || this.data.alignmentsStatus() !== 'ok' || !a) return null;
    if (a.date !== this.state.date() || a.system !== this.campSystem() || this.factionMemberMap().size > 0) return null;
    return this.tr(a.system === 'ww1' ? 'camp.ww1Empty' : 'camp.empty');
  });
  /** 陣營視角的首都人物卡（Decision 6）：陣營與加入日取自陣營切片，人物取自當日 leaders。 */
  protected readonly factionCardList = computed(() => {
    const members = this.factionMemberMap();
    if (members.size === 0) return [];
    return factionCards({
      members,
      capitals: this.data.capitals()?.features ?? [],
      leaders: this.data.leaders()?.features ?? [],
      regimeName: (id) => regimeSelfName(this.data.regimes()[id], this.lang())?.display ?? '',
      lang: this.lang(),
    });
  });
  protected readonly collection = computed(() => {
    const dto = this.data.control();
    const { toneFor } = this.campTones();
    if (dto && this.data.controlStatus() === 'error' && this.data.showingStale()) return decorateFeatures({ ...dto, theaters: [] }, toneFor);
    return decorateFeatures(dto, toneFor);
  });
  /** 控制資料缺（R9）：只畫 API 的涵蓋備註；顯示舊日期資料時不畫（避免把別天的缺口當成今天的）。 */
  protected readonly gaps = computed(() =>
    this.data.controlStatus() === 'error' && this.data.showingStale() ? gapFeatures(null) : gapFeatures(this.data.control()),
  );
  protected readonly selectedGapInfo = computed(() => {
    const g = this.selectedGap();
    const note = g && this.data.control()?.coverageNotes?.find((n) => n.id === g.gapId);
    return g && note ? { pos: this.place(g.x, g.y, 300), note } : null;
  });
  protected readonly featureCount = computed(() => this.data.control()?.featureCollection.features.length ?? 0);
  protected readonly firstLoad = computed(() => !this.everLoaded() && this.data.controlStatus() !== 'error');
  protected readonly isEmpty = computed(() =>
    isMapEmpty({
      controlStatus: this.data.controlStatus(),
      featureCount: this.featureCount(),
      showingStale: this.data.showingStale(),
      boundarySource: this.data.boundarySource,
      tilesCoverage: this.data.tilesCoverage(),
      date: this.state.date(),
      axis: this.state.axis(),
      sovereigntyLoading: this.data.sovereigntyStatus() === 'loading',
      sovereigntyCount: this.sovereigntyCount(),
    }),
  );
  /** WebGL 無法使用時地圖上的說明卡文字（中英雙語）。 */
  protected readonly engineErrorCopy = computed(() => ({
    title: this.tr('map.engineErrorTitle'),
    body: this.tr('map.engineErrorBody'),
    hints: [this.tr('map.engineErrorHintBrowser'), this.tr('map.engineErrorHintAccel')],
  }));
  protected readonly nearest = computed(() => nearestDate(this.data.snapshots().map((s) => s.asOf), this.state.date()));

  protected readonly legendRegimes = computed<LegendRegime[]>(() => {
    const feats = this.collection().features;
    const ids = [...new Set(feats.map((f) => f.properties.controllerRegimeId))];
    const regs = this.data.regimes();
    return ids
      .filter((id) => regs[id])
      .map((id) => {
        const mine = feats.filter((f) => f.properties.controllerRegimeId === id);
        return {
          id,
          name: regimeSelfName(regs[id], this.lang())?.display ?? id,
          tone: this.campTones().toneFor(id),
          camp: this.campTones().campFor(id),
          controlTypes: [...new Set(mine.map((f) => f.properties.controlType))],
          attested: mine.every((f) => f.properties.evidence === 'attested'),
        };
      });
  });

  /** 政權名稱標籤：只用 API 的政權自稱（PRD §8.2），查不到名稱的政權不標。 */
  protected readonly labels = computed(() => {
    const regs = this.data.regimes();
    const dto = this.data.control();
    if (!dto || (this.data.controlStatus() === 'error' && this.data.showingStale())) return [];
    return controlLabels(dto, (id) => regimeSelfName(regs[id], this.lang())?.display ?? null);
  });

  /** 國名標籤＋控制區政權標籤（控制區標籤在後，畫在國名上面）。 */
  protected readonly allLabels = computed(() => {
    // tiles 模式國名由 TILE_LABEL（圖磚 labels）畫；再餵 regime-label 會讓同一個政權（如維琪法國）顯示兩次。
    if (this.data.boundarySource === 'tiles') return [];
    const regs = this.data.regimes();
    const sov = sovereigntyLabels(this.data.sovereignty(), (id) => regimeSelfName(regs[id], this.lang())?.display ?? null);
    // 主權檢視只標國名；實際控制檢視國名在下、控制區政權標籤在上
    return this.state.axis() === 'sovereignty' ? sov : [...sov, ...this.labels()];
  });

  private findFeature(versionId: string) {
    return this.data.control()?.featureCollection.features.find((f) => f.properties.versionId === versionId) ?? null;
  }

  private describe(versionId: string) {
    const f = this.findFeature(versionId);
    if (!f) return null;
    const p = f.properties;
    const name = regimeSelfName(this.data.regimes()[p.controllerRegimeId], this.lang());
    const theater = this.data.control()?.theaters.find((x) => x.theaterCode === p.theaterCode) ?? null;
    const decorated = this.collection().features.find((x) => x.properties.versionId === versionId);
    return { p, name, theater, evidence: decorated?.properties.evidence ?? 'unknown' };
  }

  protected readonly hoverInfo = computed(() => {
    const h = this.hover();
    if (!h || (this.selected() && !this.vp.touch())) return null; // §12 觸控：點擊後的 tooltip 也顯示
    const d = this.describe(h.versionId);
    if (!d) return null;
    const key = `control.${d.p.controlType}` as I18nKey;
    const ev = d.evidence === 'attested'
      ? `${this.tr('evidence.attested')} ${d.theater?.attestingSnapshot?.asOf ?? ''}`
      : `${this.tr('evidence.interpolated')}，${this.lang() === 'en' ? 'not attested; nearest snapshot' : '非史料；最近史料'}：${d.theater?.prevSnapshot?.asOf ?? d.theater?.nextSnapshot?.asOf ?? '—'}`;
    return { x: h.x, y: h.y, name: d.name?.display ?? '—', type: this.tr(key), evidence: ev, attested: d.evidence === 'attested' };
  });

  // selectedInfo 已移除（浮動小卡已改為右側面板，selectedInfo 不再需要）

  private debounce: ReturnType<typeof setTimeout> | undefined;

  constructor() {
    // <html lang> 與分頁標題跟著介面語言（英文時 lang="en"、標題英文）
    syncDocumentLang(this.state.lang, { title: true });
    void this.campaigns.loadIndex();
    void this.data.loadCampSystems();
    // 規則 4：陣營視角中日期被其他途徑（網址、跳到事件…）改到這場戰爭的時間軸範圍外 → 夾回範圍內（不換體系）
    // 夾回時一定顯示提示，說明陣營圖層的範圍（不默默改日期）
    effect(() => {
      const f = this.timelineFocus();
      const d = this.state.date();
      if (!f || (d >= f.domain.start && d <= f.domain.end)) return;
      untracked(() => {
        const to = d < f.domain.start ? f.domain.start : f.domain.end;
        this.state.setDate(to);
        this.notifyDate(campRangeNotice({ system: this.campSystemName(), range: f.domain, date: to, closed: false }, this.lang()));
      });
    });
    // 「2b」補充的交戰對象名稱（可能不在畫面上，先載入政權名）
    effect(() => {
      const ids = [...new Set([...this.factionSuppMap().values()].flatMap((s) => s.events.flatMap((e) => e.participants.map((p) => p.regimeId))))];
      if (ids.length) untracked(() => void this.data.loadRegimes(ids));
    });
    // 陣營視角：開著時才取當日、該體系的陣營切片（依「體系:日期」快取）
    effect(() => {
      if (!this.showCamps() || this.campaignMode()) return;
      const date = this.state.date();
      const system = this.campSystem();
      untracked(() => void this.data.loadAlignments(date, system));
    });
    // 戰役階段變動 → 地圖日期跟到該階段起日（不清除選取，關閉時面板原樣恢復）
    effect(() => {
      const p = this.campaigns.current();
      if (p && this.state.date() !== p.start) untracked(() => this.state.setDate(p.start));
    });
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape') return;
      if (this.personId()) { e.stopPropagation(); e.preventDefault(); this.closePerson(); }
      else if (this.campaignMode()) { e.stopPropagation(); this.closeCampaign(); }
      else if (this.selectedConflict()) { e.stopPropagation(); this.closeConflict(); }
    };
    // §13：日期改到衝突期間外 → 小卡關閉（圖示消失時 selectedConflictInfo 也會變 null）
    effect(() => {
      const d = this.state.date();
      const c = untracked(() => this.selectedConflictInfo());
      if (!c) return;
      const end = c.props.validPeriod.end;
      if ((c.props.validPeriod.start && d < c.props.validPeriod.start) || (end && d >= end)) untracked(() => this.closeConflict());
    });
    // 選取的政權不是交戰方時清掉高亮
    effect(() => { if (!this.selectedConflict()) untracked(() => this.conflictHighlight.set(null)); });
    if (typeof window !== 'undefined') { window.addEventListener('keydown', onKey, true); inject(DestroyRef).onDestroy(() => window.removeEventListener('keydown', onKey, true)); }

    // 人物對話框跟著 URL `person` 參數開關（只處理 person；date 仍只在初始化讀一次，設計 §4.2）
    this.route.queryParamMap.pipe(takeUntilDestroyed()).subscribe((m) => {
      const id = m.get('person');
      const next = id && /^[0-9a-f-]{36}$/i.test(id) ? id : null;
      if (id && !next) { queueMicrotask(() => this.personNotFound()); return; }
      if (next === this.personId()) return;
      const wasOpen = !!this.personId();
      this.personId.set(next);
      if (next) void this.loadPerson(next);
      else if (wasOpen) this.restoreAfterPerson();
    });

    const q = parseAtlasQuery(this.route.snapshot.queryParams as Record<string, string | undefined>);
    this.state.date.set(q.date);
    this.state.lang.set(q.lang);
    this.state.axis.set(q.axis);
    // §19.2.5：從戰役頁返回（「返回」鈕或瀏覽器上一頁）→ 還原選取政權、分頁、面板捲動、鏡頭；日期等仍以 URL 為準
    const back = this.returns.takeRestore();
    const restore = back && back.date === q.date ? back : null;
    const regime = restore ? restore.regimeId : q.regime;
    if (regime) {
      this.pendingRegime.set(regime);
      this.pendingTab = (restore ? (restore.sheetTab as SovereigntyTab | null) : q.tab) ?? null;
      this.pendingScroll = restore?.sheetScrollTop ?? null;
      if (this.data.boundarySource === 'tiles') void this.data.loadRegimeSovereignty(regime, q.date);
    }
    if (restore?.camera) {
      // 地圖元件要等健康檢查通過才建立：出現後立刻釘住鏡頭（聚焦還原的政權時不再飛鏡頭）
      const cam = restore.camera;
      const pin = effect(() => {
        const m = this.atlasMapComponent();
        if (m) { untracked(() => m.pinCamera(cam)); pin.destroy(); }
      });
    }
    // Q4＝b：選取政權與分頁寫回 URL（replaceUrl；捲動位置不存）
    effect(() => {
      const sel = this.sheetNow()?.sov?.props.regimeId ?? null;
      const tab = this.sovTab();
      untracked(() => {
        const pend = sel ? null : this.pendingRegime();
        const regimeQ = sel ?? pend;
        const tabQ = sel ? (tab !== 'overview' ? tab : null) : pend ? this.pendingTab : null;
        void this.router.navigate([], { relativeTo: this.route, queryParams: { regime: regimeQ, tab: tabQ }, queryParamsHandling: 'merge', replaceUrl: true });
      });
    });
    if (q.invalidDate) queueMicrotask(() => this.toast?.info(t('toast.invalidDate', q.lang)));
    // 網址日期超出資料範圍（1908-01-01～1945-09-30）：已夾到範圍內，提示說明
    if (q.adjustedFrom) {
      const from = q.adjustedFrom;
      queueMicrotask(() => this.notifyDate(outOfRangeNotice(from, q.date, q.lang)));
    }

    effect(() => {
      if (this.data.controlStatus() === 'ok') untracked(() => this.everLoaded.set(true));
    });
    // 資料不完整提示（M3-a 方案 A）：第一次進到 1937-07 以前的日期時顯示一次 toast，之後只留時間軸日期旁的 ⓘ
    effect(() => {
      // 陣營視角不提示（一戰時段整段都早於 1937-07；Tai 2026-11-25）；離開陣營視角後若仍在這段期間才提示
      if (!this.everLoaded() || this.state.date() >= COMPLETE_FROM || (this.showCamps() && !this.campaignMode())) return;
      untracked(() => {
        if (incompleteToastSeen()) return;
        markIncompleteToastSeen();
        this.toast?.info(t('timeline.incomplete.toast', this.lang()));
      });
    });
    effect(() => {
      const dto = this.data.sovereignty();
      const want = this.pendingRegime();
      if (!want || !dto || this.data.sovereigntyShownFor() !== this.state.date()) return;
      untracked(() => {
        this.pendingRegime.set(null);
        const f = dto.featureCollection.features.find((x) => x.properties.regimeId === want);
        if (f) this.onSovereigntyClick({ recordId: f.properties.recordId, x: 0, y: 0 });
        const tab = this.pendingTab;
        this.pendingTab = null;
        if (f && tab) this.sovTab.set(tab);
        const scroll = this.pendingScroll;
        this.pendingScroll = null;
        if (f && scroll) this.restoreSheetScroll(scroll);
      });
    });
    effect(() => {
      const busy = !this.playing() && (this.data.mapDataLoading() || this.mapRenderBusy());
      untracked(() => this.busyFlag.set(busy));
    });
    // tiles 模式蒙版（§9 步驟 5-3）：放大到更細的容差桶時重取被選政權幾何，蒙版邊緣跟圖磚一致
    effect(() => {
      const zoom = this.state.mapZoom();
      untracked(() => this.data.refineRegimeSovereignty(zoom));
    });
    // 掃描揭露：waiting 且 mapReady 且是目標日期 → 下一幀 sweeping
    effect(() => {
      const phase = this.scanPhase();
      const ready = this.mapReady();
      const date = this.state.date();
      if (phase !== 'waiting' || !ready) return;
      untracked(() => {
        if (date !== this.scanTargetDate) return;
        cancelAnimationFrame(this.scanRafHandle);
        this.scanRafHandle = requestAnimationFrame(() => {
          if (this.scanPhase() === 'waiting' && this.state.date() === this.scanTargetDate) {
            this.scanPhase.set('sweeping');
          }
        });
      });
    });
    inject(DestroyRef).onDestroy(() => {
      this.busyFlag.dispose();
      clearTimeout(this.fadeDisarm);
      clearTimeout(this.fadeOutTimer);
      cancelAnimationFrame(this.scanRafHandle);
    });
    effect(() => {
      const s = this.sheetNow();
      if (s) untracked(() => this.sheet.set(s));
    });

    // 日期改變 → 載入控制區（拖動時去抖動 120ms）＋寫回 URL
    effect(() => {
      const date = this.state.date();
      const lang = this.state.lang();
      const axis = untracked(() => this.state.axis());
      untracked(() => {
        if (this.data.health() === 'up') {
          performance.mark('wl:sov:date-change');
          clearTimeout(this.debounce);
          this.debounce = setTimeout(() => {
            this.loadDate(date);
          }, this.everLoaded() ? (this.playing() ? 0 : 120) : 0);
        }
        void this.router.navigate([], {
          relativeTo: this.route,
          queryParams: { date, lang: lang === 'en' ? 'en' : null, axis: axis === 'sovereignty' ? 'sovereignty' : null },
          queryParamsHandling: 'merge',
          replaceUrl: true,
        });
      });
    });

    // 檢視軸改變 → 只寫回 URL（不重新載入資料）
    effect(() => {
      const axis = this.state.axis();
      untracked(() =>
        void this.router.navigate([], {
          relativeTo: this.route,
          queryParams: { axis: axis === 'sovereignty' ? 'sovereignty' : null },
          queryParamsHandling: 'merge',
          replaceUrl: true,
        }),
      );
    });

    // 地圖區大小（視窗縮放、時間軸高度變動）→ 資訊卡重新定位
    let ro: ResizeObserver | undefined;
    effect(() => {
      const el = this.mapArea()?.nativeElement;
      ro?.disconnect();
      ro = undefined;
      if (!el) return;
      const update = () => this.areaSize.set({ w: el.clientWidth, h: el.clientHeight });
      update();
      if (typeof ResizeObserver !== 'undefined') {
        ro = new ResizeObserver(update);
        ro.observe(el);
      }
    });
    inject(DestroyRef).onDestroy(() => {
      clearTimeout(this.debounce);
      ro?.disconnect();
    });
    void this.boot();
  }

  protected async boot(): Promise<void> {
    if (!(await this.data.checkHealth())) return;
    void this.data.loadSnapshots();
    void this.data.loadExtent();
    // 變動點很小（數百個日期）：先拿到，主權／衝突就能依區間快取
    await this.data.loadChangePoints();
    this.loadDate(this.state.date());
  }

  /** 載入某日的控制區／主權／衝突；主權與衝突都到了之後，預先載入相鄰格（播放往前 4；手動跳前後各一步）。 */
  private loadDate(date: string): void {
    this.loadsStartedFor.set(date);
    void this.data.loadControl(date);
    void this.data.loadCapitals(date);
    void this.data.loadLeaders(date);
    void this.data.loadDisputeZones(date);
    const playing = this.playing();
    void Promise.all([this.data.loadSovereignty(date), this.data.loadConflicts(date)]).then(() => {
      if (this.state.date() === date) void this.data.prefetch(date, 4, !playing);
    });
  }

  protected reloadControl(): void {
    void this.data.loadControl(this.state.date());
  }

  protected setDate(d: string): void {
    this.clearSelection();
    this.pendingRegime.set(null);
    if (this.everLoaded() && !this.motion.reduced() && !this.playing()) {
      void this.startScan(d);
    }
    this.state.setDate(d);
  }

  /** §12 觸控：沒有 hover，地圖 tooltip 改成點擊後出現、3 秒後消失。 */
  private tapTipTimer: ReturnType<typeof setTimeout> | undefined;
  protected onFeatureHover(e: MapFeatureEvent | null): void {
    if (!this.vp.touch()) this.hover.set(e);
  }
  private showTapTip(e: MapFeatureEvent): void {
    if (!this.vp.touch()) return;
    clearTimeout(this.tapTipTimer);
    this.hover.set(e);
    this.tapTipTimer = setTimeout(() => this.hover.set(null), 3000);
  }
  protected onFeatureClick(e: MapFeatureEvent): void {
    this.showTapTip(e);
    if (this.mobile()) this.state.legendOpen.set(false); // §12 L1：點地圖關閉圖例 sheet
    if (this.mobile() && this.sheetNow() === null) this.sheetSnap.set('peek'); // §12：點國家開到 peek
    this.hover.set(null);
    this.selectedSov.set(null);
    this.selectedGap.set(null);
    this.selectedConflict.set(null);
    this.returnSov.set(null);
    this.selected.set(e);
    const f = this.findFeature(e.versionId);
    const regimeId = f?.properties.controllerRegimeId ?? null;
    this.focusRegimeId.set(regimeId);
    // 載入政權事件（與主權點擊一致，供面板事件分頁使用）
    if (regimeId) void this.data.loadRegimeEvents(regimeId);
    // 聚焦到該政權的主權紀錄（如有），讓地圖飛至政權領土
    const sovRecord = regimeId
      ? this.data.sovereignty()?.featureCollection.features.find((x) => x.properties.regimeId === regimeId)
      : null;
    this.focusRecord.set(sovRecord?.properties.recordId ?? null);
    // tiles 模式：控制國的主權幾何不在前端，點選時才取，取到後再聚焦（仍是同一個控制區選取才套用）
    if (!sovRecord && regimeId && this.data.boundarySource === 'tiles') {
      void this.data.loadRegimeSovereignty(regimeId, this.state.date()).then((dto) => {
        if (this.selected() !== e) return;
        const rec = dto?.featureCollection.features.find((x) => x.properties.regimeId === regimeId);
        if (rec) this.focusRecord.set(rec.properties.recordId);
      });
    }
    // 鏡頭對準「被點的控制區 feature 自己的幾何」，而非控制國整體
    // tiles 模式（overlay）：feature 只帶最大多邊形，外框用 overlay 記的全幾何 bbox，與 geojson 模式一樣
    const bb = (f as { bbox?: number[] } | null)?.bbox;
    this.focusFitBounds.set(f ? (bb?.length === 4 ? [[bb[0], bb[1]], [bb[2], bb[3]]] : geometryBounds(f.geometry as unknown as Geometry)) : null);
  }

  protected setAxis(axis: 'control' | 'sovereignty'): void {
    this.state.axis.set(axis);
    if (axis === 'sovereignty') {
      // 控制區卡片關掉時，連帶清掉它帶出的衝突圖示焦點（政權卡／衝突卡仍開著就保留）
      if (this.selected() && !this.selectedConflict()) this.focusRegimeId.set(null);
      this.selected.set(null);
      this.selectedGap.set(null);
      this.focusFitBounds.set(null);
    }
  }

  /** 陣營視角的首都人物卡：等同點該政權的主權範圍（打開政權面板，人物在面板內）。 */
  protected onFactionCardClick(regimeId: string): void {
    const f = this.data.sovereignty()?.featureCollection.features.find((x) => x.properties.regimeId === regimeId);
    this.onSovereigntyClick({ recordId: f?.properties.recordId ?? '', regimeId, x: 0, y: 0 });
  }
  protected onSovereigntyClick(e: MapSovereigntyEvent): void {
    if (this.mobile()) this.state.legendOpen.set(false); // §12 L1：點地圖關閉圖例 sheet
    if (this.mobile() && this.sheetNow() === null) this.sheetSnap.set('peek'); // §12：點國家開到 peek
    this.hover.set(null);
    this.selected.set(null);
    this.selectedGap.set(null);
    this.selectedConflict.set(null);
    this.selectedSov.set(e);
    this.focusRecord.set(e.recordId);
    this.focusFitBounds.set(null);
    this.returnSov.set(null);
    const f = this.data.sovereignty()?.featureCollection.features.find((x) => x.properties.recordId === e.recordId);
    const regimeId = f?.properties.regimeId ?? e.regimeId ?? null;
    if (regimeId) void this.data.loadRegimeEvents(regimeId);
    this.focusRegimeId.set(regimeId);
    // tiles 模式：點到圖磚時才取被選政權的完整幾何（面板、蒙版、可見國名、高亮用），取到後對回 recordId
    // （同一政權同一天只有一筆主權紀錄）
    if (!f && regimeId && this.data.boundarySource === 'tiles') {
      void this.data.loadRegimeSovereignty(regimeId, this.state.date()).then((dto) => {
        if (this.selectedSov() !== e) return;
        const rec = dto?.featureCollection.features.find((x) => x.properties.regimeId === regimeId)?.properties.recordId;
        if (!rec) return;
        const resolved = { ...e, recordId: rec };
        this.selectedSov.set(resolved);
        this.focusRecord.set(rec);
      });
    }
  }

  /** 政權面板「相關衝突」點一項：切到衝突詳情（仍聚焦原政權），可返回。 */
  protected selectConflict(recordId: string): void {
    this.onConflictClick({ recordId, x: 0, y: 0 });
  }

  protected backToRegime(): void {
    const back = this.returnSov();
    if (!back) return;
    this.onSovereigntyClick(back.e);
  }

  /** 面板內容（事件、人物）是非同步載入的：等到可以捲到目標位置（最多 5 秒）。 */
  private restoreSheetScroll(top: number): void {
    const t0 = performance.now();
    const tick = () => {
      const body = this.sheetBody();
      if (body && body.scrollHeight - body.clientHeight >= top) { body.scrollTop = top; if (body.scrollTop === top) return; }
      if (performance.now() - t0 < 5000) setTimeout(tick, 100);
      else if (body) body.scrollTop = top;
    };
    setTimeout(tick, 0);
  }

  // ── 人物對話框 ──────────────────────────────────────────────────────────────
  private sheetBody(): HTMLElement | null {
    return document.querySelector<HTMLElement>('[data-testid="regime-sheet"] [data-testid="sovereignty-card-body"]');
  }

  /** 人物卡「查看詳情」：記下觸發元素與面板捲動位置，push `?person=`。 */
  protected openPerson(e: { personId: string; trigger: HTMLElement }): void {
    this.personReturn = { trigger: e.trigger, personId: e.personId, scroll: this.sheetBody()?.scrollTop ?? null };
    this.overlay.open(this.route, e.personId, !!this.personId());
  }

  /** 對話框退場動畫結束：若期間沒有重新打開同一人就卸載。 */
  protected onPersonHidden(pid: string): void {
    if (this.personId() !== pid && this.personMounted()[0] === pid) this.personMounted.set([]);
  }

  /** ×、Esc、背景點擊、手機關閉鈕共用：依設計 §4.3 決定 back 或 replace。 */
  protected closePerson(): void {
    if (!this.personId()) return;
    this.overlay.close(this.route);
  }

  private async loadPerson(id: string): Promise<void> {
    this.personState.set({ status: 'loading' });
    try {
      const bio = await this.api.getLeaderBio(id);
      if (this.personId() !== id) return;
      if (bio.retractedAt) {
        // 撤回重寫過：改指向新版本（不新增 history）；否則視為找不到
        if (bio.supersededBy) this.overlay.replacePerson(this.route, bio.supersededBy);
        else this.personNotFound();
        return;
      }
      this.personState.set({ status: 'ok', data: bio });
    } catch (err) {
      if (this.personId() !== id) return;
      if ((err as { status?: number })?.status === 404) this.personNotFound();
      else this.personState.set({ status: 'error' });
    }
  }

  /** person 參數指向不存在／已撤回的生平：toast，並 replace 移除 person（設計 §4.5）。 */
  private personNotFound(): void {
    this.toast?.warning(this.lang() === 'en' ? 'This person could not be found.' : '找不到這位人物的資料');
    this.overlay.replacePerson(this.route, null);
  }

  /** 對話框關閉後：還原面板捲動位置，焦點回到觸發的「查看詳情」按鈕（找不到就找同一人的按鈕）。 */
  private restoreAfterPerson(): void {
    const ret = this.personReturn;
    this.personReturn = null;
    afterNextRender(() => {
      const body = this.sheetBody();
      if (ret?.scroll != null && body && body.scrollTop !== ret.scroll) body.scrollTop = ret.scroll;
      const target = ret?.trigger?.isConnected ? ret.trigger
        : ret ? document.querySelector<HTMLElement>(`[data-person-trigger="${ret.personId}"]`) : null;
      target?.focus({ preventScroll: true });
    }, { injector: this.personInjector });
  }

  /** 時間線點事件：跳到該日期；新日期資料載入後，若此政權仍有國界紀錄就重新聚焦。 */
  /** 面板滑出完成：清掉內容；若不是「跳到事件日期後要重新聚焦」的暫時關閉，分頁回到概要。 */
  protected onSheetHidden(): void {
    this.sheet.set(null);
    if (!this.pendingRegime() && !this.sheetNow()) this.sovTab.set('overview');
  }

  protected jumpToEvent(date: string): void {
    const regime = this.focusRegimeId();
    this.clearSelection();
    this.pendingRegime.set(regime);
    this.state.setDate(date);
    // tiles 模式：新日期該政權的幾何要另外取（取到後由 pendingRegime effect 重新聚焦）
    if (regime && this.data.boundarySource === 'tiles') void this.data.loadRegimeSovereignty(regime, date);
  }

  /** 點衝突圖示：換成衝突卡，焦點政權不變（圖示保持顯示）。 */
  protected onConflictClick(e: MapConflictEvent): void {
    this.hover.set(null);
    this.selected.set(null);
    this.focusFitBounds.set(null);
    this.selectedGap.set(null);
    this.conflictHalf.set(false);
    this.selectedConflict.set(e);
  }

  protected onGapClick(e: MapGapEvent): void {
    this.hover.set(null);
    this.selected.set(null);
    this.selectedConflict.set(null);
    this.focusRegimeId.set(null);
    this.focusRecord.set(null);
    this.focusFitBounds.set(null);
    this.selectedGap.set(e);
  }

  protected clearSelection(): void {
    this.selected.set(null);
    this.selectedGap.set(null);
    this.selectedSov.set(null);
    this.selectedConflict.set(null);
    this.focusRegimeId.set(null);
    this.focusRecord.set(null);
    this.focusFitBounds.set(null);
    this.returnSov.set(null);
    this.data.clearRegimeSovereignty();
  }

  protected onScanDone(): void {
    this.scanPhase.set('idle');
    this.scanSnapshot.set(null);
    this.scanTargetDate = '';
  }

  protected onMapUserMove(): void {
    if (this.scanPhase() === 'idle') return;
    cancelAnimationFrame(this.scanRafHandle);
    this.scanRafHandle = 0;
    this.scanTargetDate = '';
    this.scanPhase.set('idle');
    this.scanSnapshot.set(null);
  }

  private async startScan(targetDate: string): Promise<void> {
    this.scanTargetDate = targetDate;
    cancelAnimationFrame(this.scanRafHandle);
    this.scanRafHandle = 0;
    this.scanPhase.set('idle');
    this.scanSnapshot.set(null);
    const map = this.atlasMapComponent();
    if (!map) return;
    const snapshot = await map.captureSnapshot();
    if (this.scanTargetDate !== targetDate) return;
    if (!snapshot) return;
    this.scanSnapshot.set(snapshot);
    this.scanPhase.set('waiting');
  }

  protected onInvalidInput(): void {
    this.toast?.warning(this.lang() === 'en' ? 'Use YYYY-MM-DD' : '日期格式請用 YYYY-MM-DD');
  }

  /**
   * 日期被調整時的提示（網址、日期輸入超出資料範圍；陣營圖層範圍）：共用同一個全域 toast，
   * 加上 `.wl-date-notice` 方便辨識。description 用於補充第二句（例：關閉陣營圖層後又夾到資料範圍）。
   */
  protected notifyDate(title: string, description?: string): void {
    this.toast?.info(title, { description, class: DATE_NOTICE_CLASS });
  }
  protected outOfRange(requested: string, date: string): string {
    return outOfRangeNotice(requested, date, this.lang());
  }
  private campSystemName(): string {
    const sys = CAMP_SYSTEMS.find((s) => s.id === this.campSystem());
    return sys ? (this.lang() === 'en' ? sys.en : sys.zh) : this.campSystem();
  }
  /**
   * 陣營視角中輸入了這場戰爭時間軸以外的日期：保留使用者的日期（只夾到資料範圍），關閉陣營圖層並提示，
   * 不默默夾回陣營範圍（例：二戰陣營開著輸入 1914-08-01 → 關閉陣營圖層、顯示 1914-08-01）。
   */
  protected onCampFocusExit(requested: string): void {
    const f = this.timelineFocus();
    const { date, adjusted } = clampToRange(requested);
    const title = f
      ? campRangeNotice({ system: this.campSystemName(), range: f.domain, date, closed: true }, this.lang())
      : this.outOfRange(requested, date);
    this.showCamps.set(false);
    this.setDate(date);
    this.notifyDate(title, f && adjusted ? this.outOfRange(requested, date) : undefined);
  }

  protected tr(key: I18nKey, vars?: Record<string, string | number>): string {
    return t(key, this.lang() as Lang, vars);
  }
}

const INCOMPLETE_TOAST_KEY = 'wl.incompleteToastSeen';

/** 首次造訪才顯示（localStorage；無法使用時視為本次已看過，不重複跳出）。 */
let incompleteToastSeenFallback = false;
function incompleteToastSeen(): boolean {
  try {
    return globalThis.localStorage?.getItem(INCOMPLETE_TOAST_KEY) === '1' || incompleteToastSeenFallback;
  } catch {
    return incompleteToastSeenFallback;
  }
}
function markIncompleteToastSeen(): void {
  incompleteToastSeenFallback = true;
  try {
    globalThis.localStorage?.setItem(INCOMPLETE_TOAST_KEY, '1');
  } catch {
    /* 無 localStorage：只在本次執行期間記住 */
  }
}
