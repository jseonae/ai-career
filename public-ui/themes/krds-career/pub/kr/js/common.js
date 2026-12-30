/* ==========================================================================
   프로젝트 공통 스크립트 (모든 화면)
   - 불러오는 자리 : body 끝, krds-base.js 다음
   ========================================================================== */

/* --------------------------------------------------------------------------
   이벤트 바로가기 (.cm-event-link) — Figma 프로젝트 컴포넌트 「이벤트버튼 롤링」
   - 2.5초마다 다음 버튼으로 위로 바뀜(0.4초). 마지막 다음에는 첫 버튼이 다시 아래에서 올라옴
   - 마우스를 올리거나 키보드 초점이 들어오면 멈추고 두 버튼을 나란히 펼침
   - 움직임 줄이기 설정에서는 롤링하지 않음
   - 견본용 속성 : data-roll="off"(롤링 안 함) · data-current="2"(두 번째 버튼부터)
   -------------------------------------------------------------------------- */
(function () {
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var INTERVAL = 2500;
  var SLIDE = 400;

  function init(box) {
    var ul = box.querySelector('ul');
    if (!ul) return;
    var items = [].slice.call(ul.children);
    if (items.length < 2) return;

    // 끊김 없이 위로 돌도록 첫 버튼을 끝에 하나 더 둠 (화면낭독기 · 키보드는 건너뜀)
    var clone = items[0].cloneNode(true);
    clone.classList.add('is-clone');
    clone.setAttribute('aria-hidden', 'true');
    [].forEach.call(clone.querySelectorAll('a'), function (a) { a.setAttribute('tabindex', '-1'); });
    ul.appendChild(clone);

    var idx = Math.min(Math.max(parseInt(box.getAttribute('data-current'), 10) - 1 || 0, 0), items.length - 1);
    var auto = box.getAttribute('data-roll') !== 'off' && !reduce;
    var timer = null;

    function mark() {
      var cur = idx % items.length;
      items.forEach(function (li, i) {
        li.classList.toggle('is-current', i === cur);
        li.classList.toggle('is-other', i !== cur);
      });
    }
    function go(i, animate) {
      box.classList.toggle('is-moving', !!animate);
      idx = i;
      box.style.setProperty('--cm-event-index', i);
      mark();
    }
    function next() {
      go(idx + 1, true);
      if (idx === items.length) {
        setTimeout(function () { go(0, false); }, SLIDE);
      }
    }
    function play() {
      stop();
      if (auto) timer = setInterval(next, INTERVAL);
    }
    function stop() {
      clearInterval(timer);
      timer = null;
    }
    function open() {
      stop();
      if (idx === items.length) go(0, false);
      box.classList.add('is-open');
    }
    function close() {
      box.classList.remove('is-open');
      play();
    }

    box.addEventListener('mouseenter', open);
    box.addEventListener('mouseleave', function () {
      if (!box.contains(document.activeElement)) close();
    });
    box.addEventListener('focusin', open);
    box.addEventListener('focusout', function (e) {
      if (!box.contains(e.relatedTarget) && !box.matches(':hover')) close();
    });

    go(idx, false);
    play();
  }

  [].forEach.call(document.querySelectorAll('.cm-event-link'), init);
})();

/* --------------------------------------------------------------------------
   직업 목록 항목 (.cm-job-item) — 펼치기 단추로 아래 내용을 열고 닫음
   - 단추 : aria-expanded · aria-controls, 숨김 글자 「펼치기 / 접기」를 함께 바꿈
   -------------------------------------------------------------------------- */
(function () {
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('.cm-job-item-toggle');
    if (!btn) return;
    var item = btn.closest('.cm-job-item');
    var panel = document.getElementById(btn.getAttribute('aria-controls'));
    var open = btn.getAttribute('aria-expanded') !== 'true';
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    item.classList.toggle('is-open', open);
    if (panel) panel.hidden = !open;
    var sr = btn.querySelector('.sr-only');
    if (sr) sr.textContent = sr.textContent.replace(open ? '펼치기' : '접기', open ? '접기' : '펼치기');
  });
})();
