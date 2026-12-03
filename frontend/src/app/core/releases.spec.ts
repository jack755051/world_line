import releasesJson from '../../../public/releases.json';
import { parseReleases } from './releases';

describe('parseReleases', () => {
  it('不是 {releases: []} 回 null', () => {
    expect(parseReleases(null)).toBeNull();
    expect(parseReleases([])).toBeNull();
    expect(parseReleases({ releases: 'x' })).toBeNull();
  });

  it('略過格式不對的版本，其餘照版本號由新到舊', () => {
    const out = parseReleases({
      releases: [
        { version: '0.0.9', date: '2026-12-01', sections: [{ title: { 'zh-Hant': 'a' }, items: [{ 'zh-Hant': 'b' }] }] },
        { version: '0.0.10', date: '2026-12-02', sections: [{ title: { en: 'a' }, items: [{ en: 'b' }] }] },
        { version: 'latest', date: '2026-12-02', sections: [{ title: { en: 'a' }, items: [{ en: 'b' }] }] },
        { version: '0.1.0', date: '12/3', sections: [{ title: { en: 'a' }, items: [{ en: 'b' }] }] },
        { version: '0.2.0', date: '2026-12-03', sections: [{ title: { en: 'a' }, items: [] }] },
      ],
    });
    expect(out?.map((r) => r.version)).toEqual(['0.0.10', '0.0.9']);
  });

  it('專案的 public/releases.json 每一版都合格，且中英都有', () => {
    const raw = releasesJson as { releases: unknown[] };
    const out = parseReleases(raw)!;
    expect(out.length).toBe(raw.releases.length);
    for (const r of out)
      for (const s of r.sections) {
        expect(s.title['zh-Hant'] && s.title.en).toBeTruthy();
        for (const it of s.items) expect(it['zh-Hant'] && it.en).toBeTruthy();
      }
  });
});
