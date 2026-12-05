import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { ActivatedRoute, RouterLink } from '@angular/router';
import { LucideArrowLeft } from '@lucide/angular';
import { versionInfo } from '../../core/version';
import { ReleaseInfoService, shortTime } from '../../core/release-info';
import { AtlasState } from '../../core/atlas-state';
import { localized, t, type Lang } from '../../core/i18n';
import type { LocalizedText } from '../../core/api/api-types';
import { syncDocumentLang } from '../../core/doc-lang';
import { parseReleases, RELEASES_URL, type ReleaseNote } from '../../core/releases';

/**
 * 版本資訊與版本紀錄頁（ccq 03-version-page；PRD §8.14，Tai 2026-12-03）。
 * 上半部：版本號、資料／圖磚／映像發佈時間。下半部：讀 public/releases.json 的使用者版本紀錄（中英雙語），
 * 不再直接顯示開發者用的 CHANGELOG.md。語言：網址 ?lang=en 優先（頁首連結會帶），否則沿用主地圖的語言。
 */
@Component({
  selector: 'wl-version-page',
  imports: [RouterLink, LucideArrowLeft],
  host: { class: 'block h-full' },
  template: `
    <main data-testid="version-page" class="flex min-h-full items-start justify-center bg-wl-background py-12 px-4" [attr.lang]="lang() === 'en' ? 'en' : 'zh-Hant'">
      <div class="wl-paper flex w-full max-w-[640px] flex-col gap-6 px-8 py-8">
        <h1 class="wl-title1 text-center">{{ en() ? 'Version' : '版本資訊' }}</h1>

        <dl class="flex flex-col gap-2 text-sm">
          <div class="flex gap-3">
            <dt class="w-24 shrink-0 font-semibold opacity-60">{{ en() ? 'Version' : '版本號' }}</dt>
            <dd data-testid="version-number">{{ release.version() }}</dd>
          </div>
          @if (release.info(); as info) {
            <div class="flex gap-3">
              <dt class="w-24 shrink-0 font-semibold opacity-60">{{ en() ? 'Data' : '資料' }}</dt>
              <dd data-testid="version-data">
                @if (info.db?.releasedAt) { <div>{{ en() ? 'Database' : '資料庫' }} {{ shortTime(info.db?.releasedAt) }}</div> }
                @if (info.overlay?.version) { <div>overlay <span class="font-mono">{{ info.overlay?.version }}</span> {{ shortTime(info.overlay?.releasedAt) }}</div> }
                @if (info.boundaries?.version) { <div>{{ en() ? 'Borders' : '疆界' }} <span class="font-mono">{{ info.boundaries?.version }}</span> {{ shortTime(info.boundaries?.releasedAt) }}</div> }
                @if (info.image?.tag || info.image?.commit) { <div>{{ en() ? 'Image' : '映像' }} <span class="font-mono">{{ info.image?.tag }} {{ info.image?.commit }}</span></div> }
              </dd>
            </div>
          }
          <div class="flex gap-3">
            <dt class="w-24 shrink-0 font-semibold opacity-60">{{ en() ? 'Built' : '建置時間' }}</dt>
            <dd data-testid="version-build-time">{{ buildTime }}</dd>
          </div>
          <div class="flex gap-3">
            <dt class="w-24 shrink-0 font-semibold opacity-60">Commit</dt>
            <dd data-testid="version-commit" class="font-mono">{{ commit }}</dd>
          </div>
        </dl>

        <hr class="border-current opacity-10" />

        <section>
          <h2 class="wl-title1 mb-4 text-base">{{ en() ? 'Release notes' : '版本紀錄' }}</h2>
          @if (releases(); as list) {
            @if (list.length) {
              <ol data-testid="release-list" class="flex flex-col gap-6">
                @for (r of list; track r.version) {
                  <li data-testid="release-entry" [attr.data-version]="r.version">
                    <h3 class="mb-2 flex items-baseline gap-3">
                      <span class="font-mono text-sm font-semibold">v{{ r.version }}</span>
                      <span class="text-xs opacity-60">{{ r.date }}</span>
                    </h3>
                    @for (s of r.sections; track $index) {
                      <h4 class="mt-3 mb-1 text-xs font-semibold opacity-70">{{ tx(s.title).text }}</h4>
                      <ul class="flex list-disc flex-col gap-1 pl-5 text-sm leading-relaxed">
                        @for (it of s.items; track $index) {
                          <li>{{ tx(it).text }}@if (tx(it).untranslated) { <span class="wl-badge ml-1">{{ untranslated() }}</span> }</li>
                        }
                      </ul>
                    }
                  </li>
                }
              </ol>
            } @else {
              <p data-testid="release-empty" class="text-xs opacity-60">{{ en() ? 'No release notes yet' : '尚無版本紀錄' }}</p>
            }
          } @else if (releasesError()) {
            <p data-testid="release-error" class="text-xs opacity-60">{{ en() ? 'Could not load the release notes' : '無法載入版本紀錄' }}</p>
          } @else {
            <p class="text-xs opacity-60">{{ en() ? 'Loading…' : '載入中…' }}</p>
          }
        </section>

        <div class="text-center">
          <a routerLink="/" [queryParams]="en() ? { lang: 'en' } : null" data-testid="version-back"
             class="wl-btn-secondary inline-flex h-9 items-center gap-2 px-5 wl-text2">
            <svg lucideArrowLeft class="size-3.5" aria-hidden="true"></svg>{{ en() ? 'Back to the map' : '回主地圖' }}
          </a>
        </div>
      </div>
    </main>
  `,
})
export class VersionPage implements OnInit {
  protected readonly release = inject(ReleaseInfoService);
  private readonly state = inject(AtlasState);
  private readonly route = inject(ActivatedRoute);
  protected readonly shortTime = shortTime;
  protected readonly buildTime = versionInfo.buildTime;
  protected readonly commit = versionInfo.commit;

  private readonly queryLang = signal<Lang | null>(null);
  protected readonly lang = computed<Lang>(() => this.queryLang() ?? this.state.lang());
  protected readonly en = computed(() => this.lang() === 'en');
  protected readonly untranslated = computed(() => t('untranslated', this.lang()));

  protected readonly releases = signal<ReleaseNote[] | null>(null);

  constructor() {
    // <html lang> 跟著版本頁語言（?lang=en）；分頁標題由路由 title 負責，這裡不覆寫
    syncDocumentLang(this.lang);
  }
  protected readonly releasesError = signal(false);

  protected tx(text: LocalizedText): { text: string; untranslated: boolean } {
    return localized(text, this.lang());
  }

  ngOnInit(): void {
    const q = this.route.snapshot.queryParamMap.get('lang');
    if (q === 'en' || q === 'zh-Hant') this.queryLang.set(q);
    fetch(RELEASES_URL, { cache: 'no-cache' })
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((raw) => {
        const list = parseReleases(raw);
        if (list) this.releases.set(list);
        else this.releasesError.set(true);
      })
      .catch(() => this.releasesError.set(true));
  }
}
