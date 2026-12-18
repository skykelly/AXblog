"""records.jsonl → 아티클 HTML (S2 R2 딥리서치 회차, 2026-12-19).
R1(2026-10-09) 이후 주간 수집분과 R2 회차 반영분을 담는다. R1 보관본(article_r1.html·signal_r1.json)은 건드리지 않는다.
순서: 한 줄 답 → R1 대비 바뀐 판정 → 해석 → 주요 사건 → 전망 → 커머스 단계와 수익 배분 지도 → 핵심 지표 → 미확인·경고
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import gauge, chip, criteria_panel
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "AI는 어디까지 대신 사고, 그 돈은 누구에게 가나"
QUESTION = "에이전트 구매는 어느 단계까지 실제 거래가 됐고, 거래 한 건의 수익(수수료·광고·데이터)은 누구에게 가는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 에이전트 구매가 대규모 실거래가 된 단계는 여전히 '탐색·비교'다(Amazon Alexa for Shopping 최근 12개월 4억 명). 외부 AI 안 결제는 3월 철수 뒤 11~12월 ChatGPT Wallet과 구글 UCP 확대로 미국에서 다시 열렸지만, 블랙프라이데이 에이전트 주문은 전체의 1% 미만이다. "
            "판매자가 내는 수수료는 아직 늘지 않았고 돈은 AI 지면 광고로 흐르며, 고객 관계와 결제 정보는 판매자와 카드망에 남는다. 한국은 12월 네이버 버드(장바구니)와 카카오 비즈니스 커넥트(채팅방 주문·카카오페이 결제)가 순차 운영에 들어갔고, 네이버·쿠팡은 외부 에이전트를 막았다.")
ONE_LINE_BASIS = ["S2-I-001", "S2-M-012", "S2-I-004", "S2-I-009", "S2-I-007"]
R1_ONE_LINE = ("2026년 10월 현재 에이전트 구매가 실제 거래로 자리 잡은 단계는 '탐색·비교'까지다. 유통사 에이전트가 이를 대규모로 운영하지만(Amazon Rufus 3억 명·증분 매출 120억 달러), ChatGPT 안 결제는 전환율이 사이트의 3분의 1에 그쳐 6개월 만에 접혔다. "
               "그래서 돈은 결제 수수료(4%)보다 에이전트 안 광고로 흐르고, 고객 관계와 데이터는 유통사가 지킨다. 한국은 네이버·카카오가 자기 플랫폼 안에서 결제 단계에 먼저 다가가고 있다.")
ANSWER_ROWS = [
    ("대규모 운영", "탐색·비교. Alexa for Shopping(옛 Rufus) 최근 12개월 이용 고객 4억 명 이상, Walmart Sparky 이용 1년 새 +129%, Shopify 3분기 AI 경유 주문 3.3배(비중 미공개).", ["S2-M-021", "S2-M-016", "S2-M-014"]),
    ("정식 운영·소량", "외부 AI 안 결제. 3월 ChatGPT Instant Checkout 종료 뒤 11월 ChatGPT Wallet(미국 유료 이용자), 11~12월 구글 UCP 결제 캐나다 확대·YouTube 광고 정식 출시. 블랙프라이데이 에이전트 주문은 전체의 1% 미만.", ["S2-E-004", "S2-E-018", "S2-E-012", "S2-F-004", "S2-M-012"]),
    ("수익", "판매자 부담 수수료는 아직 늘지 않았다. Shopify는 Muse 경유 주문의 판매자 부담이 일반 주문과 같다고 했고, Meta·카카오는 요율을 정하지 않았다. 돈은 AI 지면 광고로 흐른다(Amazon 광고 3분기 196억 달러, 구글 YouTube 광고 안 결제, 네이버 성과 기반 광고 과금).", ["S2-M-015", "S2-E-019", "S2-M-022", "S2-E-012", "S2-M-020"]),
    ("고객·데이터", "판매자가 판매 당사자·반품·고객정보를 지킨다. ChatGPT Wallet은 카드망 토큰을 써 카드 정보를 넘기지 않고, Walmart는 승인 에이전트만 MCP로 받으며, 네이버·쿠팡은 승인 없는 에이전트를 막았다.", ["S2-E-018", "S2-E-021", "S2-E-015", "S2-I-009"]),
    ("한국", "12월 16일 네이버 버드(장바구니 담기, 결제는 이용자 동의)와 카카오 비즈니스 커넥트(채팅방 주문, 카카오페이 승인)가 순차 운영에 들어갔다. 네이버 쇼핑 에이전트 거래액은 3월 대비 9월 약 4배. 카톡 안 쿠팡이츠 주문은 미출시, 금융위 에이전트 결제 실증은 2027년부터.", ["S2-E-020", "S2-E-019", "S2-M-020", "S2-F-001", "S2-E-014"]),
]
# R1 대비 바뀐 판정: (항목, R1, R2, 이유, 근거 기록)
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "외부 AI 안 결제가 미국에서 다시 열렸고(ChatGPT Wallet, 구글 UCP 확대) 규모 근거(에이전트 주문 1% 미만)가 생겼다. 한국은 12월 네이버·카카오 출시와 외부 에이전트 차단이 확인됐다.",
     ["S2-E-018", "S2-E-012", "S2-M-012", "S2-E-020", "S2-E-019", "S2-E-015"]),
    ("결제 (외부 AI 안) · 글로벌", "시험", "정식 운영 (잠정)",
     "구글이 12월 10일 YouTube 광고 안 UCP 결제를 미국에서 정식 출시하고 Shopify 적격 가맹점 전체로 넓혔다. ChatGPT Wallet은 11월 13일 미국 Pro, 12월 2일 Plus로 열렸다. 거래 건수가 공개되지 않아 잠정으로 둔다.",
     ["S2-E-012", "S2-E-018", "S2-F-004"]),
    ("장바구니·선택 · 한국", "계획", "시험",
     "네이버가 12월 16일 버드 앱에서 장바구니 담기를 출시했다(친구 초대 방식 순차 확대). 닷츠도 국내 8개 플랫폼에서 장바구니까지 한다.",
     ["S2-E-020", "S2-F-002", "S2-E-022"]),
    ("결제 (유통사 앱 안) · 한국", "계획", "시험",
     "카카오가 12월 16일 채널 AI 주문과 카카오페이 결제를 잇는 비즈니스 커넥트를 14개사에 순차 적용하기 시작했다.",
     ["S2-E-019"]),
    ("포털 칩", "탐색만 대규모, 결제는 시험", "탐색만 대규모, 결제는 열렸지만 소량",
     "외부 AI 안 결제 단계가 정식 운영(잠정)으로 올라섰지만 에이전트 주문 비중은 1% 미만이다.",
     ["S2-E-012", "S2-M-012"]),
]
CHANGES_KEEP = "수익 배분 지도의 네 갈래(거래 수수료·결제·고객 관계 Hold, 광고 Split)는 R1 판정을 유지했다. 새 결제 경로도 판매자가 판매 당사자로 남고 카드망 토큰·간편결제를 쓰며, AI 쪽 수수료 매출은 공개되지 않았다."
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)
change_rows = "".join(f"""<tr><td><b>{E(k)}</b></td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<section class="changes"><h3 class="subhead">R1 대비 바뀐 판정</h3>
    <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-19)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>
    <p class="lead muted">{E(CHANGES_KEEP)}</p></section>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("AI가 대규모로 대신하는 일은 여전히 '고르기'다. Amazon의 Alexa for Shopping(옛 Rufus)은 최근 12개월 이용 고객이 4억 명을 넘었고, 미국 이용 고객은 비이용 고객보다 주문당 50% 더 쓴다. Walmart Sparky 이용은 1년 새 129% 늘었다. "
     "Shopify의 3분기 AI 경유 주문은 1년 전의 3.3배였지만 거래액 1,191억 달러 중 비중은 공개되지 않았다. Meta Muse 계정은 미국·캐나다에서 1,000만 개를 넘었으나 쇼핑 수치는 없다.",
     ["S2-M-021", "S2-M-016", "S2-M-014", "S2-M-023", "S2-I-001"]),
    ("외부 AI 안 결제는 3월 후퇴 뒤 다시 열렸다. OpenAI는 Instant Checkout을 접은 지 8개월 만인 11월 13일 ChatGPT Wallet을 내고 닷츠가 미국 유료 이용자 대신 사게 했다. 구글은 11월 캐나다 AI Mode·Gemini에 UCP 결제를 열고, 12월 10일 YouTube 광고 안 결제를 미국에서 정식 출시했다. "
     "규모는 작다. Triple Whale 집계로 블랙프라이데이 주말 Shopify 브랜드 주문 중 에이전트 주문은 약 0.016%였고, Visa는 에이전트 거래가 2027년에도 매우 작을 것이라 했다. Visa의 AI 쇼핑 벤치마크에서는 구매 과제 시도의 42.8%가 실패했다.",
     ["S2-E-004", "S2-E-018", "S2-F-004", "S2-E-012", "S2-M-012", "S2-M-013", "S2-M-019", "S2-I-005"]),
    ("판매자가 내는 수수료는 아직 늘지 않았다. OpenAI가 매긴 4% 수수료는 Instant Checkout 종료로 적용 범위가 불확실해졌고, ChatGPT Wallet 발표문에는 가맹점 수수료가 없다. Meta는 Muse 거래 수수료를 받겠다고 했지만 요율을 밝히지 않았고, Shopify는 Muse 주문의 판매자 부담이 일반 주문과 같다고 했다. 카카오도 비즈니스 커넥트 수수료를 정하지 않았다. "
     "대신 광고가 AI 지면으로 붙는다. Amazon 광고 매출은 3분기 196억 달러였고, 구글은 YouTube 광고에서 바로 결제하게 했으며, 네이버는 쇼핑 광고를 구매·거래 성과 기반 과금으로 바꾼다.",
     ["S2-M-007", "S2-E-018", "S2-M-015", "S2-E-019", "S2-M-022", "S2-E-012", "S2-M-020", "S2-I-004"]),
    ("고객 관계와 결제 정보는 판매자와 결제망에 남는다. ChatGPT Wallet은 카드망 결제 토큰을 써 가맹점과 에이전트가 카드 정보를 보지 못하고, 반품·응대는 판매자가 맡는다. Walmart는 승인 에이전트만 MCP 관문으로 받아 결제 정보를 감추고 반품을 자기 절차에 묶었다. "
     "네이버·쿠팡은 승인 없는 외부 에이전트를 막았고 G마켓·올리브영 등은 허용했다. 외부 에이전트 접근권 소송은 항소심이 '에이전트는 사용자의 대리인'이라며 가처분을 뒤집었고 본안은 계속된다.",
     ["S2-E-018", "S2-E-021", "S2-E-015", "S2-E-010", "S2-I-009", "S2-I-006"]),
    ("한국은 플랫폼 안 에이전트가 장바구니와 결제 단계에 먼저 들어갔다. 네이버 쇼핑 에이전트 거래액은 3월 대비 9월 약 4배였고, 12월 16일 버드 앱이 장바구니 담기를 시작했다. 같은 날 카카오는 채널 AI가 주문을 받고 이용자가 카카오페이로 승인하는 비즈니스 커넥트를 14개사에 순차 적용했다. "
     "외부 AI 닷츠는 국내 8개 플랫폼에서 장바구니까지만 한다. 카카오가 8월 첫 파트너로 밝힌 쿠팡이츠 주문은 아직 나오지 않았다. 금융위는 AI 에이전트 지급·이체 실증을 2027년부터 3단계로 시작하고, 금융결제원과 17개 기관은 공동 결제 프로토콜 실증 협약을 맺었다.",
     ["S2-M-020", "S2-E-020", "S2-E-019", "S2-E-022", "S2-E-011", "S2-E-014", "S2-E-017", "S2-I-007"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("11월부터 결제 경로가 다시 열렸다. OpenAI가 ChatGPT Wallet을 냈고 구글은 UCP 결제를 캐나다와 YouTube 광고로 넓혔다. 같은 시기 Walmart는 승인 에이전트에 문을 열었고 네이버·쿠팡은 막았다. "
               "12월 16일에는 네이버 버드와 카카오 비즈니스 커넥트가 같은 날 나왔다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말 기준 두 시나리오는 유지한다. 12월 마감 세부 전망 가운데 네이버 장바구니 기능은 맞았고, 카카오톡 쿠팡이츠 주문은 출시 소식 없이 마감을 앞뒀다. 구글 결제의 미국 밖 확대는 11월에 이미 맞았다. "
                 "다음 신호는 2027년 2월 Amazon 4분기 광고 실적, 네이버·카카오의 에이전트 결제 수치 공개 여부, 쿠팡의 외부 에이전트 정책이다.")
scen = sorted([r for r in recs if r["type"] == "전망" and r.get("scenario")], key=lambda r: 0 if r["scenario"] == "낙관" else 1)
scen_html = ""
for r in scen:
    cls = "opt" if r["scenario"] == "낙관" else "pes"
    ms = "".join(f'<li><time>{E(m["by"])}</time><span>{E(m["text"])}</span></li>' for m in r["milestones"])
    scen_html += f"""<article class="scen {cls}" id="{E(r['id'])}"><header><span class="sk">{E(r['scenario'])} · {'Optimistic' if cls=='opt' else 'Pessimistic'}</span><code>{E(r['id'])}</code></header>
  <p class="sstmt">{E(r['statement'])}</p><ol class="ms">{ms}</ol>
  <dl class="sdl"><div><dt>판정 시점</dt><dd>{E(r['due'])}</dd></div><div><dt>판정 방법</dt><dd>{E(r['method'])}</dd></div>
  <div><dt>전제</dt><dd>{E(r['condition'])}</dd></div><div><dt>근거</dt><dd>{tags(r['basis'])}</dd></div></dl></article>"""
sign = {}
for r in scen:
    for sp in r["signposts"]:
        d = sign.setdefault(sp["id"], {"hit": set(), "miss": set()})
        if "on_hit" in sp: d["hit"].add(sp["on_hit"])
        if "on_miss" in sp: d["miss"].add(sp["on_miss"])
def side(s): return "".join(f'<span class="side {"opt" if x=="낙관" else "pes"}">{E(x)}</span>' for x in sorted(s)) or '<span class="muted">—</span>'
details = sorted([r for r in recs if r["type"] == "전망" and not r.get("scenario")], key=lambda r: r["due"])
frows = "".join(f"""<tr id="{E(r['id'])}"><td class="stmt">{E(r['statement'])}<small>확인 방법: {E(r['method'])}</small></td>
  <td class="asof">{E(r['due'])}</td><td>{side(sign.get(r['id'],{}).get('hit',set()))}</td><td>{side(sign.get(r['id'],{}).get('miss',set()))}</td>
  <td><span class="fstat">{E(r['forecast_status'])}</span></td><td>{tags(r['basis'])}</td></tr>""" for r in details)

# 5. 커머스 단계와 수익 배분 지도 ----------------------------------
NA = '<span class="pips"><span class="lv muted">자료 없음</span></span>'
SG = ["계획", "시험", "정식 운영", "대규모 운영"]
SG_DEF = {
    "계획": "발표·로드맵만 있다.",
    "시험": "제한 지역·일부 이용자·파일럿으로 운영한다.",
    "정식 운영": "누구나 쓸 수 있다 (지역 한정이면 그 지역 기준).",
    "대규모 운영": "이용량·거래액이 공개되고, 그 단계 AI 기능 이용자 1억 명 또는 연 거래액 100억 달러 이상이다 (한국은 10분의 1).",
}
STEP_DEF = {
    "탐색·비교": "AI가 상품을 찾아 비교해 준다.",
    "장바구니·선택": "AI가 고른 상품을 장바구니에 담거나 옵션을 정한다.",
    "결제 (유통사 앱 안)": "유통사 자체 AI 안에서 주문·결제까지 끝난다.",
    "결제 (외부 AI 안)": "ChatGPT·Gemini 같은 외부 AI 화면 안에서 결제까지 끝난다.",
    "사후관리": "재주문·배송·반품·가격 추적을 AI가 맡는다.",
}
STAGE_LEAD = ("글로벌에서 대규모 운영에 이른 단계는 여전히 탐색·비교 하나다. 외부 AI 안 결제는 미국에서 정식 운영으로 올라섰지만 거래 비중은 1% 미만이라 잠정이다. "
              "한국은 12월 장바구니(네이버 버드)와 유통사 앱 안 결제(카카오 비즈니스 커넥트)가 순차 운영으로 시험 단계에 들어섰다.")
# (단계, 글로벌, 글로벌 잠정, 한국, 한국 잠정, 근거, 기록)
STAGES = [
    ("탐색·비교", "대규모 운영", False, "정식 운영", False, "Alexa for Shopping 최근 12개월 4억 명, Shopify AI 경유 주문 3분기 3.3배 / 네이버 쇼핑 에이전트 거래액 3월 대비 9월 약 4배(절대 규모 미공개)", ["S2-M-021", "S2-M-014", "S2-M-020"]),
    ("장바구니·선택", "정식 운영", False, "시험", False, "Walmart Sparky가 ChatGPT·Gemini 안에서 장바구니 동기화, Sparky 이용 +129% / 네이버 버드 장바구니 담기(친구 초대 순차 확대), 닷츠 국내 8개 플랫폼 장바구니", ["S2-E-005", "S2-M-016", "S2-E-020", "S2-E-022"]),
    ("결제 (유통사 앱 안)", "정식 운영", False, "시험", False, "Rufus 설정 가격 자동 구매 / 카카오 비즈니스 커넥트 채팅방 주문·카카오페이 결제(14개사 순차 적용), 네이버 4분기 에이전트 안 결제 시범 계획", ["S2-M-001", "S2-E-019", "S2-M-020"]),
    ("결제 (외부 AI 안)", "정식 운영", True, None, False, "구글 UCP 결제 YouTube 광고 미국 정식 출시·캐나다 확대, ChatGPT Wallet 미국 유료 이용자. 블랙프라이데이 에이전트 주문 1% 미만 / 한국은 닷츠·Gemini 모두 결제 전 단계까지", ["S2-E-012", "S2-E-018", "S2-M-012", "S2-E-022", "S2-E-016"]),
    ("사후관리", "시험", True, None, False, "Rufus 재주문·신제품 추적 설정, UCP가 사후관리까지 표준에 포함. 이용 규모 미공개", ["S2-M-001", "S2-E-002"]),
]
def tip_sg(v):
    return f"{v} — {SG_DEF[v]}"
def cell(v, pv):
    return NA if v is None else gauge(SG, v, tip_sg(v), pv)
stage_rows = "".join(f"""<div class="rung"><div class="stage"><b tabindex="0" data-tip="{E(d)} — {E(STEP_DEF[d])}">{E(d)}</b></div>
  <div class="lvcell"><span class="region">글로벌</span>{cell(g, gp)}</div>
  <div class="lvcell"><span class="region">한국</span>{cell(k, kp)}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for d, g, gp, k, kp, w, ids in STAGES)
MAP_LEAD = ("거래 한 건에서 생기는 수익과 자산을 네 갈래로 나눴다. 광고만 AI 지면으로 일부 넘어가기 시작했고(Split), 거래 수수료·결제·고객 관계는 기존 주자가 그대로 가져간다(Hold). "
            "11~12월 새 결제 경로도 판매자가 판매 당사자로 남고 카드망 토큰·간편결제를 쓰는 구조라 R1 판정을 유지했다.")
FLOW = {"Hold": "brand", "Split": "agent", "Shift": "platform"}
FLOW_DEF = {
    "Hold": ("기존 주자 유지", "AI 쪽 몫이 공개되지 않았거나 그 수익의 5% 미만이고, 기존 주자 몫의 감소가 없다."),
    "Split": ("AI와 분할", "AI 쪽 몫이 5% 이상으로 확인되거나, AI 쪽 상품이 정식 운영 중이고 매출이 공개됐다. 기존 주자 몫의 감소는 아직 확인되지 않았다."),
    "Shift": ("AI로 이동", "기존 주자의 점유율·수수료율·매출 비중이 줄어든 것이 수치로 확인되고, 그 몫이 AI 쪽으로 간 근거가 있다."),
}
def flow(v, pv):
    k, d = FLOW_DEF[v]
    return chip(v, FLOW[v], f"{v} ({k}) — {d}", pv)
# (갈래, 지금 가져가는 쪽, 판정, 잠정, 근거, 기록)
MAP = [
    ("거래 수수료", "유통사·마켓플레이스", "Hold", False, "OpenAI 4% 수수료는 Instant Checkout 종료로 범위 불확실, ChatGPT Wallet 발표문에 가맹점 수수료 없음. Meta는 Muse 수수료 요율 미공개, Shopify는 판매자 부담이 일반 주문과 같다고 밝힘. 카카오 비즈니스 커넥트 수수료 미정", ["S2-M-007", "S2-E-018", "S2-M-015", "S2-E-019"]),
    ("광고", "유통사·AI 플랫폼", "Split", True, "Amazon 광고 3분기 196억 달러(AI 지면 매출 별도 미공개), Rufus 안 광고 정식 상품화, 구글 YouTube 광고 안 UCP 결제, 네이버 성과 기반 광고 과금 전환·AI탭 광고", ["S2-M-022", "S2-E-006", "S2-E-012", "S2-M-020", "S2-E-009"]),
    ("결제", "기존 카드망·간편결제", "Hold", False, "ChatGPT Wallet은 Visa·Mastercard·Amex·Chase 결제 토큰, 구글은 Google Pay, 카카오는 카카오페이. 카드망 에이전트 거래는 건수 미공개·소량", ["S2-E-018", "S2-E-012", "S2-E-019", "S2-M-013"]),
    ("고객 관계·데이터", "유통사", "Hold", False, "판매자가 판매 당사자·반품·고객정보 유지(OpenAI·구글·카카오), Walmart는 승인 에이전트만 받고 결제 정보 비공개, 네이버·쿠팡은 승인 없는 에이전트 차단", ["S2-E-018", "S2-E-021", "S2-E-019", "S2-E-015", "S2-I-009"]),
]
map_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(k)}</b></div><div class="lvcell">{E(who)}</div>
  <div class="lvcell">{flow(d, pv)}</div><p class="why">{E(w)} {tags(ids)}</p></div>""" for k, who, d, pv, w, ids in MAP)
criteria_html = criteria_panel([
    ("구매 단계", ["단계", "AI가 맡는 일"], [[f"<b>{E(k)}</b>", E(v)] for k, v in STEP_DEF.items()]),
    ("판정 단계: 커머스 운영", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("수익 배분: 수익이 AI 쪽으로 얼마나 넘어갔나", ["판정", "뜻", "확인 기준"], [[flow(k, False), E(v[0]), E(v[1])] for k, v in FLOW_DEF.items()]),
], extra_rules=["AI 쪽은 AI 대화·답변·에이전트 지면과 그 운영자다. 누가 운영하든 AI 지면에서 생긴 수익이면 AI 쪽으로 본다.",
                "글로벌은 유통사 자체 에이전트와 외부 AI 가운데 더 앞선 쪽을 기준으로 하고, 외부 AI 안 결제는 따로 한 줄로 둔다."])
# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"S2-T1": "쇼핑 에이전트 이용 규모", "S2-T2": "AI 경유 주문·거래", "S2-T3": "에이전트 안 결제 전환",
                   "S2-T4": "에이전트 결제 거래 수", "S2-T5": "거래 수수료", "S2-T6": "AI 쇼핑 광고",
                   "S2-T7": "시장 규모 전망", "S2-T8": "한국 에이전트 커머스"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. "
                "유통사 이용·증분 매출과 네이버 배수는 회사 자체 발표이고, Shopify·Stripe의 증가율은 절대 규모가 공개되지 않았으며, 시장 규모와 Forrester 수치는 전망치라 주의 표시를 달았다.")
def fmt_val(r):
    v, u = r.get("value"), r.get("unit", "")
    if v is None: return "—"
    s = f"{v:g}" if isinstance(v, (int, float)) else str(v)
    return f"{s}{'' if u.startswith('%') else ' '}{u}"
mrows = "".join(f"""<tr id="{E(r['id'])}"><td class="ind">{E(r['indicator'])}<small>{E(INDICATOR_NAMES[r['indicator']])}</small></td>
  <td class="stmt">{E(r['statement'])} {'<span class="warn">충돌·주의</span>' if r.get('check_flags') else ''}<div class="src">{src_links(r)}</div></td>
  <td class="num">{E(fmt_val(r))}</td><td class="asof">{E(r['as_of'])}<small>{E(r['region'])}</small></td><td class="idc"><code>{E(r['id'])}</code></td></tr>""" for r in metrics)

# 7. 미확인·경고 -------------------------------------------------------
warns = [(r, "원문 미확인" if r["type"] in ("지표", "사건") and not r.get("verified") else "주의") for r in recs
         if (r["type"] in ("지표", "사건") and not r.get("verified")) or r.get("check_flags")]
wrows = "".join(f"""<tr><td><code>{E(r['id'])}</code></td><td><span class="wk">{E(k)}</span></td><td>{E(r['statement'])}</td><td class="muted">{E('; '.join(r.get('check_flags', [])))}</td></tr>""" for r, k in warns)
counts = {t: sum(1 for r in recs if r["type"] == t) for t in ("지표", "사건", "해석", "전망")}

page = f"""<title>S2 AI 커머스 R2 딥리서치 회차 · 2026-12-19</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Sales &amp; Marketing</span><span>S2 · AI Commerce</span><span>R2 딥리서치 회차 · 2026-12-19</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl></section>
  {changes_html}
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 에이전트가 결제까지 할까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>커머스 단계와 수익 배분 지도 <small>글로벌과 한국 · 누가 가져가나</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div>
    <h3 class="subhead">수익 배분 지도</h3><p class="lead">{E(MAP_LEAD)}</p>
    <div class="ladder mapgrid layers">{map_rows}</div></section>
  <section><h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2><p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th>기준 시점</th><th>기록</th></tr></thead><tbody>{mrows}</tbody></table></div></section>
  <section><h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table><thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead><tbody>{wrows}</tbody></table></div></section>
  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
        <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(S2-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(S2-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "커머스 단계와 수익 배분 지도", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '탐색만 대규모, 결제는 열렸지만 소량'
SIGNAL_GAUGE = '커머스 5단계 중 대규모 운영(글로벌)'
SIGNAL_FRONTIER = '결제 거래량'
signal = {"question": 'S2', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if r[1] == "대규모 운영"), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
