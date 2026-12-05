import { campaignPageTitle } from './campaign-title';

describe('戰役頁標題', () => {
  it('error：顯示明確錯誤標題（中英），不是「戰役」也不是「載入中…」', () => {
    expect(campaignPageTitle(undefined, 'error')).toBe('戰役資料載入失敗');
    expect(campaignPageTitle(undefined, 'error', 'en')).toBe('Campaign failed to load');
    // 已有部分資料但失敗：仍顯示錯誤標題
    expect(campaignPageTitle('敦克爾克', 'error')).toBe('戰役資料載入失敗');
  });

  it('loading（尚無資料）才顯示「載入中…」', () => {
    expect(campaignPageTitle(undefined, 'loading')).toBe('載入中…');
    expect(campaignPageTitle(null, 'idle', 'en')).toBe('Loading…');
  });

  it('有資料且未失敗：顯示戰役名稱', () => {
    expect(campaignPageTitle('敦克爾克', 'ready')).toBe('敦克爾克');
    expect(campaignPageTitle('敦克爾克', 'playing')).toBe('敦克爾克');
  });
});
