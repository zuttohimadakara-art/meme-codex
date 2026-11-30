/* ============================================================
   Moba Meta — frontend
   ------------------------------------------------------------
   Progressive enhancement over server-rendered HTML.

   The tier table arrives complete: every champion, on every lane,
   in every bracket, already in the page as a <tr> with its
   filters in data-attributes. The client hides and shows those
   rows. No second copy of the data is ever downloaded, and the
   page is usable the moment the HTML lands.

   The filter chips are real links to real landing pages
   (/rank/1/, /lane/mid/, /tier/S/), so the site works with
   JavaScript disabled and every filter has its own indexable URL.
   ============================================================ */

(function () {
  'use strict';

  var state = { rank: '1', lane: 'all', tier: 'all', q: '' };

  var $ = function (sel, root) { return (root || document).querySelector(sel); };
  var $$ = function (sel, root) {
    return Array.prototype.slice.call((root || document).querySelectorAll(sel));
  };

  var body = $('#tierBody');
  var rows = body ? $$('tr', body) : [];

  /* ---------------------------------------------------------
     Filtering
     --------------------------------------------------------- */

  function matches(row) {
    if (state.rank !== 'all' && row.getAttribute('data-rank') !== state.rank) return false;
    if (state.lane !== 'all' && row.getAttribute('data-lane') !== state.lane) return false;
    if (state.tier !== 'all' && row.getAttribute('data-tier') !== state.tier) return false;
    if (state.q) {
      var hay = (row.getAttribute('data-name') || '') + ' ' +
                (row.getAttribute('data-name-zh') || '') + ' ' +
                (row.getAttribute('data-roles') || '');
      if (hay.indexOf(state.q) === -1) return false;
    }
    return true;
  }

  function applyFilters() {
    var shown = 0;
    for (var i = 0; i < rows.length; i++) {
      var ok = matches(rows[i]);
      rows[i].hidden = !ok;
      if (ok) shown++;
    }
    var empty = $('#emptyState');
    if (empty) empty.hidden = shown > 0;
    var rc = $('#resultCount');
    if (rc) rc.textContent = String(shown);
    var tc = $('#totalCount');
    if (tc) tc.textContent = String(rows.length);
  }

  function setFilter(kind, value, push) {
    state[kind] = value;
    syncChips();
    applyFilters();
    syncUrl(push);
  }

  function syncChips() {
    $$('.filter-group').forEach(function (group) {
      var kind = group.getAttribute('data-filter');
      $$('.chip', group).forEach(function (chip) {
        chip.classList.toggle('active', chip.getAttribute('data-value') === state[kind]);
      });
    });
  }

  /* ---------------------------------------------------------
     URL <-> state
     --------------------------------------------------------- */

  function readUrl() {
    var q = new URLSearchParams(location.search);
    state.q = (q.get('q') || '').trim().toLowerCase();
    state.rank = q.get('rank') || '1';
    state.lane = q.get('lane') || 'all';
    state.tier = q.get('tier') || 'all';
  }

  function syncUrl(push) {
    var q = new URLSearchParams();
    if (state.q) q.set('q', state.q);
    if (state.rank !== '1') q.set('rank', state.rank);
    if (state.lane !== 'all') q.set('lane', state.lane);
    if (state.tier !== 'all') q.set('tier', state.tier);
    var s = q.toString();
    try {
      history[push === false ? 'replaceState' : 'pushState'](
        { rank: state.rank, lane: state.lane, tier: state.tier, q: state.q },
        '', s ? '/?' + s : '/');
    } catch (e) { /* history unavailable — filters still work, the link is stale */ }
  }

  /* ---------------------------------------------------------
     Controls
     --------------------------------------------------------- */

  function bindControls() {
    $$('.filter-group').forEach(function (group) {
      var kind = group.getAttribute('data-filter');
      group.addEventListener('click', function (e) {
        var chip = e.target.closest ? e.target.closest('.chip') : null;
        if (!chip) return;
        e.preventDefault();
        setFilter(kind, chip.getAttribute('data-value') || 'all', true);
        var g = document.getElementById('grid');
        if (g && kind !== 'rank') g.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    });

    var search = $('#searchInput');
    if (search) {
      search.value = state.q;
      var run = function () {
        state.q = search.value.trim().toLowerCase();
        applyFilters();
        syncUrl(true);
      };
      search.addEventListener('input', debounce(run, 160));
      search.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { e.preventDefault(); run(); }
      });
    }

    document.addEventListener('keydown', function (e) {
      if (e.key === '/' && document.activeElement !== search) {
        e.preventDefault();
        if (search) search.focus();
      } else if (e.key === 'Escape' && document.activeElement === search) {
        search.value = '';
        state.q = '';
        applyFilters();
        syncUrl(true);
      }
    });

    window.addEventListener('popstate', function () {
      readUrl();
      syncChips();
      applyFilters();
      if (search) search.value = state.q;
    });
  }

  function debounce(fn, ms) {
    var t = null;
    return function () {
      var args = arguments, self = this;
      clearTimeout(t);
      t = setTimeout(function () { fn.apply(self, args); }, ms);
    };
  }

  /* ---------------------------------------------------------
     Share / install / alerts
     --------------------------------------------------------- */

  function bindShare() {
    var btn = $('#share-btn');
    if (!btn) return;
    btn.addEventListener('click', function () {
      var data = {
        title: document.title,
        text: document.title,
        url: location.href
      };
      if (navigator.share) {
        navigator.share(data).catch(function () {});
      } else if (navigator.clipboard) {
        navigator.clipboard.writeText(location.href).then(function () {
          flash(btn, 'Copied');
        }, function () {});
      }
    });
  }

  function flash(el, label) {
    var old = el.getAttribute('data-label') || el.textContent;
    el.setAttribute('data-label', label);
    el.classList.add('copied');
    setTimeout(function () {
      el.setAttribute('data-label', old);
      el.classList.remove('copied');
    }, 1800);
  }

  function bindInstall() {
    var btn = $('#install-btn');
    if (!btn) return;
    var deferred = null;
    window.addEventListener('beforeinstallprompt', function (e) {
      e.preventDefault();
      deferred = e;
      btn.hidden = false;
    });
    btn.addEventListener('click', function () {
      if (!deferred) return;
      deferred.prompt();
      deferred.userChoice.then(function () { btn.hidden = true; deferred = null; });
    });
    window.addEventListener('appinstalled', function () { btn.hidden = true; });
  }

  function bindAlerts() {
    var btn = $('#notify-btn');
    if (!btn) return;
    btn.addEventListener('click', function () {
      if (!('Notification' in window)) {
        flash(btn, 'Not supported');
        return;
      }
      if (Notification.permission === 'granted') {
        flash(btn, 'Alerts on');
        return;
      }
      if (Notification.permission === 'denied') {
        flash(btn, 'Blocked');
        return;
      }
      Notification.requestPermission().then(function (perm) {
        if (perm === 'granted') {
          registerServiceWorker();
          flash(btn, 'Alerts on');
        } else {
          flash(btn, 'Declined');
        }
      });
    });
  }

  function registerServiceWorker() {
    if (!('serviceWorker' in navigator)) return;
    navigator.serviceWorker.register('/sw.js').catch(function () {});
  }

  /* ---------------------------------------------------------
     Boot
     --------------------------------------------------------- */

  function boot() {
    readUrl();
    bindControls();
    bindShare();
    bindInstall();
    bindAlerts();
    applyFilters();
    syncChips();

    if ('serviceWorker' in navigator) {
      window.addEventListener('load', function () {
        navigator.serviceWorker.register('/sw.js').catch(function () {});
      });
    }

    // The data pill is filled from the built stats so it can never drift.
    var ddate = $('#ddate');
    if (ddate && !ddate.textContent.trim()) ddate.textContent = '';
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  window.MobaMeta = { state: state, rerender: applyFilters };
})();
