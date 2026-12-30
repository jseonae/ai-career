/* ==========================================================================
   진학 정보 (sub03) 화면 전용 스크립트 — 26-010 AI진로탐색 온라인서비스
   - 불러오는 자리 : body 끝, kr/js/common.js 다음
   ========================================================================== */

/* --------------------------------------------------------------------------
   직업계고 찾기 · 관심 학과 찾기 · 검색어 자동완성 (.school-auto)
   - 글자를 입력하면 열리고, 검색어와 맞는 항목만 남겨 맞는 글자를 강조
   - 위 · 아래 방향키로 이동, Enter로 선택, Esc로 닫기
   - 서버에서는 목록을 검색 결과로 채웁니다(지금은 HTML에 있는 예시 항목 안에서만 찾음)
   -------------------------------------------------------------------------- */
(function () {
  var input = document.getElementById('school-keyword') || document.getElementById('dept-keyword');
  var box = document.getElementById('school-auto');
  if (!input || !box) return;
  var groups = [].slice.call(box.querySelectorAll('.school-auto-group'));
  var items = [].slice.call(box.querySelectorAll('.school-auto-item'));
  var all = box.querySelector('.school-auto-all');
  var word = box.querySelector('.school-auto-word');
  var current = null;

  // 받침에 따라 이 / 가 (한글이 아니면 「이(가)」)
  function josa(text) {
    var code = text.charCodeAt(text.length - 1) - 0xAC00;
    if (code < 0 || code > 11171) return '이(가)';
    return code % 28 ? '이' : '가';
  }
  function setCurrent(el) {
    if (current) current.setAttribute('aria-selected', 'false');
    current = el;
    if (el) {
      el.setAttribute('aria-selected', 'true');
      input.setAttribute('aria-activedescendant', el.id);
    } else {
      input.removeAttribute('aria-activedescendant');
    }
  }
  function toggle(open) {
    box.hidden = !open;
    input.setAttribute('aria-expanded', open ? 'true' : 'false');
    if (!open) setCurrent(null);
  }
  function highlight(el, key) {
    var text = el.textContent;
    var at = text.indexOf(key);
    var mark = document.createElement('mark');
    mark.textContent = key;
    el.textContent = '';
    el.append(text.slice(0, at), mark, text.slice(at + key.length));
  }
  function update() {
    var key = input.value.trim();
    setCurrent(null);
    if (!key) { toggle(false); return; }
    items.forEach(function (a) {
      var name = a.querySelector('.school-auto-name');
      a.hidden = name.textContent.indexOf(key) < 0;
      if (!a.hidden) highlight(name, key);
    });
    groups.forEach(function (g) { g.hidden = !g.querySelector('.school-auto-item:not([hidden])'); });
    word.textContent = '‘' + key + '’' + (input.id === 'school-keyword' ? josa(key) : '');
    toggle(true);
  }

  input.addEventListener('input', update);
  input.addEventListener('focus', update);
  input.addEventListener('keydown', function (e) {
    if (e.isComposing || box.hidden) return;
    if (e.key === 'Escape') {
      e.preventDefault();
      toggle(false);
    } else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      var list = items.filter(function (a) { return !a.hidden; }).concat(all);
      var i = list.indexOf(current);
      e.preventDefault();
      i = e.key === 'ArrowDown' ? i + 1 : (i < 0 ? list.length : i) - 1;
      setCurrent(list[(i + list.length) % list.length]);
      current.scrollIntoView({ block: 'nearest' });
    } else if (e.key === 'Enter' && current) {
      e.preventDefault();
      current.click();
    }
  });
  box.addEventListener('mouseover', function (e) {
    var a = e.target.closest('[role="option"]');
    if (a) setCurrent(a);
  });
  // 항목을 누르는 동안 입력칸 초점을 유지해 목록이 먼저 닫히지 않게 함
  box.addEventListener('mousedown', function (e) { e.preventDefault(); });
  input.addEventListener('blur', function () { toggle(false); });
})();

/* --------------------------------------------------------------------------
   직업계고 찾기 · 학과로 찾기 (.school-dept-panel)
   - 모바일(767 이하)에서는 단추를 검색어 칸 앞으로 옮김 (지역 선택 → 학과로 찾기 → 검색어 → 검색, 키보드 순서도 같게)
   - 단추로 열고 닫음 / 왼쪽 분야를 누르면 그 분야 학과만 보임 / 고른 학과는 아래에 칩으로 표시
   - 「검색 결과 N개교 보기」의 학교 수는 서버 값이라 여기서 바꾸지 않음
   -------------------------------------------------------------------------- */
(function () {
  var panel = document.getElementById('school-dept-panel');
  if (!panel) return;
  var form = panel.closest('form');
  var btn = form.querySelector('.school-dept-toggle');
  var fields = [].slice.call(panel.querySelectorAll('.school-field'));
  var tiles = [].slice.call(panel.querySelectorAll('.school-dept-list > li'));
  var checks = tiles.map(function (li) { return li.querySelector('input'); });
  var titName = panel.querySelector('.school-dept-tit strong');
  var titNum = panel.querySelector('.school-dept-tit em');
  var selNum = panel.querySelector('.school-dept-sel em');
  var chips = panel.querySelector('.school-chip-list');
  var clear = panel.querySelector('.school-dept-clear');
  var submit = panel.querySelector('[type="submit"]');

  var box = btn.parentNode;
  var field = box.querySelector('.school-search-field');
  var mobile = window.matchMedia('(max-width: 767px)');
  function place() {
    if (!field) return;                 // 학교 보기 화면은 자리를 옮기지 않음
    box.insertBefore(btn, mobile.matches ? field : null);
  }
  mobile.addEventListener('change', place);
  place();

  function openPanel(open) {
    panel.hidden = !open;
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.classList.toggle('secondary', open);
    btn.classList.toggle('tertiary', !open);
    form.classList.toggle('is-open', open);
  }
  btn.addEventListener('click', function () { openPanel(panel.hidden); });

  // 학교 보기 화면 : 겹쳐 뜨는 선택창이라 선택 완료 · Esc · 바깥 누르기로 닫음
  var done = panel.querySelector('.school-dept-done');
  if (done) done.addEventListener('click', function () { openPanel(false); btn.focus(); });
  if (panel.hasAttribute('data-popup')) {
    form.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape' || panel.hidden) return;
      openPanel(false);
      btn.focus();
    });
    document.addEventListener('mousedown', function (e) {
      if (!panel.hidden && !panel.contains(e.target) && !btn.contains(e.target)) openPanel(false);
    });
  }

  fields.forEach(function (field) {
    field.addEventListener('click', function () {
      var key = field.getAttribute('data-field');
      fields.forEach(function (f) { f.setAttribute('aria-pressed', f === field ? 'true' : 'false'); });
      tiles.forEach(function (li) { li.hidden = key !== 'all' && li.getAttribute('data-field') !== key; });
      titName.textContent = field.firstElementChild.textContent;
      titNum.textContent = field.lastElementChild.textContent;
      panel.querySelector('.school-dept-list').scrollTop = 0;
    });
  });

  function chip(check) {
    var el = document.createElement('button');
    el.type = 'button';
    el.className = 'school-chip';
    el.innerHTML = '<strong></strong><span class="school-chip-x" aria-hidden="true">×</span><span class="sr-only">선택 해제</span>';
    el.firstChild.textContent = check.value;
    el.addEventListener('click', function () {
      check.checked = false;
      update();
      (chips.querySelector('.school-chip') || fields[0]).focus();
    });
    return el;
  }
  function update() {
    var on = checks.filter(function (c) { return c.checked; });
    chips.textContent = '';
    on.forEach(function (c) { chips.appendChild(chip(c)); });
    selNum.textContent = on.length + '개';
    clear.hidden = !on.length;
    if (submit) submit.disabled = !on.length;
  }
  checks.forEach(function (c) { c.addEventListener('change', update); });
  clear.addEventListener('click', function () {
    checks.forEach(function (c) { c.checked = false; });
    update();
    fields[0].focus();
  });
  update();
})();

/* --------------------------------------------------------------------------
   직업계고 찾기 · 비교함 (.school-compare)
   - 카드의 「+ 비교」를 누르면 담기고 화면 아래에 비교함이 나타남. 한 번 더 누르면 빠짐
   - 최대 3곳 : 다 차면 나머지 카드의 「+ 비교」를 못 누르게 함 / 비교하기는 2곳부터
   - 다른 화면으로 옮겨도 담은 학교를 유지하는 것은 서버(개발)에서 처리
   -------------------------------------------------------------------------- */
(function () {
  var MAX = 3;
  var MIN = 2;
  var bar = document.querySelector('.school-compare');
  if (!bar) return;
  var btns = [].slice.call(document.querySelectorAll('.school-card-compare'));
  var num = bar.querySelector('.school-compare-num em');
  var list = bar.querySelector('.school-compare-list');
  var go = bar.querySelector('.school-compare-go');
  var tmpl = bar.querySelector('.school-compare-tmpl').content;
  var picked = [];                      // 담은 카드의 비교 버튼 (담은 순서)

  function nameOf(btn) {
    var name = btn.getAttribute('data-school') || btn.closest('.school-card, .school-side-item').querySelector('.school-card-name, strong').textContent;
    return name.trim().replace(/고등학교$/, '고');
  }
  // 학교 보기 화면은 같은 학교 버튼이 두 개(학교 이름 아래 · 목록)라 data-school이 같은 첫 버튼으로 묶음
  function first(btn) {
    var key = btn.getAttribute('data-school');
    return key ? btns.filter(function (b) { return b.getAttribute('data-school') === key; })[0] : btn;
  }
  function render() {
    list.textContent = '';
    picked.forEach(function (btn) {
      var li = tmpl.querySelector('.school-compare-item').cloneNode(true);
      var del = li.querySelector('.school-compare-del');
      li.querySelector('.school-compare-name').textContent = nameOf(btn);
      del.querySelector('.sr-only').textContent = nameOf(btn) + ' 빼기';
      del.addEventListener('click', function () {
        var i = picked.indexOf(btn);
        picked.splice(i, 1);
        render();
        var rest = list.querySelectorAll('.school-compare-del');
        (rest[Math.min(i, rest.length - 1)] || btn).focus({ preventScroll: true });
      });
      list.appendChild(li);
    });
    if (picked.length < MAX) {
      var empty = tmpl.querySelector('.school-compare-empty').cloneNode(true);
      empty.querySelector('span').textContent = MAX - picked.length;
      list.appendChild(empty);
    }
    btns.forEach(function (btn) {
      var on = picked.indexOf(first(btn)) > -1;
      var txt = btn.querySelector('.school-card-compare-txt');
      btn.setAttribute('aria-pressed', on ? 'true' : 'false');
      var fill = btn.hasAttribute('data-primary') ? !on : on;      // data-primary : 담기 전이 파란 단추(학교 상세)
      btn.classList.toggle('primary', fill);
      btn.classList.toggle('tertiary', !fill);
      if (btn.hasAttribute('data-primary')) btn.classList.toggle('navy', on);
      txt.textContent = on ? txt.getAttribute('data-on') || '담김' : txt.getAttribute('data-off') || '+ 비교';
      btn.disabled = !on && picked.length >= MAX;
    });
    num.textContent = picked.length;
    go.disabled = picked.length < MIN;
    go.classList.toggle('white', go.disabled);
    bar.hidden = !picked.length;
  }

  btns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var i = picked.indexOf(first(btn));
      if (i > -1) picked.splice(i, 1);
      else if (picked.length < MAX) picked.push(first(btn));
      render();
    });
  });
  go.addEventListener('click', function () {      // data-href : 학교 비교 화면. 담은 학교를 넘기는 것은 서버(개발)에서 처리
    if (go.getAttribute('data-href')) location.href = go.getAttribute('data-href');
  });
  bar.querySelector('.school-compare-clear').addEventListener('click', function () {
    var top = picked[0];
    picked = [];
    render();
    if (top) top.focus({ preventScroll: true });
  });
})();

/* --------------------------------------------------------------------------
   학교 보기 (.school-view)
   - 본문 바로가기 : 누른 항목을 표시(이동은 링크 그대로) / 개설 학과 : 단추로 열고 닫음 / 검색 조건 변경 : 열고 닫음
   - 학과를 접으면 재생 중이던 유튜브 영상을 멈춤
   -------------------------------------------------------------------------- */
(function () {
  var view = document.querySelector('.school-view');
  if (!view) return;
  function toggle(btn) {
    var open = btn.getAttribute('aria-expanded') !== 'true';
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    document.getElementById(btn.getAttribute('aria-controls')).hidden = !open;
    return open;
  }
  view.addEventListener('click', function (e) {
    var tab = e.target.closest('.school-view-tab a');
    var major = e.target.closest('.school-major-btn');
    var more = e.target.closest('.school-side-more');
    if (tab) {
      view.querySelector('.school-view-tab [aria-current]').removeAttribute('aria-current');
      tab.setAttribute('aria-current', 'true');
    } else if (major) {
      var open = toggle(major);
      var frame = document.getElementById(major.getAttribute('aria-controls')).querySelector('iframe');
      if (!open && frame) frame.src = frame.src;      // 다시 불러와 멈춤
      var icon = major.querySelector('.svg-icon');
      icon.classList.toggle('ico-ph-minus', open);
      icon.classList.toggle('ico-btn-more', !open);
    } else if (more) {
      toggle(more);
    }
  });
})();

/* --------------------------------------------------------------------------
   학교 상세 (.school-detail)
   - 본문 바로가기 : 보고 있는 구역의 탭을 표시 / 대표 사진 : 스크롤에 맞춰 천천히 움직임 / 시설 탐방 : 분류별로 보기
   -------------------------------------------------------------------------- */
(function () {
  var detail = document.querySelector('.school-detail');
  if (!detail) return;
  var nav = detail.querySelector('.school-detail-tab');
  var tabs = [].slice.call(nav.querySelectorAll('a'));
  var secs = tabs.map(function (tab) { return document.querySelector(tab.getAttribute('href')); });
  var visual = detail.querySelector('.school-detail-visual');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)');
  var current = 0;
  var wait = false;

  function mark(i) {
    if (i === current) return;
    current = i;
    tabs.forEach(function (tab, n) {
      tab.classList.toggle('is-active', n === i);
      if (n === i) tab.setAttribute('aria-current', 'true');
      else tab.removeAttribute('aria-current');
    });
    // 좁은 화면 : 표시된 탭이 보이게 탭 줄만 옆으로 옮김
    var item = tabs[i].getBoundingClientRect();
    var box = nav.getBoundingClientRect();
    nav.scrollLeft += item.left + item.width / 2 - (box.left + box.width / 2);
  }
  function update() {
    wait = false;
    var line = window.innerHeight / 3;
    var i = 0;
    secs.forEach(function (sec, n) { if (sec.getBoundingClientRect().top <= line) i = n; });
    mark(i);
    nav.classList.toggle('is-stuck', nav.getBoundingClientRect().top <= 10);
    if (!still.matches) {
      var r = visual.getBoundingClientRect();
      var move = (window.innerHeight - r.top) / (window.innerHeight + r.height);
      visual.style.setProperty('--school-detail-move', 1 - Math.min(1, Math.max(0, move)));
    }
  }
  function request() {
    if (wait) return;
    wait = true;
    window.requestAnimationFrame(update);
  }
  window.addEventListener('scroll', request, { passive: true });
  window.addEventListener('resize', request);
  update();

  var filters = [].slice.call(detail.querySelectorAll('.school-detail-filter button'));
  filters.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var type = btn.getAttribute('data-filter');
      filters.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
      detail.querySelectorAll('.school-detail-tour li').forEach(function (li) {
        li.hidden = !!type && li.getAttribute('data-type') !== type;
      });
    });
  });
})();

/* --------------------------------------------------------------------------
   관심 학과 찾기 · 입력 지우기 / 보기 전환 (카드형 · 목록형 · 이름순)
   -------------------------------------------------------------------------- */
(function () {
  var input = document.getElementById('dept-keyword');
  var clear = document.querySelector('button.dept-search-clear');
  if (input && clear) {
    var sync = function () { clear.hidden = !input.value; };
    input.addEventListener('input', sync);
    clear.addEventListener('click', function () {
      input.value = '';
      input.dispatchEvent(new Event('input'));
      input.focus();
    });
    sync();
  }

  var result = document.querySelector('.dept-result');
  if (!result) return;
  var btns = [].slice.call(result.querySelectorAll('.dept-switch button'));
  btns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      result.setAttribute('data-view', btn.getAttribute('data-view'));
      btns.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
    });
  });
})();

/* --------------------------------------------------------------------------
   학과 상세 · 왼쪽 요약 고정 위치
   - 요약이 화면보다 길면 아래쪽 버튼까지 다 보인 다음에 고정
   -------------------------------------------------------------------------- */
(function () {
  var sum = document.querySelector('.dept-view-sum');
  if (!sum) return;
  function update() {
    sum.style.setProperty('--dept-view-top', Math.min(0, window.innerHeight - sum.offsetHeight) + 'px');
  }
  window.addEventListener('resize', update);
  window.addEventListener('load', update);
  update();
})();

/* --------------------------------------------------------------------------
   학교 비교 (.school-vs)
   - 학교 사진의 X를 누르면 그 학교 열을 뺌. 모두 빼면 표 대신 안내를 보여 줌
   - 아래로 스크롤하면 「비교 항목 + 학교 이름」 줄(.school-vs-bar)이 위에 붙음
   - 뺀 학교를 비교함에서도 지우는 것은 서버(개발)에서 처리
   -------------------------------------------------------------------------- */
(function () {
  var box = document.querySelector('.school-vs');
  if (!box) return;
  var table = box.querySelector('.school-vs-table');
  var empty = box.querySelector('.school-vs-empty');
  var num = document.querySelector('.school-vs-num');
  var scroll = box.querySelector('.school-vs-scroll');

  // 위에 붙는 학교 이름 줄. 표에 있는 내용을 다시 보여 주는 것이라 화면 낭독기 · 키보드에서는 뺌
  var bar = document.createElement('div');
  bar.className = 'school-vs-bar';
  bar.hidden = true;
  bar.setAttribute('aria-hidden', 'true');
  bar.innerHTML = '<div class="school-vs-bar-inner"><div class="school-vs-bar-row"></div></div>';
  box.insertBefore(bar, scroll);
  var barRow = bar.querySelector('.school-vs-bar-row');

  function barBuild() {
    barRow.textContent = '';
    [].forEach.call(table.tHead.rows[0].cells, function (th) {
      var name = th.querySelector('.school-vs-name');
      var cell = document.createElement(name ? 'a' : 'span');
      cell.textContent = (name || th).textContent.trim();
      if (name) {
        cell.href = name.href;
        cell.tabIndex = -1;
      }
      cell.style.width = th.getBoundingClientRect().width + 'px';
      barRow.appendChild(cell);
    });
    barMove();
  }
  function barMove() {
    var name = table.querySelector('.school-vs-name');
    bar.hidden = !name || name.getBoundingClientRect().top > 16 || table.getBoundingClientRect().bottom < 120;
    var x = scroll.scrollLeft;
    barRow.style.transform = 'translateX(' + -x + 'px)';
    if (barRow.firstChild) barRow.firstChild.style.transform = 'translateX(' + x + 'px)';     // 항목 칸은 왼쪽에 고정
  }
  window.addEventListener('scroll', barMove, { passive: true });
  scroll.addEventListener('scroll', barMove, { passive: true });
  window.addEventListener('resize', barBuild);
  window.addEventListener('load', barBuild);
  barBuild();

  table.addEventListener('click', function (e) {
    var del = e.target.closest('.school-vs-del');
    if (!del) return;
    var idx = del.closest('th').cellIndex;
    [].forEach.call(table.rows, function (row) {
      if (row.cells.length > 1) row.deleteCell(idx);
    });
    var left = table.tHead.rows[0].cells.length - 1;
    [].forEach.call(table.querySelectorAll('.school-vs-group'), function (th) { th.colSpan = left + 1; });
    table.style.setProperty('--school-vs-num', left);
    num.textContent = left + '곳';
    barBuild();
    if (left) {
      table.querySelectorAll('.school-vs-del')[Math.min(idx, left) - 1].focus();
      return;
    }
    [].forEach.call(box.querySelectorAll('.school-vs-scroll, .school-vs-note'), function (el) { el.hidden = true; });
    empty.hidden = false;
    empty.querySelector('a').focus();
  });
})();

/* --------------------------------------------------------------------------
   사진 확대보기 (.photo-zoom)
   - 같은 목록(ul)의 사진끼리 이전 · 다음으로 넘김. 시설 분류로 걸러져 안 보이는 사진은 빼고 넘김
   - 닫기 : X, 바깥 어두운 곳, Esc / 넘기기 : 좌우 버튼, 방향키, 모바일은 옆으로 밀기
   - 큰 사진이 따로 있으면 img의 data-full 주소를 보여 줌
   -------------------------------------------------------------------------- */
(function () {
  if (!document.querySelector('.photo-zoom')) return;
  var view = document.createElement('dialog');
  view.className = 'photo-view';
  view.setAttribute('aria-label', '사진 크게 보기');
  view.innerHTML =
    '<p class="photo-view-num" aria-hidden="true"></p>' +
    '<div class="photo-view-stage"><img alt="" draggable="false"></div>' +
    '<p class="photo-view-txt" aria-live="polite"></p>' +
    '<button type="button" class="photo-view-btn photo-view-prev"><i class="svg-icon ico-arrow-left" aria-hidden="true"></i><span class="sr-only">이전 사진</span></button>' +
    '<button type="button" class="photo-view-btn photo-view-next"><i class="svg-icon ico-arrow-right" aria-hidden="true"></i><span class="sr-only">다음 사진</span></button>' +
    '<button type="button" class="photo-view-btn photo-view-close"><i class="svg-icon ico-close" aria-hidden="true"></i><span class="sr-only">닫기</span></button>';
  document.body.appendChild(view);
  var img = view.querySelector('img');
  var prev = view.querySelector('.photo-view-prev');
  var next = view.querySelector('.photo-view-next');
  var close = view.querySelector('.photo-view-close');
  var items = [];
  var now = 0;
  var startX = null;
  var startY = 0;

  function show(i) {
    now = (i + items.length) % items.length;
    var photo = items[now].querySelector('img');
    var name = items[now].closest('li').querySelector('p').textContent.trim();
    img.src = photo.getAttribute('data-full') || photo.src;
    img.alt = name;
    view.querySelector('.photo-view-num').textContent = (now + 1) + ' / ' + items.length;
    view.querySelector('.photo-view-txt').innerHTML = '<span class="sr-only">' + items.length + '장 중 ' + (now + 1) + '번째 </span>';
    view.querySelector('.photo-view-txt').appendChild(document.createTextNode(name));
  }

  document.addEventListener('click', function (e) {
    var btn = e.target.closest('.photo-zoom');
    if (!btn) return;
    items = [].filter.call(btn.closest('ul').querySelectorAll('.photo-zoom'), function (b) { return !b.closest('li').hidden; });
    prev.hidden = next.hidden = items.length < 2;
    show(items.indexOf(btn));
    document.body.style.paddingRight = (window.innerWidth - document.documentElement.clientWidth) + 'px';   // 스크롤 막대가 사라져도 뒤 화면이 밀리지 않게
    view.showModal();
    close.focus();
  });
  view.addEventListener('close', function () { document.body.style.paddingRight = ''; });
  close.addEventListener('click', function () { view.close(); });
  prev.addEventListener('click', function () { show(now - 1); });
  next.addEventListener('click', function () { show(now + 1); });
  view.addEventListener('keydown', function (e) {
    if (items.length < 2) return;
    if (e.key === 'ArrowLeft') show(now - 1);
    else if (e.key === 'ArrowRight') show(now + 1);
  });
  view.addEventListener('touchstart', function (e) {
    startX = e.touches.length === 1 ? e.touches[0].clientX : null;      // 두 손가락 확대는 넘기기로 보지 않음
    startY = e.touches[0].clientY;
  }, { passive: true });
  view.addEventListener('touchend', function (e) {
    if (startX === null || items.length < 2) return;
    var x = e.changedTouches[0].clientX - startX;
    var y = e.changedTouches[0].clientY - startY;
    startX = null;
    if (Math.abs(x) > 50 && Math.abs(x) > Math.abs(y)) show(now + (x < 0 ? 1 : -1));
  });
  // 사진은 자리보다 작게 맞춰 그려질 수 있어, 실제 그려진 넓이 밖을 누르면 바깥으로 봄
  view.addEventListener('click', function (e) {
    if (e.target.closest('button')) return;
    if (e.target === img && img.naturalWidth) {
      var box = img.getBoundingClientRect();
      var k = Math.min(box.width / img.naturalWidth, box.height / img.naturalHeight);
      if (Math.abs(e.clientX - box.left - box.width / 2) <= img.naturalWidth * k / 2 &&
          Math.abs(e.clientY - box.top - box.height / 2) <= img.naturalHeight * k / 2) return;
    }
    view.close();
  });
})();
