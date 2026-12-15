/* 지각·병가 완벽 사유 연구소 — 화면 동작 */
(function () {
  'use strict';

  var D = window.REASON_LAB_DATA;
  var KEY = 'ap_reason_lab_v1';
  var AUD = [
    { id: 'boss', label: '직장 상사', name: '팀장님', hint: '보고·결재용 · ~습니다 체' },
    { id: 'peer', label: '동료·선배', name: '선배님', hint: '같은 팀 · 편한 존댓말' },
    { id: 'prof', label: '교수님·조교', name: '교수님', hint: '메일·공지용 · 격식체' },
    { id: 'friend', label: '친구·모임', name: '이름', hint: '단톡방 · 반말' }
  ];
  var state = {
    cat: 'all',
    verify: 'all',
    q: '',
    favOnly: false,
    favs: {},
    prefs: { names: {}, min: '10' },
    aud: 'boss',
    current: null
  };

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function catOf(id) {
    for (var i = 0; i < D.categories.length; i++) if (D.categories[i].id === id) return D.categories[i];
    return { id: id, label: id, emoji: '•', desc: '' };
  }
  function itemOf(id) {
    for (var i = 0; i < D.items.length; i++) if (D.items[i].id === id) return D.items[i];
    return null;
  }

  /* ---------- 저장 ---------- */
  function load() {
    try {
      var raw = localStorage.getItem(KEY);
      if (!raw) return;
      var o = JSON.parse(raw);
      if (o && typeof o === 'object') {
        if (o.favs && typeof o.favs === 'object') state.favs = o.favs;
        if (o.prefs && typeof o.prefs === 'object') {
          state.prefs.names = o.prefs.names || {};
          state.prefs.min = String(o.prefs.min || '10');
        }
      }
    } catch (e) {}
  }
  function save() {
    try {
      localStorage.setItem(KEY, JSON.stringify({ favs: state.favs, prefs: state.prefs }));
    } catch (e) {}
  }

  function toast(msg) {
    var t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('on');
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { t.classList.remove('on'); }, 1900);
  }

  /* ---------- 필터 ---------- */
  function matches(it) {
    if (state.cat !== 'all' && it.cat !== state.cat) return false;
    if (state.favOnly && !state.favs[it.id]) return false;
    if (state.verify === 'none' && it.verify !== 'none') return false;
    if (state.verify === 'proof' && it.verify === 'none') return false;
    var q = state.q.trim().toLowerCase();
    if (!q) return true;
    var hay = [it.title, it.sum, it.story, it.proof, it.tip, catOf(it.cat).label]
      .concat(it.q.map(function (p) { return p[0] + ' ' + p[1]; }))
      .concat([it.m.boss, it.m.peer, it.m.prof, it.m.friend])
      .join(' ').toLowerCase();
    return q.split(/\s+/).every(function (w) { return hay.indexOf(w) !== -1; });
  }

  function listItems() { return D.items.filter(matches); }

  /* ---------- 목록 ---------- */
  function renderChips() {
    var box = $('#catChips');
    var html = '<button type="button" class="chip on" data-cat="all">전체 <b>' + D.items.length + '</b></button>';
    D.categories.forEach(function (c) {
      var n = D.items.filter(function (i) { return i.cat === c.id; }).length;
      html += '<button type="button" class="chip" data-cat="' + c.id + '"><span aria-hidden="true">' + c.emoji + '</span> ' + esc(c.label) + ' <b>' + n + '</b></button>';
    });
    box.innerHTML = html;
  }

  function levelDots(n) {
    var out = '';
    for (var i = 1; i <= 3; i++) out += '<i class="' + (i <= n ? 'on' : '') + '"></i>';
    return '<span class="lv" title="난이도 ' + n + '/3" aria-label="난이도 ' + n + '">' + out + '</span>';
  }

  function renderList() {
    var items = listItems();
    var box = $('#list');
    $('#resultCount').textContent = items.length + '개 사유';
    if (!items.length) {
      box.innerHTML = '<div class="empty"><p>조건에 맞는 사유가 없습니다.</p><button type="button" class="ghost-btn" id="resetFilters">필터 초기화</button></div>';
      var rf = $('#resetFilters');
      if (rf) rf.addEventListener('click', resetFilters);
      return;
    }
    box.innerHTML = items.map(function (it) {
      var c = catOf(it.cat);
      var fav = !!state.favs[it.id];
      return '<button type="button" class="card item" data-id="' + it.id + '">' +
        '<span class="item-top">' +
          '<span class="tag tag-cat">' + c.emoji + ' ' + esc(c.label) + '</span>' +
          '<span class="tag tag-v v-' + it.verify + '">' + esc(D.verify[it.verify]) + '</span>' +
          levelDots(it.level) +
        '</span>' +
        '<span class="item-title">' + esc(it.title) + (fav ? ' <span class="star-on" aria-label="즐겨찾기">★</span>' : '') + '</span>' +
        '<span class="item-sum">' + esc(it.sum) + '</span>' +
        '</button>';
    }).join('');
  }

  function resetFilters() {
    state.cat = 'all'; state.verify = 'all'; state.q = ''; state.favOnly = false;
    $('#q').value = '';
    syncFilters();
    renderList();
  }

  function syncFilters() {
    $$('#catChips .chip').forEach(function (b) { b.classList.toggle('on', b.dataset.cat === state.cat); });
    $$('#verifySeg button').forEach(function (b) { b.classList.toggle('on', b.dataset.v === state.verify); });
    $('#favFilter').classList.toggle('on', state.favOnly);
    $('#qClear').hidden = !state.q;
  }

  /* ---------- 상세 ---------- */
  function nameNow() {
    return state.prefs.names[state.aud] || '';
  }
  function fillTokens(text, name, min) {
    var nm = (name || '').trim() || (AUD.filter(function (a) { return a.id === state.aud; })[0] || AUD[0]).name;
    var m = (min || '').toString().replace(/[^0-9]/g, '') || '10';
    return String(text).replace(/\{name\}/g, nm).replace(/\{min\}/g, m);
  }
  function refreshTemplates() {
    Array.prototype.forEach.call(document.querySelectorAll('#detailBody [data-tpl]'), function (el) {
      el.textContent = fillTokens(el.getAttribute('data-tpl'), nameNow(), state.prefs.min);
    });
  }

  function messageFor(it, aud, name, min) {
    var tpl = it.m[aud] || '';
    var nm = (name || '').trim();
    if (!nm) {
      for (var i = 0; i < AUD.length; i++) if (AUD[i].id === aud) nm = AUD[i].name;
    }
    var m = (min || '').toString().replace(/[^0-9]/g, '');
    if (!m) m = '10';
    return tpl.replace(/\{name\}/g, nm).replace(/\{min\}/g, m);
  }

  function renderDetail() {
    var it = state.current;
    if (!it) return;
    var c = catOf(it.cat);
    var fav = !!state.favs[it.id];
    var qHtml = it.q.map(function (p) {
      return '<div class="qa"><p class="qa-q">Q. ' + esc(fillTokens(p[0], nameNow(), state.prefs.min)) + '</p>' +
        '<p class="qa-a" data-tpl="' + esc(p[1]) + '">' + esc(fillTokens(p[1], nameNow(), state.prefs.min)) + '</p></div>';
    }).join('');

    $('#detailBody').innerHTML =
      '<div class="d-head">' +
        '<span class="tag tag-cat">' + c.emoji + ' ' + esc(c.label) + '</span>' +
        '<span class="tag tag-v v-' + it.verify + '">' + esc(D.verify[it.verify]) + '</span>' +
        levelDots(it.level) +
        '<button type="button" class="fav-btn' + (fav ? ' on' : '') + '" id="favToggle" aria-pressed="' + fav + '">' + (fav ? '★ 즐겨찾기됨' : '☆ 즐겨찾기') + '</button>' +
      '</div>' +
      '<h2 class="d-title">' + esc(it.title) + '</h2>' +
      '<p class="d-sum">' + esc(it.sum) + '</p>' +

      '<section class="card block">' +
        '<p class="block-title">이렇게 말합니다</p>' +
        '<p class="story">' + esc(it.story) + '</p>' +
      '</section>' +

      '<section class="card block">' +
        '<p class="block-title">꼬리 질문 방어</p>' +
        qHtml +
      '</section>' +

      '<section class="card block">' +
        '<p class="block-title">증빙·근거</p>' +
        '<p class="body-p">' + esc(it.proof) + '</p>' +
        '<p class="body-p tip-p"><b>주의</b> ' + esc(it.tip) + '</p>' +
      '</section>' +

      '<section class="card block msg-block">' +
        '<p class="block-title">대상별 복붙 메시지</p>' +
        '<div class="seg aud-seg" id="audSeg">' + AUD.map(function (a) {
          return '<button type="button" data-aud="' + a.id + '"' + (state.aud === a.id ? ' class="on"' : '') + '>' + a.label + '</button>';
        }).join('') + '</div>' +
        '<div class="grid2">' +
          '<label class="field"><span>상대 호칭</span><input id="fName" type="text" maxlength="12" value="' + esc(state.prefs.names[state.aud] || '') + '" placeholder="' + esc(AUD.filter(function (a) { return a.id === state.aud; })[0].name) + '"></label>' +
          '<label class="field"><span>지연 시간(분)</span><input id="fMin" type="text" inputmode="numeric" maxlength="3" value="' + esc(state.prefs.min) + '" placeholder="10"></label>' +
        '</div>' +
        '<p class="aud-hint" id="audHint">' + esc(AUD.filter(function (a) { return a.id === state.aud; })[0].hint) + '</p>' +
        '<pre class="preview" id="preview"></pre>' +
        '<button type="button" class="big-btn" id="copyBtn">메시지 복사</button>' +
        '<p class="note">[과목명]·[학번 이름]은 내 정보로 바꿔 쓰세요. 호칭과 시간을 고치면 메시지가 바로 바뀝니다.</p>' +
      '</section>';

    updatePreview();
    bindDetail(it);
  }

  function updatePreview() {
    var pre = $('#preview');
    if (!pre || !state.current) return;
    var name = $('#fName') ? $('#fName').value : state.prefs.names[state.aud];
    var min = $('#fMin') ? $('#fMin').value : state.prefs.min;
    pre.textContent = messageFor(state.current, state.aud, name, min);
    refreshTemplates();
  }

  function bindDetail(it) {
    $$('#audSeg button').forEach(function (b) {
      b.addEventListener('click', function () {
        state.aud = b.dataset.aud;
        $$('#audSeg button').forEach(function (x) { x.classList.toggle('on', x === b); });
        var a = AUD.filter(function (x) { return x.id === state.aud; })[0];
        $('#audHint').textContent = a.hint;
        var f = $('#fName');
        f.value = state.prefs.names[state.aud] || '';
        f.placeholder = a.name;
        updatePreview();
        savePrefs();
      });
    });
    $('#fName').addEventListener('input', function () {
      state.prefs.names[state.aud] = this.value;
      updatePreview();
      savePrefs();
    });
    $('#fMin').addEventListener('input', function () {
      this.value = this.value.replace(/[^0-9]/g, '').slice(0, 3);
      state.prefs.min = this.value;
      updatePreview();
      savePrefs();
    });
    $('#copyBtn').addEventListener('click', function () {
      var text = $('#preview').textContent;
      copyText(text).then(function () { toast('메시지를 복사했습니다'); },
        function () { toast('복사가 안 되면 길게 눌러 선택해 주세요'); });
    });
    $('#favToggle').addEventListener('click', function () {
      if (state.favs[it.id]) { delete state.favs[it.id]; } else { state.favs[it.id] = 1; }
      save();
      renderDetail();
      renderList();
    });
  }

  function savePrefs() {
    state.prefs.min = $('#fMin') ? $('#fMin').value : state.prefs.min;
    save();
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).catch(function () { return fallbackCopy(text); });
    }
    return fallbackCopy(text);
  }
  function fallbackCopy(text) {
    return new Promise(function (res, rej) {
      try {
        var ta = document.createElement('textarea');
        ta.value = text;
        ta.setAttribute('readonly', '');
        ta.style.position = 'fixed';
        ta.style.opacity = '0';
        document.body.appendChild(ta);
        ta.select();
        ta.setSelectionRange(0, ta.value.length);
        var ok = document.execCommand('copy');
        document.body.removeChild(ta);
        ok ? res() : rej(new Error('copy failed'));
      } catch (e) { rej(e); }
    });
  }

  /* ---------- 화면 전환 ---------- */
  function openItem(id, push) {
    var it = itemOf(id);
    if (!it) return;
    state.current = it;
    renderDetail();
    $('#listScreen').hidden = true;
    $('#detailScreen').hidden = false;
    window.scrollTo(0, 0);
    document.title = it.title + ' — 지각·병가 완벽 사유 연구소';
    if (push !== false && location.hash !== '#r=' + id) {
      location.hash = 'r=' + id;
    }
  }
  function closeItem() {
    state.current = null;
    $('#detailScreen').hidden = true;
    $('#listScreen').hidden = false;
    document.title = '지각·병가 완벽 사유 연구소 — 상황별 현실 사유 71개 & 복붙 메시지';
    if (location.hash) {
      history.replaceState(null, '', location.pathname + location.search);
    }
    window.scrollTo(0, 0);
  }

  function randomPick() {
    var pool = listItems();
    if (!pool.length) pool = D.items.slice();
    var pick = pool[Math.floor(Math.random() * pool.length)];
    if (pool.length > 1 && state.current && pick.id === state.current.id) {
      pick = pool[(pool.indexOf(pick) + 1) % pool.length];
    }
    openItem(pick.id);
  }

  function handleHash() {
    var m = /^#r=(.+)$/.exec(location.hash || '');
    if (m) {
      var it = itemOf(decodeURIComponent(m[1]));
      if (it) { openItem(it.id, false); return; }
    }
    if (!$('#detailScreen').hidden) closeItem();
  }

  /* ---------- 광고: 실제로 채워진 슬롯만 표시(빈칸 방지) ---------- */
  function collapseAds(final) {
    var noScript = typeof window.adsbygoogle === 'undefined';
    Array.prototype.forEach.call(document.querySelectorAll('.ad'), function (ad) {
      var ins = ad.querySelector('ins.adsbygoogle');
      if (!ins) { ad.classList.remove('filled'); return; }
      var status = ins.getAttribute('data-ad-status');
      var h = ins.getBoundingClientRect().height;
      if (status === 'filled' && h >= 8) { ad.classList.add('filled'); return; }
      if (status === 'unfilled') { ad.classList.remove('filled'); return; }
      if (!status && (final || noScript)) ad.classList.remove('filled');
    });
  }

  /* ---------- 시작 ---------- */
  function init() {
    load();
    renderChips();
    renderList();
    syncFilters();

    $('#catChips').addEventListener('click', function (e) {
      var b = e.target.closest('.chip');
      if (!b) return;
      state.cat = b.dataset.cat;
      syncFilters();
      renderList();
    });
    $('#verifySeg').addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b) return;
      state.verify = b.dataset.v;
      syncFilters();
      renderList();
    });
    $('#list').addEventListener('click', function (e) {
      var b = e.target.closest('.item');
      if (b) openItem(b.dataset.id);
    });
    var qel = $('#q');
    var qt;
    qel.addEventListener('input', function () {
      state.q = qel.value;
      syncFilters();
      clearTimeout(qt);
      qt = setTimeout(renderList, 90);
    });
    $('#qClear').addEventListener('click', function () {
      qel.value = ''; state.q = ''; syncFilters(); renderList(); qel.focus();
    });
    $('#favFilter').addEventListener('click', function () {
      state.favOnly = !state.favOnly;
      syncFilters();
      renderList();
    });
    $('#randomBtn').addEventListener('click', randomPick);
    $('#detailBack').addEventListener('click', function () { closeItem(); });
    $('#randomAgain').addEventListener('click', randomPick);
    window.addEventListener('hashchange', handleHash);
    handleHash();

    setTimeout(collapseAds, 2500);
    setTimeout(function () { collapseAds(true); }, 6000);
    if (window.MutationObserver) {
      var mo = new MutationObserver(function () { collapseAds(); });
      Array.prototype.forEach.call(document.querySelectorAll('.ad'), function (ad) {
        mo.observe(ad, { childList: true, subtree: true, attributes: true });
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }

  window.ReasonLab = {
    state: state, openItem: openItem, listItems: listItems, messageFor: messageFor
  };
})();
