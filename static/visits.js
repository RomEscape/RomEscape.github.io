// This script is served by the research site. It never loads third-party JS.
(() => {
  'use strict';
  const {account, page, settings} = document.currentScript.dataset;
  const key = 'romescape:exclude-views:v1';
  const privacySignal = () => navigator.globalPrivacyControl === true ||
    navigator.doNotTrack === '1' || window.doNotTrack === '1';
  const excluded = () => localStorage.getItem(key) === '1';

  // The settings page works before a counter is connected and is never counted.
  if (settings === 'browser') {
    const label = document.getElementById('visit-choice');
    const button = document.getElementById('visit-toggle');
    const show = () => {
      try {
        const off = excluded();
        label.textContent = off ? '이 브라우저의 조회를 집계에서 제외합니다.' :
          privacySignal() ? '브라우저의 추적 방지 설정에 따라 조회를 제외합니다.' :
          '이 브라우저에는 조회 제외 설정이 없습니다.';
        button.textContent = off ? '제외 설정 해제' : '이 브라우저의 조회 제외';
        button.disabled = false;
      } catch {
        label.textContent = '브라우저 저장소를 사용할 수 없어 조회를 전송하지 않습니다.';
        button.disabled = true;
      }
    };
    button.addEventListener('click', () => {
      try {
        if (excluded()) localStorage.removeItem(key);
        else localStorage.setItem(key, '1');
        show();
      } catch {
        label.textContent = '설정을 저장하지 못했습니다. 이 사이트의 저장소 사용 권한을 확인하세요.';
      }
    });
    window.addEventListener('storage', show);
    window.addEventListener('pageshow', show);
    show();
    return;
  }

  if (!account || !/^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$/.test(account) ||
      !page || !/^\/(?!\/)[^?#]*$/.test(page) ||
      location.origin !== 'https://romescape.github.io' || window.top !== window.self ||
      navigator.webdriver || /bot\b|crawler|spider|headless|preview/i.test(navigator.userAgent)) return;

  let sent = false;
  function recordVisiblePage() {
    if (sent || document.visibilityState !== 'visible' || document.prerendering) return;
    sent = true;
    document.removeEventListener('visibilitychange', recordVisiblePage);
    document.removeEventListener('prerenderingchange', recordVisiblePage);
    try {
      if (privacySignal() || excluded()) return;
      // Only the public path generated at build time is used. No query or hash.
      const url = new URL('https://' + account + '.goatcounter.com/count');
      url.searchParams.set('p', page);
      fetch(url.href, {
        method: 'GET', mode: 'no-cors', credentials: 'omit', cache: 'no-store',
        referrerPolicy: 'no-referrer', redirect: 'error', keepalive: true
      }).catch(() => {});
    } catch {
      // A blocked preference store or tracker must never interrupt reading.
    }
  }
  document.addEventListener('visibilitychange', recordVisiblePage);
  document.addEventListener('prerenderingchange', recordVisiblePage);
  recordVisiblePage();
})();
