import { DestroyRef, effect, inject } from '@angular/core';
import { DOCUMENT } from '@angular/common';
import { t, type Lang } from './i18n';

/** <html lang> 的值：英文介面 'en'，其餘一律 'zh-Hant'（與 src/index.html 預設一致）。 */
export function htmlLangFor(lang: Lang): 'en' | 'zh-Hant' {
  return lang === 'en' ? 'en' : 'zh-Hant';
}

/**
 * 讓 <html lang>（與可選的 document.title）跟著介面語言（螢幕閱讀器、瀏覽器翻譯、分頁標題）。
 * 須在注入情境（constructor）呼叫。`title: true` 時一併把分頁標題設成 i18n `app.docTitle`；
 * 只有主地圖頁用（版本頁等其他頁的標題由路由 title 負責，不在這裡覆寫）。
 * 元件銷毀時 <html lang> 還原為 zh-Hant（避免離開英文頁後殘留）。
 */
export function syncDocumentLang(lang: () => Lang, opts: { title?: boolean } = {}): void {
  const doc = inject(DOCUMENT);
  effect(() => {
    const l = lang();
    doc.documentElement.lang = htmlLangFor(l);
    if (opts.title) doc.title = t('app.docTitle', l);
  });
  inject(DestroyRef).onDestroy(() => (doc.documentElement.lang = 'zh-Hant'));
}
