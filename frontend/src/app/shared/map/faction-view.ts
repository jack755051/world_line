import type { ExpressionSpecification, FilterSpecification } from 'maplibre-gl';
import type { AlignmentSupplementDto, RegimeAlignmentDto } from '../../core/api/api-types';
import { t, type Lang } from '../../core/i18n';
import { addMonths, toDayNumber } from '../../core/dates';
import { tileDateFilter } from './boundary-tiles';
import { FACTION_FILL, factionCampOf, factionColor, factionSideOf, hatchImageId, lighten, type FactionCamp, type FactionSide } from './map-style';

/**
 * 陣營視角（憲法 §7 Decision 6，Tai 2026-11-24）。
 * - 陣營歸屬取自 GET /alignments?date=&system=（當日、該體系全部有效切片），不取自控制區資料。
 * - 代表人物不由系統挑選：每個有陣營歸屬的政權，取選定日期當天的國家元首與政府首腦，放在它的首都。
 * - 排序依陣營內的加入日期（正式文件日期），不依國力；這裡只拿得到 API 給的陣營切片起日。
 * - 沒有首都座標的政權不出卡（不推估位置）；沒有領導人資料時卡片只寫政權名。
 * - 中立（neutral）不上色、不出卡。
 * - 顏色用陣營視角專用的對立色（FACTION_FILL，藍 vs 橘紅），不用一般地圖的 CAMP_FILL。
 */
export interface FactionLeader {
  name: string;
  title: string;
  role: string;
}

/** 正式成員（axis／allies／entente／central）或共同交戰（co_belligerent，卡片較小、顏色較淺）。 */
export type FactionTier = 'member' | 'co';

export interface FactionMember {
  camp: FactionCamp;
  /** 所站那一邊：正式成員＝自己的陣營；共同交戰＝API 的 side（沒有就 null）。 */
  side: FactionSide | null;
  tier: FactionTier;
  /** 地圖遮罩與卡片邊色：陣營視角色；共同交戰為所站那一邊的淺色（factionColor）。 */
  color: string;
  joinedOn: string | null;
}

export interface FactionCard extends FactionMember {
  regimeId: string;
  regimeName: string;
  lngLat: [number, number];
  leaders: FactionLeader[];
}

/** 陣營切片 → 各政權的陣營（中立與前端不認得的陣營值略過；同一政權多筆時取起日最早者）。 */
export function factionMembers(slices: readonly Pick<RegimeAlignmentDto, 'regimeId' | 'camp' | 'side' | 'validPeriod'>[]): Map<string, FactionMember> {
  const out = new Map<string, FactionMember>();
  const sorted = [...slices].sort((a, b) => (a.validPeriod.start ?? '').localeCompare(b.validPeriod.start ?? ''));
  for (const a of sorted) {
    if (out.has(a.regimeId)) continue;
    const camp = factionCampOf(a.camp);
    if (!camp) continue;
    const co = camp === 'cobelligerent';
    const side = co ? factionSideOf(a.side) : (camp as FactionSide);
    out.set(a.regimeId, { camp, side, tier: co ? 'co' : 'member', color: factionColor(camp, side), joinedOn: a.validPeriod.start ?? null });
  }
  return out;
}

/** 地圖遮罩色：regimeId → 陣營色（只含有陣營的成員）。 */
export function factionFills(members: ReadonlyMap<string, FactionMember>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [id, m] of members) out[id] = m.color;
  return out;
}

/**
 * 「2b」補充（Tai 2026-11-25；憲法 §6「陣營」：參戰日只作補充，不構成陣營歸類）：當日在該體系沒有切片、
 * 但已與某一大陣營成員交戰的政權（GET /alignments/supplements）。地圖以對立那一方的淡色斜線呈現；不出首都卡、不算成員數。
 */
export interface FactionSupplement {
  side: FactionSide;
  /** 斜線色（該方代表色的淡色） */
  color: string;
  /** MapLibre 圖樣 id（hatchImageId，styleimagemissing／addHatch 依 id 畫出） */
  pattern: string;
  events: AlignmentSupplementDto['events'];
}
/** 補充斜線的淡化程度（與白色混合）：比共同交戰的實心淡色（0.5）略深，斜線才看得清楚。 */
export const FACTION_SUPP_LIGHTEN = 0.4;
export function factionSupplementColor(side: FactionSide): string {
  return lighten(FACTION_FILL[side], FACTION_SUPP_LIGHTEN);
}

/** API 補充 → 各政權的補充；只留該體系兩方，已是成員（有切片）的政權略過（API 已排除，這裡再防一次）。 */
export function factionSupplements(list: readonly AlignmentSupplementDto[] | null | undefined, members: ReadonlyMap<string, FactionMember>, system: CampSystem): Map<string, FactionSupplement> {
  const sides = new Set<string>((CAMP_SYSTEMS.find((x) => x.id === system) ?? CAMP_SYSTEMS[1]).sides);
  const out = new Map<string, FactionSupplement>();
  for (const x of list ?? []) {
    if (x.system !== system || !sides.has(x.side) || members.has(x.regimeId) || x.events.length === 0) continue;
    const side = x.side as FactionSide;
    const color = factionSupplementColor(side);
    out.set(x.regimeId, { side, color, pattern: hatchImageId(color, 'partial'), events: x.events });
  }
  return out;
}

/** 補充斜線圖樣：regimeId → 圖樣 id。 */
export function factionSupplementPatterns(supps: ReadonlyMap<string, FactionSupplement>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [id, s] of supps) out[id] = s.pattern;
  return out;
}

/** 補充的文字（依體系：二戰「未簽宣言」、一戰「未簽約」）。 */
export function factionSupplementLabel(system: CampSystem, lang: Lang): string {
  return t(system === 'ww1' ? 'camp.supp.ww1' : 'camp.supp.ww2', lang);
}

export interface FactionInputs {
  members: ReadonlyMap<string, FactionMember>;
  capitals: readonly { regimeId: string; location: { type: string; coordinates: unknown } }[];
  leaders: readonly { regimeId: string; name: string; nameZh?: string | null; title?: string | null; role: string }[];
  regimeName: (regimeId: string) => string;
  lang: string;
}

const ROLE_ORDER: Record<string, number> = { head_of_state: 0, head_of_government: 1 };

export function factionCards(i: FactionInputs): FactionCard[] {
  const out: FactionCard[] = [];
  const seen = new Set<string>();
  for (const c of i.capitals) {
    if (seen.has(c.regimeId)) continue;
    const m = i.members.get(c.regimeId);
    if (!m) continue;
    const coords = c.location.type === 'Point' ? (c.location.coordinates as number[]) : null;
    if (!coords || coords.length < 2) continue;
    seen.add(c.regimeId);
    const leaders = i.leaders
      .filter((l) => l.regimeId === c.regimeId && l.role in ROLE_ORDER)
      .sort((a, b) => ROLE_ORDER[a.role] - ROLE_ORDER[b.role])
      .map((l) => ({ name: (i.lang.startsWith('zh') && l.nameZh) || l.name, title: l.title ?? '', role: l.role }))
      // 同一人兼任元首與首腦（例：希特勒 1934 年後）只列一次，頭銜合併
      .reduce<FactionLeader[]>((acc, l) => {
        const same = acc.find((x) => x.name === l.name);
        if (same) { if (l.title && !same.title.includes(l.title)) same.title = same.title ? `${same.title}／${l.title}` : l.title; }
        else acc.push(l);
        return acc;
      }, []);
    out.push({ ...m, regimeId: c.regimeId, regimeName: i.regimeName(c.regimeId), lngLat: [coords[0], coords[1]], leaders });
  }
  // 依加入日排序（早加入在前），同日依政權名；沒有日期的放最後
  return out.sort((a, b) => (a.joinedOn ?? '9999').localeCompare(b.joinedOn ?? '9999') || a.regimeName.localeCompare(b.regimeName));
}

/**
 * 陣營體系清單（下拉選單由此產生；之後加冷戰等體系只要在這裡加一筆，並給它的兩個對立方）。
 * sides：圖例順序（[甲方, 乙方]），共同交戰依 side 分到這兩方之下。
 */
export const CAMP_SYSTEMS = [
  { id: 'ww1', zh: '第一次世界大戰', en: 'World War I', sides: ['entente', 'central'] },
  { id: 'ww2', zh: '第二次世界大戰', en: 'World War II', sides: ['allies', 'axis'] },
] as const satisfies readonly { id: string; zh: string; en: string; sides: readonly [FactionSide, FactionSide] }[];
export type CampSystem = (typeof CAMP_SYSTEMS)[number]['id'];

/**
 * 後備：體系起訖（GET /alignments/systems）取不到時進入陣營視角用的體系（不跳日期）：1919-06-28（凡爾賽條約）之前為一戰，之後為二戰。
 * 正常情況走 campEntry。
 */
export function defaultCampSystem(date: string): CampSystem {
  return date < '1919-06-28' ? 'ww1' : 'ww2';
}

/** 陣營體系的戰爭期間（GET /alignments/systems；Tai 2026-11-25「時間軸跟著陣營視角」）。 */
export interface CampPeriod {
  system: CampSystem;
  /** 戰爭起訖（含） */
  start: string;
  end: string;
  /** 兩方陣營都正式存在的起日；null＝還沒有（例：一戰陣營資料尚未建置） */
  bothCampsFrom: string | null;
}

/** API 回應 → 只留前端認得的體系（CAMP_SYSTEMS）。 */
export function campPeriods(list: readonly { system: string; start: string; end: string; bothCampsFrom?: string | null }[] | null | undefined): CampPeriod[] {
  const ids = new Set<string>(CAMP_SYSTEMS.map((s) => s.id));
  return (list ?? [])
    .filter((x) => ids.has(x.system))
    .map((x) => ({ system: x.system as CampSystem, start: x.start, end: x.end, bothCampsFrom: x.bothCampsFrom ?? null }));
}

/** 規則 2：切到某體系時日期跳到它的「落地日」＝兩方陣營都正式存在的起日；沒有就用戰爭起日。 */
export function campLandingDay(p: CampPeriod): string {
  return p.bothCampsFrom ?? p.start;
}

/**
 * 規則 1：進入陣營視角時選體系。日期在某場戰爭 [start, end] 內 → 選它、日期不動；
 * 都不在 → 選時間上最近的戰爭（距起訖較近的一端），日期跳到它的落地日。沒有任何體系資料 → null。
 */
export function campEntry(date: string, periods: readonly CampPeriod[]): { system: CampSystem; date: string } | null {
  const inside = periods.find((p) => date >= p.start && date <= p.end);
  if (inside) return { system: inside.system, date };
  const d = toDayNumber(date);
  let best: CampPeriod | null = null;
  let bestDist = Infinity;
  for (const p of periods) {
    const dist = Math.min(Math.abs(d - toDayNumber(p.start)), Math.abs(d - toDayNumber(p.end)));
    if (dist < bestDist) {
      best = p;
      bestDist = dist;
    }
  }
  return best ? { system: best.system, date: campLandingDay(best) } : null;
}

/** 規則 3：陣營視角時間軸的範圍＝戰爭起訖前後各多 3 個月。 */
export const CAMP_TIMELINE_PAD_MONTHS = 3;
export function campDomain(p: CampPeriod): { start: string; end: string } {
  return { start: addMonths(p.start, -CAMP_TIMELINE_PAD_MONTHS), end: addMonths(p.end, CAMP_TIMELINE_PAD_MONTHS) };
}

/** 陣營視角的取景預設（Tai 2026-11-24）：歐洲、太平洋為固定範圍；全球＝框住所有成員首都。 */
export type CampView = 'europe' | 'pacific' | 'global';
export const CAMP_VIEW_BOUNDS: Record<Exclude<CampView, 'global'>, [[number, number], [number, number]]> = {
  // 含北非與中東邊緣
  europe: [[-12, 30], [45, 66]],
  // 傾斜後畫面上緣（遠處）壓縮，範圍往南放：含澳洲北部、日本與中國沿海
  pacific: [[95, -28], [180, 46]],
};

const SIDE_LABEL: Record<FactionSide, { zh: string; en: string; coZh: string; coEn: string }> = {
  allies: { zh: '同盟', en: 'Allies', coZh: '共同交戰（同盟方）', coEn: 'Co-belligerent (Allied side)' },
  axis: { zh: '軸心', en: 'Axis', coZh: '共同交戰（軸心方）', coEn: 'Co-belligerent (Axis side)' },
  entente: { zh: '協約國', en: 'Entente', coZh: '共同交戰（協約方）', coEn: 'Co-belligerent (Entente side)' },
  central: { zh: '中歐同盟國', en: 'Central Powers', coZh: '共同交戰（中歐同盟方）', coEn: 'Co-belligerent (Central side)' },
};

export interface FactionLegendRow {
  key: string; label: string; color: string; count: number; co: boolean;
  /** 補充（2b）：淡色斜線樣本＋「補充」標記，不是陣營 */
  supp?: boolean;
}

/**
 * 陣營視角圖例：該體系兩方＋兩方的共同交戰，含當日成員數（政權數，不論有沒有首都）。
 * 當日有「2b」補充時，另列各方的補充列（淡色斜線，標「補充」；數量是補充的政權數，不算成員）。
 */
export function factionLegend(members: ReadonlyMap<string, FactionMember>, system: CampSystem, lang: string, supps: ReadonlyMap<string, FactionSupplement> = new Map()): FactionLegendRow[] {
  const sys = CAMP_SYSTEMS.find((x) => x.id === system) ?? CAMP_SYSTEMS[1];
  const en = lang === 'en';
  const rows: FactionLegendRow[] = [];
  for (const side of sys.sides) {
    const n = [...members.values()].filter((m) => m.tier === 'member' && m.side === side).length;
    rows.push({ key: side, label: en ? SIDE_LABEL[side].en : SIDE_LABEL[side].zh, color: factionColor(side, side), count: n, co: false });
  }
  for (const side of sys.sides) {
    const n = [...members.values()].filter((m) => m.tier === 'co' && m.side === side).length;
    rows.push({ key: `co-${side}`, label: en ? SIDE_LABEL[side].coEn : SIDE_LABEL[side].coZh, color: factionColor('cobelligerent', side), count: n, co: true });
  }
  const l = en ? 'en' : 'zh-Hant';
  for (const side of sys.sides) {
    const n = [...supps.values()].filter((x) => x.side === side).length;
    if (n === 0) continue;
    const label = t('camp.supp.side', l, { side: en ? SIDE_LABEL[side].en : SIDE_LABEL[side].zh, label: factionSupplementLabel(sys.id, l) });
    rows.push({ key: `supp-${side}`, label, color: factionSupplementColor(side), count: n, co: true, supp: true });
  }
  return rows;
}

/**
 * 陣營遮罩的 filter：成員政權的主權多邊形。
 * tiles 模式（day 有值）：圖磚 boundaries 層的 regime_id，且當日有效；geojson 模式（day 為 null）：sovereignty source 的 regimeId。
 * 沒有成員時什麼都不畫。
 */
export function factionMaskFilter(fills: Record<string, string>, day: number | null): FilterSpecification {
  const ids = Object.keys(fills).sort();
  if (ids.length === 0) return ['boolean', false] as unknown as FilterSpecification;
  const inList = ['in', ['get', day === null ? 'regimeId' : 'regime_id'], ['literal', ids]];
  return (day === null ? inList : ['all', tileDateFilter(day), inList]) as unknown as FilterSpecification;
}

/** 陣營遮罩色：依政權 id 對到陣營色（match）；沒有成員時給一個不會被畫出的預設色。 */
export function factionMaskColor(fills: Record<string, string>, day: number | null, fallback: string): ExpressionSpecification {
  const pairs = Object.entries(fills).sort(([a], [b]) => a.localeCompare(b));
  if (pairs.length === 0) return ['literal', fallback] as unknown as ExpressionSpecification;
  return ['match', ['get', day === null ? 'regimeId' : 'regime_id'], ...pairs.flat(), fallback] as unknown as ExpressionSpecification;
}

export interface CardRect { left: number; top: number; right: number; bottom: number }
export type CardMode = 'name' | 'dot';
export interface CardPlacement { mode: CardMode; /** 水平位移（px）：0＝置中於首都；正＝卡片往右、負＝往左（首都色點仍在首都）。 */ shift: number }

/**
 * 卡片避讓（簡單貪婪法）：卡片預設只寫政權名；依給定順序（正式成員在前、各自依加入日）逐張放，
 * 每張依序試置中／往右／往左，都撞到才退成只留首都上的陣營色點（滑過顯示政權名）。
 * 往右／往左＝卡片一側對齊首都（保留 edge px 讓色點仍落在卡片底邊上）。gap：卡片間最小間距（px）；view：地圖可見範圍（給了就不讓卡片超出左右邊）；obstacles：浮動 UI 的範圍。
 */
export function pickCardModes(cards: readonly CardRect[], gap = 3, edge = 6, view: CardRect | null = null, obstacles: readonly CardRect[] = []): CardPlacement[] {
  // obstacles：地圖上的浮動 UI（例：陣營面板），卡片不放在它們底下
  const kept: CardRect[] = [...obstacles];
  // 首都在畫面內、卡片卻超出左右邊也算放不下，改試往另一側移
  const out = (r: CardRect) => !!view && (r.left < view.left || r.right > view.right);
  const hits = (r: CardRect) => out(r) || kept.some((k) => r.left < k.right + gap && r.right + gap > k.left && r.top < k.bottom + gap && r.bottom + gap > k.top);
  const moved = (r: CardRect, dx: number): CardRect => ({ left: r.left + dx, right: r.right + dx, top: r.top, bottom: r.bottom });
  return cards.map((r) => {
    const half = Math.max(0, (r.right - r.left) / 2 - edge);
    for (const dx of [0, half, -half]) {
      const m = moved(r, dx);
      if (!hits(m)) { kept.push(m); return { mode: 'name' as const, shift: dx }; }
    }
    return { mode: 'dot' as const, shift: 0 };
  });
}
