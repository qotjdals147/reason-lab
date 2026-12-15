# 지각·병가 완벽 사유 연구소 (reason-lab)

지각·당일 연차·반차·병가·조퇴·결석·약속 취소 상황에 맞는 **현실적인 사유 71개**를 골라 보고,
사유마다 **꼬리 질문 방어 포인트 2개**, **증빙·근거**, **대상별(상사·동료·교수·친구) 복붙 메시지**를
만들어 주는 무료 웹앱입니다. 회원가입·결제 없음, 서버 저장 없음.

- 라이브: <https://reason-lab.pages.dev/>
- 저장소: <https://github.com/qotjdals147/reason-lab>
- 배포: 앱팩 공용 Cloudflare Pages 계정(`Simhyeonu8@gmail.com's Account`, `c65ecfe8b05ecf42274bc883750e1a9c`) — 프로젝트명 `reason-lab`
- 애드센스: `comsensei147@gmail.com`(`pub-1889583966867923`) · 2026-12-15 사이트 추가 → 코드 스니펫 소유권 확인 → 검토 요청(`준비 중`)
- 서치콘솔: `comsensei147@gmail.com` · URL 접두어 속성 `https://reason-lab.pages.dev/` · `google40c25099bad94a85.html`로 소유권 확인 · `sitemap.xml` 제출(2026-12-15)
- Web Analytics: 계정 65개 한도로 신규 등록이 되지 않아 비콘 미탑재

## 기능

| 기능 | 설명 |
| --- | --- |
| 사유 71개 | 지각 14 · 당일 연차·반차 12 · 병가·병원 12 · 조퇴·외출 12 · 학교·강의 10 · 약속·모임 11 |
| 상황 필터 | 6개 카테고리 칩 + "증빙 없이 / 증빙 가능" 필터 |
| 검색 | 제목·상황 설명·증빙·방어 질문·메시지 전문까지 검색 |
| 오늘의 사유 뽑기 | 현재 필터 안에서 무작위로 하나를 뽑아 상세를 연다 |
| 상세 | 상황 설명 · 꼬리 질문 방어 2개 · 증빙·근거 · 주의 |
| 메시지 생성 | 대상 선택(직장 상사/동료·선배/교수님·조교/친구·모임) + 호칭·지연 시간 입력 → 즉시 반영, 원클릭 복사 |
| 즐겨찾기 | 별 표시, `localStorage`에 유지 |
| 딥링크 | `/#r={사유 id}` 로 상세를 바로 열 수 있음 |

## 파일

```
index.html        메타·JSON-LD(WebApplication/BreadcrumbList/FAQPage)·애드센스 슬롯 3곳
styles.css        모바일 우선(390px) · 620px 2열 · 900px 3열
data.js           사유 데이터 71개 (카테고리 6, 증빙 3단계, 난이도 1~3, Q&A 2, 메시지 4종)
app.js            검색·필터·상세·메시지 생성·복사·즐겨찾기·해시 라우팅·광고 빈칸 접기
privacy/ terms/   개인정보처리방침 · 이용약관
_headers          Cache-Control, 보안 헤더
robots.txt sitemap.xml ads.txt
og.png            OG 이미지 1200×630 (tools/make_og.py로 생성)
tools/            make_og.py · verify_local.py
```

## 로컬 검증

```bash
cd apps/reason-lab
LD_LIBRARY_PATH=/workspace/lib/usr/lib/x86_64-linux-gnu python3 tools/verify_local.py 8900
```

Playwright(390×844, 1280×900)로 목록·검색·필터·상세·대상 전환·호칭/시간 반영·클립보드 복사·
즐겨찾기 유지·해시 딥링크·뒤로가기·랜덤 뽑기·겹침/잘림 0·가로 오버플로 0·정적 파일 200·
메타 포함·콘솔 오류 0을 확인합니다. 스크린샷은 `downloads/reason-lab-*`에 저장됩니다.

## 원칙

- 생활 디테일이 살아 있고 근거가 남는 사유만 넣습니다. 잦은 상(喪)·큰 사고처럼 무겁거나 금방 드러나는
  사유, 없는 서류를 만들어 내는 방식은 넣지 않았습니다.
- 병가·공결의 요건과 증빙은 기관 규정에 따라 다르므로, 앱 화면과 약관에서 "소속 기관 규정 확인"을 안내합니다.
- 데이터를 고칠 때는 `data.js`의 `items`만 수정하면 목록·검색·필터·상세가 모두 따라갑니다.
  항목 수를 바꾸면 `index.html`의 "71개" 표기와 FAQ 문구도 함께 고치세요.
