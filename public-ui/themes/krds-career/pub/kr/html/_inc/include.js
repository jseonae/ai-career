/* ==========================================================================
   확인용 include — pub/kr/html/_inc/ 의 공통 조각을 화면에 붙입니다.
   - 퍼블리싱 확인 전용입니다. 서버에는 올리지 않습니다.
     (서버에서는 누리지음 CMS 템플릿 fragments/chrome.html 이 같은 역할을 합니다)
   - 쓰는 법 : 조각이 들어갈 자리에 아래 한 줄을 둡니다.
       <script src="/public-ui/themes/krds-career/pub/kr/html/_inc/include.js" data-inc="header"></script>
       <script src="/public-ui/themes/krds-career/pub/kr/html/_inc/include.js" data-inc="footer"></script>
   - 조각을 그 자리에 바로 넣기 때문에(동기 방식), 뒤에 불러오는 KRDS ui-script.js 가
     헤더·전체메뉴를 정상적으로 찾습니다.
   - 로컬 서버(저장소 맨 위에서 python3 -m http.server 8000)로 열어야 동작합니다.
   ========================================================================== */
(function () {
  var s = document.currentScript;
  if (!s) return;
  var name = s.getAttribute('data-inc');
  if (!name) return;
  var url = s.src.replace(/include\.js(\?.*)?$/, name + '.html');
  try {
    var xhr = new XMLHttpRequest();
    xhr.open('GET', url, false); // 확인용이라 동기 요청 사용 (붙는 순서 보장)
    xhr.send(null);
    if (xhr.status >= 200 && xhr.status < 300) {
      s.insertAdjacentHTML('afterend', xhr.responseText);
    } else {
      s.insertAdjacentHTML('afterend', '<!-- include 실패: ' + name + '.html (' + xhr.status + ') -->');
    }
  } catch (e) {
    s.insertAdjacentHTML('afterend', '<!-- include 실패: ' + name + '.html — 로컬 서버로 열어 주세요 -->');
  }
})();
