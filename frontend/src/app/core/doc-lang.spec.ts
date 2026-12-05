import { Component, signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import type { Lang } from './i18n';
import { htmlLangFor, syncDocumentLang } from './doc-lang';

const lang = signal<Lang>('zh-Hant');

@Component({ selector: 'wl-doc-lang-host', template: '' })
class Host {
  constructor() {
    syncDocumentLang(lang, { title: true });
  }
}

@Component({ selector: 'wl-doc-lang-host-no-title', template: '' })
class HostNoTitle {
  constructor() {
    syncDocumentLang(lang);
  }
}

describe('doc-lang：<html lang> 與分頁標題跟著語言', () => {
  afterEach(() => {
    lang.set('zh-Hant');
    document.documentElement.lang = 'zh-Hant';
  });

  it('htmlLangFor：en → en，其餘 zh-Hant', () => {
    expect(htmlLangFor('en')).toBe('en');
    expect(htmlLangFor('zh-Hant')).toBe('zh-Hant');
  });

  it('切到英文：<html lang="en">、標題英文；切回中文還原；銷毀時 lang 還原 zh-Hant', async () => {
    const fixture = TestBed.createComponent(Host);
    await fixture.whenStable();
    expect(document.documentElement.lang).toBe('zh-Hant');
    expect(document.title).toBe('Sanring World Line');
    lang.set('en');
    await fixture.whenStable();
    expect(document.documentElement.lang).toBe('en');
    expect(document.title).toBe('Sanring World Line — 1908–1945');
    lang.set('zh-Hant');
    await fixture.whenStable();
    expect(document.documentElement.lang).toBe('zh-Hant');
    expect(document.title).toBe('Sanring World Line');
    lang.set('en');
    await fixture.whenStable();
    fixture.destroy();
    expect(document.documentElement.lang).toBe('zh-Hant');
  });

  it('不帶 title：只改 lang，不動分頁標題（版本頁標題由路由負責）', async () => {
    document.title = '版本｜Sanring World Line';
    const fixture = TestBed.createComponent(HostNoTitle);
    lang.set('en');
    await fixture.whenStable();
    expect(document.documentElement.lang).toBe('en');
    expect(document.title).toBe('版本｜Sanring World Line');
  });
});
