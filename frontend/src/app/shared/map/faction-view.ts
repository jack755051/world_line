import type { Camp } from './map-style';

/**
 * 陣營視角（憲法 §7 Decision 6，Tai 2026-11-24）的首都人物卡。
 * - 代表人物不由系統挑選：每個有陣營歸屬的政權，取選定日期當天的國家元首與政府首腦，放在它的首都。
 * - 排序依陣營內的加入日期（正式文件日期），不依國力；這裡只拿得到 API 給的陣營切片起日。
 * - 沒有首都座標的政權不出卡（不推估位置）；沒有領導人資料時卡片只寫政權名。
 */
export interface FactionLeader {
  name: string;
  title: string;
  role: string;
}

export interface FactionCard {
  regimeId: string;
  regimeName: string;
  camp: Camp;
  /** 卡片邊色：陣營代表色；共同交戰為所站那一邊的淺色。 */
  color: string;
  lngLat: [number, number];
  joinedOn: string | null;
  leaders: FactionLeader[];
}

export interface FactionInputs {
  /** regimeId → 陣營（只含 API 有陣營切片者）。 */
  campOf: (regimeId: string) => Camp | null;
  /** regimeId → 陣營填色（與地圖同一套）。 */
  colorOf: (regimeId: string) => string;
  /** regimeId → 陣營切片起日（加入日）。 */
  joinedOn: (regimeId: string) => string | null;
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
    const camp = i.campOf(c.regimeId);
    if (!camp || camp === 'neutral') continue;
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
    out.push({
      regimeId: c.regimeId,
      regimeName: i.regimeName(c.regimeId),
      camp,
      color: i.colorOf(c.regimeId),
      lngLat: [coords[0], coords[1]],
      joinedOn: i.joinedOn(c.regimeId),
      leaders,
    });
  }
  // 依加入日排序（早加入在前），同日依政權名；沒有日期的放最後
  return out.sort((a, b) => (a.joinedOn ?? '9999').localeCompare(b.joinedOn ?? '9999') || a.regimeName.localeCompare(b.regimeName));
}
