import type { CampaignStatus } from './campaign';
import { t, type Lang } from './i18n';

/**
 * 戰役頁標題（campaign-page-title）：error 一律顯示明確錯誤標題（即使已有部分資料）；
 * 尚無資料且未失敗才顯示「載入中…」；兩者不會同時出現。戰役頁目前只有中文介面，lang 預設 zh-Hant。
 */
export function campaignPageTitle(name: string | null | undefined, status: CampaignStatus, lang: Lang = 'zh-Hant'): string {
  if (status === 'error') return t('campaign.errorTitle', lang);
  return name ?? t('campaign.loading', lang);
}
