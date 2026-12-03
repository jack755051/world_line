import { DEFAULT_RANGE } from '../shared/timeline/timeline-scale';

/**
 * 首頁的初始日期與鏡頭（Tai 2026-12-03）。網址帶 ?date= 時以網址為準，這裡只決定沒帶時的預設。
 * - 日期：使用者當地的「100 年前的今天」，夾在第一階段範圍內（憲法 §1：1908-01-01～1945-09-30）。
 * - 鏡頭：依瀏覽器時區推估大致地區，只拉到看得到整個區域；不跳定位權限、資料不離開瀏覽器。推不出就用世界視角。
 */

/** 第一階段起點（憲法 §1）。終點跟時間軸同一個常數。 */
export const PHASE_START = '1908-01-01';

export function hundredYearsAgo(now: Date = new Date()): string {
  const y = now.getFullYear() - 100;
  const m = now.getMonth() + 1;
  let d = now.getDate();
  // 2/29 在百年前不是閏年時退到 2/28（例：2100-02-29 不存在，但保險起見一律檢查）
  if (m === 2 && d === 29 && !(y % 4 === 0 && (y % 100 !== 0 || y % 400 === 0))) d = 28;
  const iso = `${String(y).padStart(4, '0')}-${String(m).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
  if (iso < PHASE_START) return PHASE_START;
  if (iso > DEFAULT_RANGE.end) return DEFAULT_RANGE.end;
  return iso;
}

export interface StartCamera {
  region: StartRegion;
  center: [number, number];
  zoom: number;
}

export type StartRegion =
  | 'east-asia' | 'southeast-asia' | 'south-asia' | 'middle-east' | 'europe'
  | 'africa' | 'north-america' | 'latin-america' | 'oceania' | 'world';

/** 各地區的鏡頭：拉遠到看得到整個區域和鄰近地區（Tai 2026-12-03「照用」的對應表）。 */
export const REGION_CAMERAS: Record<StartRegion, { center: [number, number]; zoom: number }> = {
  'east-asia': { center: [118, 31], zoom: 3.1 },
  'southeast-asia': { center: [112, 6], zoom: 3.1 },
  'south-asia': { center: [79, 22], zoom: 3.3 },
  'middle-east': { center: [46, 31], zoom: 3.2 },
  europe: { center: [15, 50], zoom: 3.4 },
  africa: { center: [18, 3], zoom: 2.6 },
  'north-america': { center: [-97, 42], zoom: 2.8 },
  'latin-america': { center: [-68, -12], zoom: 2.6 },
  oceania: { center: [145, -26], zoom: 3.0 },
  world: { center: [20, 25], zoom: 1.5 },
};

const EAST_ASIA = new Set([
  'Asia/Taipei', 'Asia/Tokyo', 'Asia/Seoul', 'Asia/Pyongyang', 'Asia/Shanghai', 'Asia/Chongqing', 'Asia/Harbin', 'Asia/Urumqi',
  'Asia/Hong_Kong', 'Asia/Macau', 'Asia/Ulaanbaatar', 'Asia/Choibalsan', 'Asia/Hovd',
  // 俄羅斯遠東
  'Asia/Vladivostok', 'Asia/Khabarovsk', 'Asia/Sakhalin', 'Asia/Magadan', 'Asia/Kamchatka', 'Asia/Anadyr', 'Asia/Yakutsk', 'Asia/Chita',
  'Asia/Srednekolymsk', 'Asia/Ust-Nera', 'Asia/Khandyga',
  'Japan', 'ROC', 'ROK', 'PRC', 'Hongkong',
]);
const SOUTHEAST_ASIA = new Set([
  'Asia/Bangkok', 'Asia/Jakarta', 'Asia/Pontianak', 'Asia/Makassar', 'Asia/Jayapura', 'Asia/Manila', 'Asia/Singapore',
  'Asia/Ho_Chi_Minh', 'Asia/Saigon', 'Asia/Kuala_Lumpur', 'Asia/Kuching', 'Asia/Yangon', 'Asia/Rangoon', 'Asia/Phnom_Penh',
  'Asia/Vientiane', 'Asia/Brunei', 'Asia/Dili', 'Singapore',
]);
const SOUTH_ASIA = new Set([
  'Asia/Kolkata', 'Asia/Calcutta', 'Asia/Karachi', 'Asia/Dhaka', 'Asia/Dacca', 'Asia/Kathmandu', 'Asia/Katmandu', 'Asia/Colombo',
  'Asia/Thimphu', 'Indian/Maldives',
]);
const MIDDLE_EAST = new Set([
  'Asia/Tehran', 'Asia/Riyadh', 'Asia/Baghdad', 'Asia/Jerusalem', 'Asia/Tel_Aviv', 'Asia/Dubai', 'Asia/Tashkent', 'Asia/Samarkand',
  'Asia/Kabul', 'Asia/Kuwait', 'Asia/Qatar', 'Asia/Bahrain', 'Asia/Muscat', 'Asia/Aden', 'Asia/Amman', 'Asia/Beirut', 'Asia/Damascus',
  'Asia/Gaza', 'Asia/Hebron', 'Asia/Nicosia', 'Asia/Famagusta', 'Asia/Baku', 'Asia/Tbilisi', 'Asia/Yerevan', 'Asia/Ashgabat',
  'Asia/Dushanbe', 'Asia/Bishkek', 'Asia/Almaty', 'Asia/Qyzylorda', 'Asia/Aqtobe', 'Asia/Aqtau', 'Asia/Atyrau', 'Asia/Oral',
  'Asia/Qostanay', 'Europe/Istanbul', 'Asia/Istanbul', 'Turkey', 'Iran', 'Israel',
]);
// 北美：美國、加拿大、墨西哥（其餘 America/* 歸中南美）
const NORTH_AMERICA_PREFIX = ['US/', 'Canada/'];
const NORTH_AMERICA = new Set([
  'America/New_York', 'America/Chicago', 'America/Denver', 'America/Los_Angeles', 'America/Phoenix', 'America/Anchorage',
  'America/Juneau', 'America/Sitka', 'America/Metlakatla', 'America/Yakutat', 'America/Nome', 'America/Adak', 'America/Boise',
  'America/Detroit', 'America/Menominee', 'America/Indiana/Indianapolis', 'America/Indianapolis', 'America/Kentucky/Louisville',
  'America/Louisville', 'America/North_Dakota/Center', 'America/Toronto', 'America/Vancouver', 'America/Edmonton', 'America/Winnipeg',
  'America/Regina', 'America/Halifax', 'America/St_Johns', 'America/Moncton', 'America/Glace_Bay', 'America/Goose_Bay',
  'America/Whitehorse', 'America/Dawson', 'America/Dawson_Creek', 'America/Fort_Nelson', 'America/Creston', 'America/Yellowknife',
  'America/Inuvik', 'America/Iqaluit', 'America/Rankin_Inlet', 'America/Resolute', 'America/Cambridge_Bay', 'America/Swift_Current',
  'America/Atikokan', 'America/Montreal', 'America/Mexico_City', 'America/Monterrey', 'America/Merida', 'America/Cancun',
  'America/Matamoros', 'America/Chihuahua', 'America/Ojinaga', 'America/Ciudad_Juarez', 'America/Hermosillo', 'America/Mazatlan',
  'America/Bahia_Banderas', 'America/Tijuana', 'Pacific/Honolulu',
]);

/** 時區 → 地區。推不出（UTC、俄羅斯西伯利亞時區、南極等）回 world。 */
export function regionForTimeZone(tz: string | null | undefined): StartRegion {
  if (!tz) return 'world';
  if (tz.startsWith('America/Indiana/') || tz.startsWith('America/Kentucky/') || tz.startsWith('America/North_Dakota/')) return 'north-america';
  if (NORTH_AMERICA.has(tz) || NORTH_AMERICA_PREFIX.some((p) => tz.startsWith(p))) return 'north-america';
  if (tz.startsWith('America/') || tz.startsWith('Brazil/') || tz.startsWith('Chile/') || tz === 'Cuba' || tz === 'Jamaica') return 'latin-america';
  if (EAST_ASIA.has(tz)) return 'east-asia';
  if (SOUTHEAST_ASIA.has(tz)) return 'southeast-asia';
  if (SOUTH_ASIA.has(tz)) return 'south-asia';
  if (MIDDLE_EAST.has(tz)) return 'middle-east';
  if (tz.startsWith('Europe/') || tz === 'GB' || tz === 'Eire' || tz === 'Poland' || tz === 'Portugal' || tz === 'W-SU') return 'europe';
  if (tz.startsWith('Africa/') || tz === 'Egypt' || tz === 'Libya') return 'africa';
  if (tz.startsWith('Australia/') || tz === 'Pacific/Auckland' || tz === 'Pacific/Chatham' || tz === 'NZ' || tz === 'Pacific/Fiji'
    || tz === 'Pacific/Port_Moresby' || tz === 'Pacific/Guadalcanal' || tz === 'Pacific/Noumea') return 'oceania';
  return 'world';
}

export function startCamera(tz: string | null | undefined = browserTimeZone()): StartCamera {
  const region = regionForTimeZone(tz);
  return { region, ...REGION_CAMERAS[region] };
}

function browserTimeZone(): string | null {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone ?? null;
  } catch {
    return null;
  }
}
