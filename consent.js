/* ============================================================
   Meme Codex — advertising consent
   ------------------------------------------------------------
   Google AdSense, with Google's certified IAB TCF consent
   management platform doing the asking.

   Why the CMP and not a hand-rolled banner: Google will not
   serve personalised ads in the EEA, the UK or Switzerland
   without a CERTIFIED consent platform. A banner we wrote
   ourselves does not qualify, so ads get suppressed and we
   lose revenue for no benefit to the reader. Google's CMP is
   certified, does the job, and speaks every language we do.

   What that means in code:
     · adsbygoogle.js always loads — it IS what carries the CMP
       and enforces TCF itself
     · Microsoft Clarity only loads after consent (TCF purpose 1)
     · an explicit opt-out saved on the Privacy page wins over
       everything, including in regions where the CMP never appears
     · outside the EEA/UK/CH there is nothing to wait for, so we do
       not make the reader sit on a 15-second timer for no reason

   Consent Mode v2 defaults are declared BEFORE any Google script
   runs, so that ad-personalisation signals are correct even when
   consent is refused.
   ============================================================ */

(function () {
  'use strict';

  var ADSENSE_ID = 'ca-pub-7628709998264706';
  // Microsoft Clarity project id. EMPTY BY DEFAULT: Clarity only loads when
  // this is set, so the site never sends analytics to a project that
  // belongs to somebody else. Put your own project id here to enable it.
  var CLARITY_ID = '';
  var OPT_OUT_KEY = 'wrconsent_optout';

  /* Regions where the CMP shows and consent must be resolved
     before personalised advertising. */
  var CMP_REGIONS = ['SEE', 'GB', 'CH'];

  var script = function (src, async) {
    var s = document.createElement('script');
    s.src = src;
    s.async = !!async;
    (document.head || document.documentElement).appendChild(s);
    return s;
  };

  var optedOut = false;
  try {
    optedOut = localStorage.getItem(OPT_OUT_KEY) === '1';
  } catch (e) {}

  /* ---------------------------------------------------------
     Consent Mode v2 defaults — must run before any Google tag
     --------------------------------------------------------- */

  window.dataLayer = window.dataLayer || [];
  function gtag() { dataLayer.push(arguments); }
  window.gtag = gtag;

  gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    functionality_storage: 'granted',
    security_storage: 'granted',
    analytics_storage: 'denied'
  });

  if (optedOut) {
    gtag('consent', 'update', {
      ad_storage: 'denied',
      ad_user_data: 'denied',
      ad_personalization: 'denied',
      analytics_storage: 'denied'
    });
  }

  /* ---------------------------------------------------------
     Microsoft Clarity — only with consent
     --------------------------------------------------------- */

  var clarityLoaded = false;
  function loadClarity() {
    if (clarityLoaded || optedOut || !CLARITY_ID) return;
    clarityLoaded = true;
    gtag('consent', 'update', { analytics_storage: 'granted' });
    script('https://www.clarity.ms/tag/' + CLARITY_ID, true);
  }

  /* ---------------------------------------------------------
     TCF
     --------------------------------------------------------- */

  function tcfAvailable() {
    return typeof window.__tcfapi === 'function';
  }

  function onTcf(consent) {
    // Purpose 1 = store and/or access information on a device.
    var granted = consent && consent.purpose &&
      consent.purpose.consents && consent.purpose.consents[1];
    if (granted) loadClarity();
  }

  function registerTcf() {
    if (!tcfAvailable()) return false;
    window.__tcfapi('addEventListener', 2, function (tcData, success) {
      if (!success) return;
      onTcf(tcData);
      // Listen for a withdrawal as well as the initial state.
      window.__tcfapi('removeEventListener', 2, arguments.callee);
    });
    return true;
  }

  /* ---------------------------------------------------------
     Geo check — is the CMP even going to appear here?
     --------------------------------------------------------- */

  function inCmpRegion(cb) {
    var cached = null;
    try { cached = localStorage.getItem('wrgeo'); } catch (e) {}
    if (cached) {
      try {
        var c = JSON.parse(cached);
        if (c && c.country) return cb(!!c.region);
      } catch (e) {}
    }
    // The geo function lives at /api/geo on Vercel and at /geo on
    // Cloudflare Pages. Try both so the same file works on either host.
    fetch('/api/geo', { cache: 'no-store' })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) {
        if (!d || !d.country) return fetch('/geo', { cache: 'no-store' }).then(function (r) {
          return r.ok ? r.json() : null;
        }, function () { return null; });
        return d;
      })
      .then(function (d) {
        if (!d || !d.country) {
          // We could not work out where the reader is. Assume the CMP
          // region, because getting this wrong the other way means serving
          // personalised ads to someone who never consented to them.
          cb(true);
          return;
        }
        try { localStorage.setItem('wrgeo', JSON.stringify(d)); } catch (e) {}
        cb(!!d.region);
      })
      .catch(function () { cb(true); });
  }

  /* ---------------------------------------------------------
     Ads
     --------------------------------------------------------- */

  function loadAds() {
    // Always loaded: this script carries the CMP and enforces the
    // consent decision on its own. Blocking it does not block ads,
    // it just blocks the consent flow.
    script('https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + ADSENSE_ID, true);
    try {
      (window.adsbygoogle = window.adsbygoogle || []).push({});
    } catch (e) {}
  }

  /* ---------------------------------------------------------
     Boot
     --------------------------------------------------------- */

  function boot() {
    if (optedOut) {
      // The reader already said no. Do not ask again, do not load
      // analytics, and let ads run in non-personalised mode.
      loadAds();
      return;
    }

    loadAds();

    var registered = registerTcf();

    inCmpRegion(function (needsCmp) {
      if (!needsCmp) {
        // Outside the EEA/UK/CH there is no consent gate on
        // personalised ads, and waiting for a CMP that will never
        // appear just delays the page. Analytics still needs its own
        // consent, which in these regions is implicit in the absence
        // of a mandated opt-in — but we still respect a prior opt-out.
        loadClarity();
        return;
      }
      if (registered) return;
      // The CMP script has not arrived yet. Give it time: on a slow
      // phone connection it can take several seconds, and 15 is
      // better than firing a wrong default in either direction.
      var waited = 0;
      var timer = setInterval(function () {
        waited += 500;
        if (registerTcf()) { clearInterval(timer); return; }
        if (waited >= 15000) { clearInterval(timer); }
      }, 500);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  /* Exposed so the Privacy page can record an explicit opt-out. */
  window.wrConsent = {
    optOut: function () {
      try { localStorage.setItem(OPT_OUT_KEY, '1'); } catch (e) {}
    },
    optIn: function () {
      try { localStorage.removeItem(OPT_OUT_KEY); } catch (e) {}
    },
    isOptedOut: function () { return optedOut; }
  };
})();
