"""records.jsonl → 아티클 HTML (C1 R2 딥리서치 회차, 2027-01-02).
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
아티클은 기록에서만 만든다. 서술형 요약과 판정도 근거 기록 번호를 함께 가진다.
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 단계별 판정 → 핵심 지표 → 미확인·경고
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import COMMON_RULES, gauge, criteria_panel
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)

def para(text, ids):
    return f"<p>{E(text)} {tags(ids)}</p>"

def src_links(r):
    return " · ".join(
        f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>'
        for s in r.get("sources", []))

# =====================================================================
# 1. 한 줄 답
# =====================================================================
QUESTION_VERSION = "v1.1"  # v1.1: '답변'을 '정리'로 바꾸고 판정 기준표 도입, R1 판정을 새 기준으로 다시 매김
QUESTION = "소비자는 탐색 → 정리 → 추천 → 결정 → 위임 중 어느 단계까지 AI에 맡기고 있으며, 검색엔진·브랜드 사이트의 역할은 얼마나 줄었는가?"
R1_ONE_LINE = "2026년 10월 현재 AI가 가장 많이 대신하는 일은 검색 결과를 읽고 정리해 주는 것이다. 후보를 추려주는 추천은 일부 소비자에게서 시작됐고, 무엇을 살지 정하고 결제하는 일은 소비자가 직접 한다. 구매 완료까지 AI에 맡기겠다는 소비자는 9%에 그친다(의향 설문)."
ONE_LINE = ("2027년 1월 현재 소비자가 AI에 가장 많이 맡기는 일은 정리로, 미국에서 확산 단계다. 탐색·추천·결정은 얼리어답터(탐색·결정은 잠정), 위임은 실험 단계다. "
            "2026년 4분기 ChatGPT Wallet, Gemini 구매 작업, Muse, 네이버 버드로 대화 안 결제가 늘었지만, BFCM 기간 에이전트가 직접 넣은 주문은 측정 기관마다 1% 미만이었다. "
            "한국은 탐색·결정이 실험 단계이고, 네이버·쿠팡 같은 대형 플랫폼은 외부 AI 에이전트의 접근을 제한하기 시작했다.")
ONE_LINE_BASIS = ["C1-I-001", "C1-I-002", "C1-I-003", "C1-I-007", "C1-I-008", "C1-M-023", "C1-M-034"]
ANSWER_ROWS = [
    ("AI가 대신하는 것", "정보 정리, 그리고 일부 추천. 구글에서 AI 요약이 뜨면 일반 결과 클릭이 15%에서 8%로 준다. 미국 추수감사절 주말 쇼핑객 53%가 연말 쇼핑에 AI를 썼다고 답했고, AI를 거쳐 리테일 사이트에 온 방문은 사이버먼데이에 비AI 방문보다 전환율이 72% 높았다.",
     ["C1-M-004", "C1-M-025", "C1-M-022"]),
    ("아직 못 하는 것", "결제 위임. BFCM 기간 에이전트 직접 주문은 Triple Whale 약 0.016%, Stripe 0.1% 미만, Adyen 0.5% 미만이었다. 구매 완료까지 자율로 맡기겠다는 응답은 16개국 9%다(의향 설문). 대부분의 에이전트 결제는 구매마다 이용자 승인을 요구하고, 승인 없이 끝낼 수 있는 것은 미국 Gemini 구매 작업(예산 1,000달러·14일 한도)뿐이다.",
     ["C1-M-023", "C1-M-035", "C1-M-034", "C1-M-011", "C1-E-015", "C1-E-019"]),
    ("한국", "AI를 주 쇼핑 수단으로 쓰는 소비자는 7%이고, 74%는 최종 결제 버튼은 사람이 눌러야 한다고 답했다(2026년 8월). 12월에 Muse 출시·카카오페이 결제 연동 발표, 네이버 버드 출시가 이어졌고 모든 결제는 이용자가 최종 승인한다.",
     ["C1-M-008", "C1-M-040", "C1-E-018", "C1-E-016"]),
    ("검색엔진·브랜드 사이트", "검색엔진은 정보 탐색에서 클릭을 잃고 있다(구글 검색의 68%가 클릭 없이 끝남, 브라우저 검색 기준). 리테일러는 AI 유입이 늘지만 전체 방문 중 비중은 공개되지 않는다. 네이버·쿠팡·Amazon은 외부 AI 에이전트의 접근을 제한하고 자체 에이전트를 운영한다.",
     ["C1-M-003", "C1-M-022", "C1-I-008"]),
]
answer_rows = "".join(
    f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 (항목, R1, R2, 이유, 근거)
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "단계 판정은 결정의 잠정 표시 외에 그대로다. 4분기 대화 안 결제 출시, BFCM 에이전트 주문 실측(모두 1% 미만), 대형 플랫폼의 외부 에이전트 제한을 더했다.",
     ["C1-E-015", "C1-E-019", "C1-M-023", "C1-M-034", "C1-E-017"]),
    ("결정 · 글로벌·미국", "얼리어답터", "얼리어답터 (잠정)",
     "얼리어답터를 받치는 근거는 의향 설문(범위 안 AI 선택 수용 32%, 대리 구매가 편하다 28%)뿐이다. 행동 데이터로는 AI를 거쳐 들어와 산 주문이 BFCM 주문의 약 0.27%이고, AI가 고른 상품을 그대로 산 비율은 측정되지 않았다.",
     ["C1-M-011", "C1-M-026", "C1-M-023"]),
    ("해석 C1-I-003 · 위임", "약화 · Instant Checkout 후순위 전환 중심", "중립 · 대화 안 결제 재등장, 구매마다 승인",
     "ChatGPT Wallet·dots, Gemini 구매 작업, Muse 카카오페이 연동, 버드가 나와 공급은 늘었지만 승인 없이 끝나는 것은 Gemini 구매 작업뿐이다(갱신).",
     ["C1-E-015", "C1-E-021", "C1-E-019", "C1-E-018", "C1-I-003"]),
    ("해석 C1-I-006 · AI 유입 성장 속도", "홀리데이 예측 130%", "시즌 초반 누계 127%, 사이버먼데이 91%",
     "예측치 대신 실측으로 바꿨다. 증가율이 단조 감소하지 않는다는 판단은 그대로다(갱신).", ["C1-M-031", "C1-M-022", "C1-I-006"]),
    ("해석 · 위임 실거래", "없음", "신규 C1-I-007 (중립)",
     "BFCM 에이전트 직접 주문 비중이 측정 기관 네 곳에서 모두 1% 미만이었다.", ["C1-M-023", "C1-M-035", "C1-M-034", "C1-M-030", "C1-I-007"]),
    ("해석 · 외부 에이전트 접근", "없음", "신규 C1-I-008 (강화)",
     "네이버(12-02)·쿠팡(12-04)·Amazon이 외부 AI 에이전트를 제한했다.", ["C1-E-017", "C1-E-022", "C1-I-008"]),
    ("전망 C1-F-003 (네이버 AI탭 광고)", "진행 중", "맞음 (2026-12-28 판정)", "AI탭 쇼핑 답변의 '광고' 상품 카드 무과금 테스트 안내가 보도됐다.", ["C1-F-003"]),
    ("전망 C1-F-006 (대화 중 장바구니 담기)", "진행 중", "맞음 (2026-12-28 판정)", "12월 16일 출시한 버드가 대화 중 장바구니 담기를 제공한다.", ["C1-F-006", "C1-E-016"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">다섯 단계의 판정 단계와 포털 칩(정리만 확산, 나머지는 초기)·게이지(5개 중 1개)는 유지했다. 탐색은 AI에서 쇼핑을 시작하는 비율이 5명 중 1명(모델 추정)이고, 추천은 AI 추천을 참고해 산 비율이 전체 소비자 기준 25%를 넘는다는 근거가 없어 확산으로 올리지 않았다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2027-01-02)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# =====================================================================
# 2. 해석 — 서술형 요약 + 해석 기록
# =====================================================================
NARRATIVE = [
    ("미국에서 가장 먼저 AI로 넘어간 일은 찾은 정보를 읽고 정리하는 일이다. AI 요약이 뜨면 일반 결과 클릭이 15%에서 8%로 줄고, 구글 검색 중 클릭 없이 끝나는 비중은 68%다(브라우저 검색 기준). "
     "Ahrefs 측정에서는 AI 개요가 뜬 키워드의 1위 결과 클릭률이 2년 사이 약 58% 낮아졌다. 검색 기본값을 AI Mode로 바꾼 실험에서는 외부 사이트로 이어진 검색이 18.8%p 줄었다. "
     "반면 AI Mode로 넘어간 검색은 미국 브라우저 패널 기준 0.34%다. 소비자는 여전히 검색창에서 출발하고, 그 화면 안에서 AI가 정리를 맡는다.",
     ["C1-M-003", "C1-M-004", "C1-M-038", "C1-M-039", "C1-M-005", "C1-I-001"]),
    ("연말 쇼핑에서 AI 이용은 넓어졌다. 추수감사절 주말 쇼핑객 53%가 연말 쇼핑에 AI를 썼다고 답했고, 12월 초 조사에서는 55%였다. 다만 AI 도구에서 쇼핑을 시작한 쇼핑객은 5명 중 1명이다(Salesforce 추정). "
     "AI 유입 방문은 사이버먼데이에 전년 대비 91% 늘었고 전환율은 비AI 방문보다 72% 높았다. 증가율은 1분기 393%, 7월 62%, 시즌 초반 누계 127%로 단조 감소하지 않는다.",
     ["C1-M-025", "C1-M-028", "C1-M-029", "C1-M-022", "C1-M-031", "C1-I-002", "C1-I-006"]),
    ("4분기에는 위임 기능이 잇따라 나왔다. OpenAI는 11월 ChatGPT Wallet을 미국 Pro 이용자에게, 12월 dots 구매를 Plus 이용자에게 열었다. Google은 12월 미국 Gemini 구매 작업을 내놓았고, 확인 알림을 끄면 예산 1,000달러·14일 안에서 결제가 자동으로 끝난다. "
     "그러나 BFCM 기간 에이전트 직접 주문은 Triple Whale 약 0.016%, Stripe 0.1% 미만, Adyen 0.5% 미만, Accertify 1% 크게 미만이었다. 소비자 의향도 구매 완료 자율 허용 9%(16개국), 대리 구매가 편하다 28%(미국)다.",
     ["C1-E-015", "C1-E-021", "C1-E-019", "C1-M-023", "C1-M-035", "C1-M-034", "C1-M-030", "C1-M-011", "C1-M-026", "C1-I-003", "C1-I-007"]),
    ("한국은 12월에 에이전트 출시가 몰렸다. Meta Muse가 11번가·G마켓 등과 연동해 출시됐고 카카오페이 결제 연동을 발표했다. 네이버는 장바구니·예약·결제를 처리하는 에이전트 앱 버드를 초대 방식으로 열었고, 카카오는 카나나 스페이스 비공개 베타를 시작했다. 결제는 모두 이용자가 최종 승인한다. "
     "소비자 쪽은 AI를 주 쇼핑 수단으로 쓰는 비율이 7%이고, 74%가 최종 결제 버튼은 사람이 눌러야 한다고 답했다(2026년 8월).",
     ["C1-E-018", "C1-E-016", "C1-E-023", "C1-M-008", "C1-M-040", "C1-I-005"]),
    ("대형 플랫폼은 외부 에이전트를 막기 시작했다. 네이버는 12월 2일 외부 에이전트 로그인을 막았고 쿠팡은 12월 4일부터 사전 승인을 요구했다. 미국에서는 Amazon이 Muse 등 외부 에이전트의 대리 구매를 막았다. "
     "리테일 사이트 쪽 준비도 덜 됐다. Adobe 측정에서 에이전트가 방문한 리테일 페이지 10곳 중 1곳이 오류로 끝났다.",
     ["C1-E-017", "C1-E-022", "C1-E-020", "C1-I-008"]),
    ("한국 생성형 AI 경험률은 정부 조사에서 2025년 44.5%다(만 3세 이상). Microsoft 추정 사용률은 2026년 2분기 40.6%로 15~64세 텔레메트리 기준이라 정의가 다르다. "
     "한국은 기존 플랫폼 안의 AI가 탐색을 흡수한다고 단정하기 이르고, AI는 비교·검증 보조로 쓰이는 단계다.",
     ["C1-M-001", "C1-M-037", "C1-I-004", "C1-I-005"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)

DIR = {"강화": "up", "약화": "down", "중립": "flat"}
interps = [r for r in recs if r["type"] == "해석"]
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>""" for r in interps)

# =====================================================================
# 3. 주요 사건 — 최신순
# =====================================================================
EVENTS_LEAD = ("R1 이후 사건은 대화 안 결제의 재등장과 외부 에이전트 제한이 중심이다. 미국에서는 11월 ChatGPT Wallet, 12월 dots Plus 확대와 Gemini 구매 작업이 나왔다. "
               "한국에서는 12월 Muse 출시·카카오페이 연동 발표, 네이버 버드 출시, 카카오 카나나 스페이스 베타가 이어졌다. 같은 달 네이버·쿠팡·Amazon은 외부 AI 에이전트의 접근을 제한했다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# =====================================================================
# 4. 전망 — 메인 질문 시나리오 + 세부 판정 신호
# =====================================================================
FORECAST_LEAD = ("핵심은 지금의 경계선(정리 → 추천)이 2027년 말까지 결정 쪽으로 움직이느냐다. 낙관·비관 두 시나리오를 세우고, 확인 시점이 정해진 세부 전망의 판정을 신호로 쓴다. "
                 "R2 시점에 네이버 AI탭 광고(C1-F-003)와 대화 중 장바구니 담기(C1-F-006)는 맞음으로 판정됐다. Adobe 시즌 결산(C1-F-001, 1월 31일 마감)은 발표 전이며 시즌 초반 누계는 127%다. "
                 "R2에서 2027년 BFCM 에이전트 주문 비중, Adobe 2027 사이버먼데이 증가율, 네이버 대화 안 결제 전면 개방 전망 3건을 더했다.")
scen = [r for r in recs if r["type"] == "전망" and r.get("scenario")]
scen.sort(key=lambda r: 0 if r["scenario"] == "낙관" else 1)
scen_html = ""
for r in scen:
    ms = "".join(f'<li><time>{E(m["by"])}</time><span>{E(m["text"])}</span></li>' for m in r["milestones"])
    cls = "opt" if r["scenario"] == "낙관" else "pes"
    en = "Optimistic" if cls == "opt" else "Pessimistic"
    scen_html += f"""<article class="scen {cls}" id="{E(r['id'])}">
  <header><span class="sk">{E(r['scenario'])} · {en}</span><code>{E(r['id'])}</code></header>
  <p class="sstmt">{E(r['statement'])}</p>
  <ol class="ms">{ms}</ol>
  <dl class="sdl"><div><dt>판정 시점</dt><dd>{E(r['due'])}</dd></div><div><dt>판정 방법</dt><dd>{E(r['method'])}</dd></div>
  <div><dt>전제</dt><dd>{E(r['condition'])}</dd></div><div><dt>근거</dt><dd>{tags(r['basis'])}</dd></div></dl>
</article>"""

sign = {}
for r in scen:
    for sp in r["signposts"]:
        d = sign.setdefault(sp["id"], {"hit": set(), "miss": set()})
        if "on_hit" in sp: d["hit"].add(sp["on_hit"])
        if "on_miss" in sp: d["miss"].add(sp["on_miss"])
def side(s):
    return "".join(f'<span class="side {"opt" if x=="낙관" else "pes"}">{E(x)}</span>' for x in sorted(s)) or '<span class="muted">—</span>'
details = sorted([r for r in recs if r["type"] == "전망" and not r.get("scenario")], key=lambda r: r["due"])
frows = "".join(f"""<tr id="{E(r['id'])}"><td class="stmt">{E(r['statement'])}<small>확인 방법: {E(r['method'])}</small></td>
  <td class="asof">{E(r['due'])}</td><td>{side(sign.get(r['id'],{}).get('hit',set()))}</td><td>{side(sign.get(r['id'],{}).get('miss',set()))}</td>
  <td><span class="fstat">{E(r['forecast_status'])}</span></td><td>{tags(r['basis'])}</td></tr>""" for r in details)

# =====================================================================
# 5. 단계별 판정
# =====================================================================
LEVELS = ["실험", "얼리어답터", "확산", "주류"]
LADDER_LEAD = ("가장 앞선 단계는 정리로, 미국에서 확산 단계다. 탐색·추천·결정은 얼리어답터(탐색·결정은 잠정), 위임은 실험 단계다. 한국은 탐색·정리·결정이 한 칸씩 뒤에 있다. "
               "위임 기능 출시는 늘었지만 에이전트 직접 주문이 1% 미만이어서 경계선은 정리 → 추천에 있다.")
LADDER = [
    ("탐색", "Search", "얼리어답터", "실험", (False, False), "AI 도구에서 쇼핑을 시작한 쇼핑객 5명 중 1명(Salesforce 모델 추정). AI를 주 쇼핑 수단으로 쓰는 소비자 6개국 평균 14%, 한국 7%. 연말 AI 이용 53~55%는 출발점 비율이 아니다.", ["C1-M-029", "C1-M-008", "C1-M-025", "C1-M-028"]),
    ("정리", "Synthesis", "확산", "얼리어답터", (True, True), "AI 요약이 뜨면 일반 결과 클릭이 절반(15% → 8%), AI 개요 키워드의 1위 클릭률 약 58% 하락(Ahrefs). 한국 성인 54.2%가 AI 쇼핑 에이전트로 검색·비교를 해 봤다(이용 경험, 주 경로 비율 아님).", ["C1-M-004", "C1-M-038", "C1-M-003", "C1-M-040", "C1-M-014"]),
    ("추천", "Recommendation", "얼리어답터", "얼리어답터", (True, False), "AI 유입 전환율이 비AI보다 72% 높다(사이버먼데이). 연말 AI 용도 중 상품 추천 25%. 한국 AI 이용자 49.9%가 AI 추천 제품을 샀다(전체 소비자 비율 아님).", ["C1-M-022", "C1-M-025", "C1-M-010"]),
    ("결정", "Decision", "얼리어답터", "실험", (False, True), "범위 안 AI 선택 수용 32%, 대리 구매가 편하다 28%(의향, 얼리어답터까지 인정). AI를 거쳐 들어와 산 주문은 BFCM 주문의 약 0.27%. 한국은 74%가 최종 결제는 사람이 해야 한다고 답했다.", ["C1-M-011", "C1-M-026", "C1-M-023", "C1-M-040", "C1-M-008"]),
    ("위임", "Delegation", "실험", "실험", (True, True), "BFCM 에이전트 직접 주문 Triple Whale 약 0.016%, Adyen 0.5% 미만, Stripe 0.1% 미만, Bain 추정 거래 건수 0.4%. 한국 Muse·카카오페이·버드 결제는 구매마다 이용자 승인.", ["C1-M-023", "C1-M-034", "C1-M-035", "C1-M-024", "C1-E-018", "C1-E-016", "C1-I-007"]),
]
# 판정 기준표 (v1.1) — 아티클의 '판정 기준' 패널과 툴팁에 쓴다
STEP_DEF = {
    "탐색": ("찾기 시작", "정보를 찾을 때 검색창·쇼핑몰·브랜드 사이트 대신 AI에 먼저 묻는다.", "여정의 출발점이 AI인가?", "쇼핑·정보 탐색을 AI에서 시작하는 비율", "검색엔진 쿼리 점유율, 쇼핑몰 검색 유입"),
    "정리": ("읽고 정리하기", "AI가 여러 출처를 읽고 종합한 답을 주고, 소비자는 원문을 열지 않고 이해를 끝낸다.", "원문(검색 결과·리뷰·브랜드 사이트)을 안 보고 끝나는가?", "AI 답변으로 끝나는(원문 미방문) 검색 비중", "오가닉 클릭률, 퍼블리셔·브랜드 사이트 검색 유입"),
    "추천": ("후보 좁히기", "AI가 소비자의 조건에 맞춰 살 만한 후보 몇 개로 좁혀 준다.", "비교할 후보 목록을 AI가 만드는가?", "AI 추천 후보를 참고해 구매한 비율", "비교·리뷰 사이트 방문"),
    "결정": ("하나 고르기", "AI가 최종 하나를 고르고, 소비자는 그 선택을 받아들인다.", "최종 선택을 AI가 하는가?", "AI가 고른 상품을 그대로 산 비율", "브랜드 사이트 비교 단계 체류"),
    "위임": ("실행하기", "AI가 주문·결제·재구매까지 실행하고, 소비자는 규칙만 정하고 결과를 확인한다.", "사람이 결제 버튼을 누르지 않는가?", "AI가 결제까지 실행한 구매 비율·거래액", "직접 주문 비중"),
}
LEVEL_DEF = {
    "실험": ("AI가 그 일을 하는 기능이 나왔고 일부가 시도한다.", "주 경로로 쓰는 비율 10% 미만, 또는 출시·시범만 있고 이용 데이터 없음", "출시 발표, 시범 운영"),
    "얼리어답터": ("일부 소비자가 그 일을 기존 방식 대신 AI에 맡긴다.", "10~25%", "이용 설문 (의향 설문만 있으면 이 단계까지)"),
    "확산": ("상당수가 AI와 기존 방식을 함께 쓴다.", "25~50%", "실제 이용 설문 또는 행동 데이터"),
    "주류": ("AI가 기본 경로이고 기존 방식은 예외다.", "50% 이상, 그리고 기존 경로 감소가 수치로 확인", "행동 데이터 필수 (트래픽·거래·쿼리 점유)"),
}
CRITERIA_RULES = COMMON_RULES
def tip_level(lv):
    d, th, ev = LEVEL_DEF[lv]
    return f"{lv} — {d} 기준: {th}. 근거: {ev}."
def tip_step(st):
    hand, d, q, _, _ = STEP_DEF[st]
    return f"{st}({hand}) — {d} 판별 질문: {q}"
criteria_html = criteria_panel([
    ("여정 단계: 소비자가 AI에 넘기는 일", ["단계", "넘기는 일", "정의", "판별 질문", "AI 쪽 지표", "기존 경로 감소 지표"],
     [[f"<b>{E(k)}</b>"] + [E(x) for x in v] for k, v in STEP_DEF.items()]),
    ("판정 단계: 모든 여정 단계에 같은 자를 쓴다", ["판정", "상태", "수치 기준", "인정하는 근거"],
     [[gauge(LEVELS, k)] + [E(x) for x in v] for k, v in LEVEL_DEF.items()]),
])
ladder_rows = "".join(f"""<div class="rung" data-frontier="{'y' if ko in ('정리','추천') else 'n'}">
  <div class="stage"><b tabindex="0" data-tip="{E(tip_step(ko))}">{E(ko)}</b><span>{E(en)}</span></div>
  <div class="lvcell"><span class="region">글로벌·미국</span>{gauge(LEVELS, g, tip_level(g), pv[0])}</div>
  <div class="lvcell"><span class="region">한국</span>{gauge(LEVELS, k, tip_level(k), pv[1])}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for ko, en, g, k, pv, w, ids in LADDER)

# =====================================================================
# 6. 핵심 지표
# =====================================================================
INDICATOR_NAMES = {
    "C1-T1": "생성형 AI 이용률 (한국)", "C1-T2": "생성형 AI 이용률 (미국·글로벌)", "C1-T3": "Zero-click·AI 요약 클릭률",
    "C1-T4": "리테일 AI 유입 트래픽", "C1-T5": "쇼핑에 AI를 쓰는 소비자", "C1-T6": "구매 위임 의향·우려",
    "C1-T7": "에이전트 결제 상용 사례 수", "C1-T8": "한국 AI 검색·쇼핑 에이전트",
}
metrics = sorted([r for r in recs if r["type"] == "지표" and r.get("status") == "유효"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 확보했다. 미국은 트래픽·주문 관측치(Adobe, Triple Whale, Adyen, Stripe)와 설문(NRF, Kantar), 한국은 설문(과기정통부, Criteo, 엠브레인)과 네이버 발표 수치가 중심이다. "
                "증가율만 공개된 값은 전체 대비 비중이 없어 주의 표시를 달았고, 정의가 다른 이용률(정부 조사·민간 조사·텔레메트리)은 섞어 쓰지 않는다."
                + (f" {', '.join(empty_ind)}은 다음 정기 수집에서 우선 채운다." if empty_ind else ""))
def fmt_val(r):
    v, u = r.get("value"), r.get("unit", "")
    s = f"{v:g}" if isinstance(v, (int, float)) else str(v)
    return f"{s}{'' if u.startswith('%') else ' '}{u}"
mrows = []
for r in metrics:
    prev = r.get("prev_value")
    prev_s = "—" if prev is None else (f"{prev:g}%" if r.get("unit", "").startswith("%") else str(prev))
    flag = '<span class="warn">충돌·주의</span>' if r.get("check_flags") else ""
    mrows.append(f"""<tr id="{E(r['id'])}"><td class="ind">{E(r['indicator'])}<small>{E(INDICATOR_NAMES[r['indicator']])}</small></td>
      <td class="stmt">{E(r['statement'])} {flag}<div class="src">{src_links(r)}</div></td>
      <td class="num">{E(fmt_val(r))}</td><td class="num muted">{E(prev_s)}</td>
      <td class="asof">{E(r['as_of'])}<small>{E(r['region'])}</small></td><td class="idc"><code>{E(r['id'])}</code></td></tr>""")

# =====================================================================
# 7. 미확인·경고
# =====================================================================
warns = []
for r in recs:
    if r["type"] in ("지표", "사건") and not r.get("verified"):
        warns.append((r, "원문 미확인"))
    elif r.get("check_flags"):
        warns.append((r, "주의"))
wrows = "".join(f"""<tr{' id="'+E(r['id'])+'"' if r['type']=='사건' and not r.get('verified') else ''}><td><code>{E(r['id'])}</code></td>
  <td><span class="wk">{E(k)}</span></td><td>{E(r['statement'])}</td><td class="muted">{E('; '.join(r.get('check_flags', [])))}</td></tr>""" for r, k in warns)

counts = {t: sum(1 for r in recs if r["type"] == t) for t in ("지표", "사건", "해석", "전망")}

CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

page = f"""<title>C1 소비자 의사결정 · R2 딥리서치 회차 · 2027-01-02</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Future Customer Lab</span><span>C1 · Consumer Decision Making</span><span>R2 딥리서치 회차 · 2027-01-02</span><span><a href="../../changes.html#C1">변경 이력</a></span></div>
    <h1>AI는 고객의 쇼핑을 어디까지 대신하고 있나</h1>
    <p class="question">고정 질문 {QUESTION_VERSION} — {E(QUESTION)}</p>
  </header>

  <section class="answer-box">
    <h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p>
    <dl class="arows">{answer_rows}</dl>
    {changes_html}
  </section>

  <section>
    <h2>해석</h2>
    <div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table>
      <thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead>
      <tbody>{irows}</tbody></table></div>
  </section>

  <section>
    <h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2>
    <p class="lead">{E(EVENTS_LEAD)}</p>
    <ul class="timeline">{erows}</ul>
  </section>

  <section>
    <h2>전망 <small>2027년 말까지, AI는 쇼핑을 어디까지 대신할까</small></h2>
    <p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table>
      <thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead>
      <tbody>{frows}</tbody></table></div>
  </section>

  <section>
    <h2>단계별 판정 <small>실험 · 얼리어답터 · 확산 · 주류 4단계</small></h2>
    <p class="lead">{E(LADDER_LEAD)}</p>
    {criteria_html}
    <div class="ladder">{ladder_rows}</div>
    <p class="frontier-note">음영 = 현재 경계선 (정리 → 추천) · 단계 이름과 판정에 마우스를 올리거나 누르면 기준이 보입니다</p>
  </section>

  <section>
    <h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2>
    <p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table>
      <thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th style="text-align:right">이전값</th><th>기준 시점</th><th>기록</th></tr></thead>
      <tbody>{''.join(mrows)}</tbody></table></div>
  </section>

  <section>
    <h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table>
      <thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead>
      <tbody>{wrows}</tbody></table></div>
  </section>

  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
    <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
    <span>다음 회차: 딥리서치 R3는 2027년 2월 첫 토요일 순환, 그 사이 매주 월요일 정기 수집으로 지표·사건만 갱신합니다.</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(C1-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(C1-[A-Z]-\d{3})"', page) if i not in by or i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "단계별 판정", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 깨진 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '정리만 확산, 나머지는 초기'
SIGNAL_GAUGE = '구매 여정 5단계 중 확산 이상(글로벌)'
SIGNAL_FRONTIER = '정리 → 추천'
signal = {"question": 'C1', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in LADDER if r[2] in ("확산", "주류")), "of": len(LADDER)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(LEVELS)
signal["items"] = [[r[0], LEVELS.index(r[2]), bool(r[4][0])] for r in LADDER if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
