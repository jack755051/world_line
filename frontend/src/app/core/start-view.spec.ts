import { hundredYearsAgo, regionForTimeZone, startCamera } from './start-view';

describe('start-view', () => {
  it('100 年前的今天（用當地日期）', () => {
    expect(hundredYearsAgo(new Date(2026, 11, 3))).toBe('1926-12-03');
    expect(hundredYearsAgo(new Date(2045, 8, 30))).toBe('1945-09-30');
  });
  it('超出第一階段範圍時夾住', () => {
    expect(hundredYearsAgo(new Date(2045, 9, 1))).toBe('1945-09-30');
    expect(hundredYearsAgo(new Date(2050, 0, 1))).toBe('1945-09-30');
    expect(hundredYearsAgo(new Date(2007, 0, 1))).toBe('1908-01-01');
  });
  it('2/29 在百年前也是閏年時照用', () => {
    expect(hundredYearsAgo(new Date(2028, 1, 29))).toBe('1928-02-29');
  });
  it('時區 → 地區（Tai 2026-12-03 對應表）', () => {
    expect(regionForTimeZone('Asia/Taipei')).toBe('east-asia');
    expect(regionForTimeZone('Asia/Vladivostok')).toBe('east-asia');
    expect(regionForTimeZone('Asia/Bangkok')).toBe('southeast-asia');
    expect(regionForTimeZone('Asia/Kolkata')).toBe('south-asia');
    expect(regionForTimeZone('Europe/Istanbul')).toBe('middle-east');
    expect(regionForTimeZone('Europe/Moscow')).toBe('europe');
    expect(regionForTimeZone('Europe/Berlin')).toBe('europe');
    expect(regionForTimeZone('Africa/Cairo')).toBe('africa');
    expect(regionForTimeZone('America/New_York')).toBe('north-america');
    expect(regionForTimeZone('America/Indiana/Knox')).toBe('north-america');
    expect(regionForTimeZone('America/Mexico_City')).toBe('north-america');
    expect(regionForTimeZone('America/Sao_Paulo')).toBe('latin-america');
    expect(regionForTimeZone('Australia/Sydney')).toBe('oceania');
    expect(regionForTimeZone('Asia/Novosibirsk')).toBe('world');
    expect(regionForTimeZone('UTC')).toBe('world');
    expect(regionForTimeZone(null)).toBe('world');
  });
  it('推不出時用世界視角', () => {
    expect(startCamera('Etc/UTC').region).toBe('world');
  });
});
