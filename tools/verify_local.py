"""지각·병가 완벽 사유 연구소 — 로컬 서버 + Playwright(390x844 / 1280x900) 검증.

사용: python3 tools/verify_local.py [port]
결과: downloads/reason-lab-* 스크린샷, 표준출력에 점검 결과(실패 시 exit 1)
"""
import http.server
import socketserver
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else Path(__file__).resolve().parent.parent
OUT = Path("/workspace/downloads")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8891

results = []


def check(name, cond, extra=""):
    results.append((bool(cond), name, extra))
    print(("PASS  " if cond else "FAIL  ") + name + (f"  [{extra}]" if extra else ""))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, *a):
        pass


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd


def main():
    httpd = serve()
    base = f"http://127.0.0.1:{PORT}"
    errors = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                  locale="ko-KR", timezone_id="Asia/Seoul",
                                  permissions=["clipboard-read", "clipboard-write"])
        # 광고·분석 스크립트는 로컬 검증에서 막아 렌더러 메모리와 콘솔을 깨끗하게 유지한다(라이브에서 따로 확인).
        ctx.route("**/*", lambda route: route.abort()
                  if any(k in route.request.url for k in ("googlesyndication", "doubleclick", "cloudflareinsights"))
                  else route.continue_())
        page = ctx.new_page()
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)))

        # 1) 목록 화면
        page.goto(base + "/", wait_until="load")
        page.wait_for_timeout(400)
        check("데이터 로드", page.evaluate("!!(window.REASON_LAB_DATA && window.REASON_LAB_DATA.items)"))
        check("사유 71개", page.evaluate("window.REASON_LAB_DATA.items.length") == 71,
              page.evaluate("window.REASON_LAB_DATA.items.length"))
        check("카테고리 칩 7개", page.locator("#catChips .chip").count() == 7,
              page.locator("#catChips .chip").count())
        check("목록 카드 71개", page.locator("#list .item").count() == 71,
              page.locator("#list .item").count())
        check("가로 오버플로 없음(목록)",
              page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        page.wait_for_timeout(2800)
        vis_ads = page.evaluate("Array.from(document.querySelectorAll('.ad')).filter(a => getComputedStyle(a).display !== 'none').length")
        check("광고 미충전 시 빈 박스 숨김", vis_ads == 0, vis_ads)
        check("외부 스크립트 차단 시 오류 배너 없음", page.locator("#bootError:visible").count() == 0)
        page.screenshot(path=str(OUT / "reason-lab-mobile-list-top-2026-12-15.png"))
        page.screenshot(path=str(OUT / "reason-lab-mobile-list-2026-12-15.png"), full_page=True)

        # 2) 검색
        page.fill("#q", "택시")
        page.wait_for_timeout(250)
        n_taxi = page.locator("#list .item").count()
        check("검색 '택시' 결과 있고 좁혀짐", 1 <= n_taxi < 71, n_taxi)
        first_id = page.locator("#list .item").first.get_attribute("data-id")
        check("검색 1위 = 택시 지갑 사유", first_id == "late-taxi-wallet", first_id)
        page.fill("#q", "동물병원")
        page.wait_for_timeout(250)
        check("검색 '동물병원' 2건 이상", page.locator("#list .item").count() >= 2,
              page.locator("#list .item").count())
        page.fill("#q", "없는사유검색어zzz")
        page.wait_for_timeout(250)
        check("결과 없음 안내", page.locator("#list .empty").count() == 1)
        page.click("#resetFilters")
        page.wait_for_timeout(200)
        check("필터 초기화 후 71개", page.locator("#list .item").count() == 71)

        # 3) 카테고리·증빙 필터
        page.click('#catChips .chip[data-cat="sick"]')
        page.wait_for_timeout(200)
        check("병가 필터 12개", page.locator("#list .item").count() == 12,
              page.locator("#list .item").count())
        page.click('#catChips .chip[data-cat="all"]')
        page.click('#verifySeg button[data-v="none"]')
        page.wait_for_timeout(200)
        n_none = page.locator("#list .item").count()
        badges = page.locator("#list .item .tag-v").all_inner_texts()
        check("증빙 없이 필터 결과", n_none > 0 and set(badges) == {"증빙 불필요"}, set(badges))
        page.click('#verifySeg button[data-v="proof"]')
        page.wait_for_timeout(200)
        badges2 = set(page.locator("#list .item .tag-v").all_inner_texts())
        check("증빙 가능 필터 결과", "증빙 불필요" not in badges2 and len(badges2) > 0, badges2)
        page.click('#verifySeg button[data-v="all"]')

        # 4) 상세 — 대상별 메시지·호칭·시간 반영
        page.click('#list .item[data-id="late-taxi-wallet"]')
        page.wait_for_timeout(400)
        check("상세 화면 열림", page.is_visible("#detailScreen"))
        check("상세 제목", "택시에 지갑" in page.inner_text(".d-title"), page.inner_text(".d-title"))
        check("꼬리 질문 2개", page.locator("#detailBody .qa").count() == 2,
              page.locator("#detailBody .qa").count())
        qa_text = page.inner_text("#detailBody")
        check("방어 답변에 {min} 원문 노출 없음", "{min}" not in qa_text and "{name}" not in qa_text,
              "{min}" in qa_text)
        boss_msg = page.inner_text("#preview")
        check("상사 메시지 기본값(팀장님·10분)",
              "팀장님" in boss_msg and "10분" in boss_msg and "습니다" in boss_msg, boss_msg[:40])
        page.click('#audSeg button[data-aud="friend"]')
        page.wait_for_timeout(150)
        friend_msg = page.inner_text("#preview")
        check("친구 메시지 전환", friend_msg != boss_msg and "팀장님" not in friend_msg, friend_msg[:40])
        page.fill("#fName", "민지야")
        page.fill("#fMin", "7")
        page.wait_for_timeout(200)
        friend_msg2 = page.inner_text("#preview")
        check("호칭·시간 즉시 반영", "민지야" in friend_msg2 and "7분" in friend_msg2, friend_msg2[:50])
        page.click('#audSeg button[data-aud="prof"]')
        page.wait_for_timeout(150)
        prof_msg = page.inner_text("#preview")
        check("교수님 메시지 격식체", "교수님" in prof_msg and "[과목명]" in prof_msg, prof_msg[:40])
        check("가로 오버플로 없음(상세)",
              page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        page.screenshot(path=str(OUT / "reason-lab-mobile-detail-2026-12-15.png"), full_page=True)

        # 5) 복사 버튼
        page.click('#audSeg button[data-aud="boss"]')
        page.wait_for_timeout(120)
        page.click("#copyBtn")
        page.wait_for_timeout(350)
        clip = page.evaluate("navigator.clipboard.readText()")
        check("클립보드에 메시지 복사", "팀장님" in clip and ("분" in clip), clip[:40])
        check("복사 토스트", page.locator("#toast.on").count() == 1, page.inner_text("#toast"))

        # 6) 즐겨찾기 + 새로고침 유지
        page.click("#favToggle")
        page.wait_for_timeout(200)
        check("즐겨찾기 켜짐", "즐겨찾기됨" in page.inner_text("#favToggle"), page.inner_text("#favToggle"))
        page.reload(wait_until="load")
        page.wait_for_timeout(400)
        check("새로고침 후 해시로 상세 유지", page.is_visible("#detailScreen"), page.url)
        page.click("#detailBack")
        page.wait_for_timeout(300)
        check("상세 닫으면 목록", page.is_visible("#listScreen"))
        check("즐겨찾기 별 표시", page.locator('#list .item[data-id="late-taxi-wallet"] .star-on').count() == 1)
        page.click("#favFilter")
        page.wait_for_timeout(200)
        check("즐겨찾기만 1개", page.locator("#list .item").count() == 1,
              page.locator("#list .item").count())
        page.click("#favFilter")
        page.wait_for_timeout(150)

        # 7) 딥링크·뒤로가기
        page.goto(base + "/#r=sick-gastro", wait_until="load")
        page.wait_for_timeout(400)
        check("해시 딥링크로 상세 열림",
              page.is_visible("#detailScreen") and "장염" in page.inner_text(".d-title"),
              page.inner_text(".d-title") if page.is_visible(".d-title") else "-")
        page.go_back()
        page.wait_for_timeout(400)
        check("뒤로가기 → 목록", page.is_visible("#listScreen"))

        # 8) 랜덤 뽑기
        page.goto(base + "/", wait_until="load")
        page.wait_for_timeout(300)
        page.click("#randomBtn")
        page.wait_for_timeout(350)
        check("랜덤 뽑기 → 상세", page.is_visible("#detailScreen") and len(page.inner_text(".d-title")) > 3)
        page.click("#detailBack")
        page.wait_for_timeout(250)
        check("목록으로 버튼", page.is_visible("#listScreen"))

        # 9) 겹침 점검 (상세 카드 내부 주요 요소)
        page.click('#list .item[data-id="late-subway"]')
        page.wait_for_timeout(350)
        overlap = page.evaluate("""
        () => {
          const sels = ['.d-title','.d-sum','#audSeg','#fName','#fMin','#preview','#copyBtn','.block-title'];
          const boxes = sels.map(s => {
            const el = document.querySelector(s);
            if (!el) return null;
            const r = el.getBoundingClientRect();
            return {s, x: r.x, y: r.y, w: r.width, h: r.height};
          }).filter(Boolean);
          const hits = [];
          for (let i=0;i<boxes.length;i++) for (let j=i+1;j<boxes.length;j++) {
            const a = boxes[i], b = boxes[j];
            const ox = Math.min(a.x+a.w, b.x+b.w) - Math.max(a.x, b.x);
            const oy = Math.min(a.y+a.h, b.y+b.h) - Math.max(a.y, b.y);
            if (ox > 1 && oy > 1) hits.push([a.s, b.s]);
          }
          return hits;
        }
        """)
        check("상세 요소 겹침 0", len(overlap) == 0, overlap)
        check("미리보기 글자 잘림 없음",
              page.evaluate("""() => { const p = document.querySelector('#preview');
                return p.scrollHeight <= p.clientHeight + 2 && p.scrollWidth <= p.clientWidth + 2; }"""))

        # 10) 긴 입력도 레이아웃 유지
        page.fill("#fName", "아주긴호칭테스트입니다")
        page.fill("#fMin", "999")
        page.wait_for_timeout(200)
        check("긴 호칭·999분 오버플로 없음",
              page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))

        # 11) 데스크톱
        page.set_viewport_size({"width": 1280, "height": 900})
        page.goto(base + "/", wait_until="load")
        page.wait_for_timeout(400)
        check("데스크톱 오버플로 없음",
              page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"),
              page.evaluate("[document.documentElement.scrollWidth, window.innerWidth]"))
        cols = page.evaluate("getComputedStyle(document.querySelector('#list')).gridTemplateColumns.split(' ').length")
        check("데스크톱 3열", cols == 3, cols)
        page.screenshot(path=str(OUT / "reason-lab-desktop-list-2026-12-15.png"), full_page=True)
        page.click('#list .item[data-id="plan-sick-cancel"]')
        page.wait_for_timeout(350)
        page.screenshot(path=str(OUT / "reason-lab-desktop-detail-2026-12-15.png"), full_page=True)

        # 12) 정적 파일
        for path, must in [("/ads.txt", "pub-1889583966867923"),
                           ("/robots.txt", "reason-lab.pages.dev"),
                           ("/sitemap.xml", "https://reason-lab.pages.dev/"),
                           ("/privacy/", "개인정보처리방침"),
                           ("/terms/", "이용약관"),
                           ("/data.js", "REASON_LAB_DATA"),
                           ("/app.js", "ReasonLab")]:
            resp = page.request.get(base + path)
            check(f"정적 {path} 200", resp.status == 200 and must in resp.text(), resp.status)
        resp = page.request.get(base + "/og.png")
        check("og.png 200", resp.status == 200 and resp.headers.get("content-type", "").startswith("image/png"), resp.status)
        resp = page.request.get(base + "/_headers")
        check("_headers 존재", resp.status == 200 and "Cache-Control" in resp.text(), resp.status)

        # 13) 메타태그
        html = page.request.get(base + "/").text()
        for frag in ["지각·병가 완벽 사유 연구소", "ca-pub-1889583966867923",
                     "https://reason-lab.pages.dev/og.png", "application/ld+json", "FAQPage",
                     "사업자등록번호 411-25-63455", "simhyeonu8@gmail.com"]:
            check(f"문서에 '{frag[:24]}' 포함", frag in html)

        # 14) 콘솔 오류 (외부 광고·분석 실패 제외)
        own = [e for e in errors if "pagead" not in e and "googlesyndication" not in e
               and "cloudflareinsights" not in e and "ERR_" not in e and "Failed to load resource" not in e]
        check("JS 오류 없음", len(own) == 0, own[:3])

        browser.close()
    httpd.shutdown()

    fails = [r for r in results if not r[0]]
    print("\n%d 통과 / %d 실패" % (len(results) - len(fails), len(fails)))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
