import type { ExpressionSpecification, FilterSpecification } from 'maplibre-gl';
import type { RegimeAlignmentDto } from '../../core/api/api-types';
import { tileDateFilter } from './boundary-tiles';
import { alignmentFill, campOf, type Camp } from './map-style';

/**
 * 陣營視角（憲法 §7 Decision 6，Tai 2026-11-24）。
 * - 陣營歸屬取自 GET /alignments?date=&system=（當日、該體系全部有效切片），不取自控制區資料。
 * - 代表人物不由系統挑選：每個有陣營歸屬的政權，取選定日期當天的國家元首與政府首腦，放在它的首都。
 * - 排序依陣營內的加入日期（正式文件日期），不依國力；這裡只拿得到 API 給的陣營切片起日。
 * - 沒有首都座標的政權不出卡（不推估位置）；沒有領導人資料時卡片只寫政權名。
 * - 中立（neutral）不上色、不出卡。
 */
export interface FactionLeader {
  name: string;
  title: string;
  role: string;
}

/** 正式成員（axis／allies）或共同交戰（co_belligerent，卡片較小、顏色較淺）。 */
export type FactionTier = 'member' | 'co';

export interface FactionMember {
  camp: Camp;
  /** 所站那一邊：正式成員＝自己的陣營；共同交戰＝API 的 side（沒有就 null）。 */
  side: 'axis' | 'allies' | null;
  tier: FactionTier;
  /** 地圖遮罩與卡片邊色：陣營代表色；共同交戰為所站那一邊的淺色（alignmentFill）。 */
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
    const camp = campOf(a);
    const color = alignmentFill(a);
    if (!camp || camp === 'neutral' || !color) continue;
    const co = camp === 'cobelligerent';
    const side = co ? (a.side === 'axis' || a.side === 'allies' ? a.side : null) : (camp as 'axis' | 'allies');
    out.set(a.regimeId, { camp, side, tier: co ? 'co' : 'member', color, joinedOn: a.validPeriod.start ?? null });
  }
  return out;
}

/** 地圖遮罩色：regimeId → 陣營色（只含有陣營的成員）。 */
export function factionFills(members: ReadonlyMap<string, FactionMember>): Record<string, string> {
  const out: Record<string, string> = {};
  for (const [id, m] of members) out[id] = m.color;
  return out;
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

/** 進入陣營視角時的預設體系：1919-06-28（凡爾賽條約）之前為一戰，之後為二戰。 */
export function defaultCampSystem(date: string): 'ww1' | 'ww2' {
  return date < '1919-06-28' ? 'ww1' : 'ww2';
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
export type CardMode = 'full' | 'name' | 'dot';
export interface CardPlacement { mode: CardMode; /** 水平位移（px）：0＝置中於首都；正＝卡片往右、負＝往左（首都色點仍在首都）。 */ shift: number }

/**
 * 卡片避讓（簡單貪婪法）：依給定順序（正式成員在前、各自依加入日）逐張放。
 * 每張依序試：完整卡置中／往右／往左 → 只寫政權名置中／往右／往左 → 只留首都上的陣營色點（滑過顯示政權名）。
 * 往右／往左＝卡片一側對齊首都（保留 edge px 讓色點仍落在卡片底邊上）。gap：卡片間最小間距（px）；view：地圖可見範圍（給了就不讓卡片超出左右邊）。
 */
export function pickCardModes(cards: readonly { full: CardRect; name: CardRect }[], gap = 3, edge = 6, view: CardRect | null = null): CardPlacement[] {
  const kept: CardRect[] = [];
  // 首都在畫面內、卡片卻超出左右邊（例：最東的坎培拉）也算放不下，改試往另一側移
  const out = (r: CardRect) => !!view && (r.left < view.left || r.right > view.right);
  const hits = (r: CardRect) => out(r) || kept.some((k) => r.left < k.right + gap && r.right + gap > k.left && r.top < k.bottom + gap && r.bottom + gap > k.top);
  const moved = (r: CardRect, dx: number): CardRect => ({ left: r.left + dx, right: r.right + dx, top: r.top, bottom: r.bottom });
  return cards.map((c) => {
    for (const mode of ['full', 'name'] as const) {
      const r = c[mode];
      const half = Math.max(0, (r.right - r.left) / 2 - edge);
      for (const dx of [0, half, -half]) {
        const m = moved(r, dx);
        if (!hits(m)) { kept.push(m); return { mode, shift: dx }; }
      }
    }
    return { mode: 'dot', shift: 0 };
  });
}
