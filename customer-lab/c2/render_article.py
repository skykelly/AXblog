"""records.jsonl → 아티클 HTML (C2 R2 딥리서치 회차, 2027-01-02).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 접점별 주도권 지도 → 핵심 지표 → 미확인·경고
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import ADOPTION, adoption_tip, adoption_block, gauge, chip, criteria_panel
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "AI 시대, 고객 접점의 주인은 누구인가"
QUESTION = "고객 여정(발견·상담·판매·관계) 중 어느 접점이 AI Agent로 넘어가고 있으며, 그 접점의 주도권은 브랜드·플랫폼·고객 Agent 중 누구에게 있는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2027년 1월 현재 AI로 가장 많이 넘어간 접점은 여전히 발견과 상담이다. 발견은 플랫폼이 광고로 팔고(ChatGPT 89개국, Google AI Mode 미국 외 10개 시장, 네이버 AI탭 쇼핑 광고 시험), 상담은 고객이 직접 쓰는 범용 AI로 옮겨가고 있다(잠정). "
            "결제는 주인이 정해지지 않았지만 Amazon·Walmart는 외부 Agent에 탐색만 열거나 조건을 달고 네이버·쿠팡은 막아, 리테일러·플랫폼이 결제와 고객 데이터를 쥐는 사례가 늘었다. 관계 접점은 브랜드에 남은 것으로 보이지만 규모 근거는 없다.")
ONE_LINE_BASIS = ["C2-I-001", "C2-I-002", "C2-I-003", "C2-I-007"]
ANSWER_ROWS = [
    ("발견 → 플랫폼", "ChatGPT 광고는 10월 89개국(누적 광고주 10만 곳 이상), Google AI Mode 광고는 미국 외 10개 시장으로 넓어졌다(한국 제외). Amazon은 쇼핑 Agent 안 스폰서 프롬프트에 이어 2027년 1월 Branded Conversations를 낸다. 네이버는 AI탭 쇼핑 답변 광고를 무과금으로 시험하며 광고 문구를 AI가 쓴다.", ["C2-M-017", "C2-M-005", "C2-E-016", "C2-E-020"]),
    ("상담 → 고객 Agent (잠정)", "고객은 기업 챗봇보다 ChatGPT·Gemini 같은 범용 AI를 이용할 가능성이 약 3배 높다(절대 이용률은 비공개). 87%는 사람 상담원 연결을 필수로 본다. Gartner는 2028년까지 고객 25%가 개인 AI로 서비스 문제를 시작할 것으로 예측했다(예측치).", ["C2-M-007", "C2-M-008", "C2-M-015"]),
    ("판매 → 경합 (잠정)", "Amazon은 뮤즈 차단을 유지하고 Instinct에는 추천만 열어 결제를 Amazon 화면으로 넘겼다. Walmart는 Agent Gateway로 뮤즈를 받되 구매 이력을 주지 않았다. Perplexity 소송에서는 11-30 지방법원이 PC용 Comet의 연방 해킹법 청구를 기각했고, 접근을 막는 명령은 없다.", ["C2-E-014", "C2-E-025", "C2-E-027", "C2-E-022"]),
    ("관계 → 브랜드 (잠정)", "주문·반품·멤버십은 아직 브랜드·리테일러 몫이다. Walmart는 Agent별 구매 내역·지출 한도를 고객 계정에 둔다. Amazon 반복 구매 설정, 네이버 멤버십 혜택 추천 계획처럼 플랫폼도 들어오고 있지만 이용 규모는 공개되지 않았다.", ["C2-E-021", "C2-E-011", "C2-E-008"]),
    ("한국", "네이버·카카오는 Agent를 자사 안에 키우고(네이버 버드, 카카오 채널 AI 상담매니저 주문·결제 연동, 둘 다 12-16), 네이버·쿠팡은 외부 Agent를 막았다. 올리브영·무신사·G마켓 등은 닷츠·뮤즈와 연동했고, 피클 주간 사용자는 12월 넷째 주 314만 명이다. 카카오톡 외부 사업자 주문·결제의 일반 개시는 2026년 안에 카카오 발표로 확인되지 않았다.", ["C2-M-013", "C2-E-006", "C2-E-017", "C2-E-019", "C2-E-018", "C2-M-019", "C2-I-008"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 AI로 가장 많이 넘어간 접점은 발견과 상담이다. 발견은 플랫폼이 광고로 팔고, 상담은 고객이 직접 쓰는 범용 AI로 옮겨가고 있어(잠정) 두 곳 모두 브랜드 손을 떠나고 있다. "
               "결제는 플랫폼·리테일러·고객 Agent가 다투는 중이고, 재구매·멤버십 같은 관계 접점은 아직 브랜드에 남은 것으로 보이지만 규모 근거는 없다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "발견·상담·관계 판정은 그대로다. 판매는 경합 판정을 유지하되, Amazon·Walmart의 조건부 개방과 네이버·쿠팡의 외부 Agent 차단으로 리테일러·플랫폼이 결제를 쥐는 사례를 더했다.",
     ["C2-E-025", "C2-E-027", "C2-E-017", "C2-I-007"]),
    ("해석 · 판매 접점 (C2-I-003)", "주인 미정. 플랫폼은 AI 화면 안 결제, Amazon은 소송·약관으로 접근권 다툼", "주인 미정(중립 유지). 리테일러가 결제와 판매 주체를 자사에 두는 방식이 늘어남",
     "Amazon은 Instinct에 추천만 열고 결제를 Amazon 화면으로 넘겼고, Walmart는 Gateway에서 접근 조건을 정했다.", ["C2-E-025", "C2-E-027", "C2-I-003"]),
    ("해석 · 한국 주도권 (C2-I-005)", "네이버 에이전트 안 결제 시범 계획, 카카오 쿠팡이츠 연동 계획", "네이버·카카오 자사 Agent 출시, 외부 Agent 차단, 카카오 외부 사업자 주문·결제 개시 미확인",
     "네이버 버드·카카오 비즈니스 커넥트가 나왔고 네이버·쿠팡이 외부 Agent를 막았다. 피클 주간 사용자는 버드보다 많다.", ["C2-E-006", "C2-E-017", "C2-M-019", "C2-I-005"]),
    ("새 해석", "없음", "외부 Agent의 결제 접근 (C2-I-007, 강화) · 한국 중위권 커머스의 외부 Agent 연동 (C2-I-008, 강화)",
     "1위권 리테일러·플랫폼은 결제·데이터를 자사에 두고, 중위권 커머스는 외부 Agent와 연동했다.", ["C2-I-007", "C2-I-008"]),
    ("전망 C2-F-001 (2026년 네이버 AI탭 광고 출시)", "진행 중", "맞음 (2026-12-14 판정)", "AI탭 쇼핑 답변 광고 무과금 테스트를 출시로 인정했다.", ["C2-E-020", "C2-F-001"]),
    ("전망 C2-F-002 (2026년 카카오톡 외부 사업자 주문·결제)", "진행 중", "틀림 (2027-01-02 판정)",
     "카카오 발표문에 협력사 채널의 일반 이용자 개시일이 없고 14개사는 '연동 준비 중'으로 적혀 있다. 12-29~31 카카오 발표도 없었다.", ["C2-E-006", "C2-F-002"]),
    ("접점 지도 · 포털 칩 · 게이지", "상담은 고객 Agent, 발견은 플랫폼 · 4곳 중 2곳 얼리어답터 이상", "유지",
     "Agent 경유 거래 비중과 접점별 이용 규모 근거가 새로 확정되지 않아 단계·주도권을 바꾸지 않았다.", ["C2-M-007", "C2-M-017"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">접점별 AI 이전 단계와 주도권 판정은 R1과 같다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2027-01-02)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("발견 접점은 AI 답변 안으로 옮겨가고, 그 지면을 플랫폼이 광고로 판다. OpenAI는 2월 미국에서 ChatGPT 광고 시험을 시작해 8월 한국 등 5개 시장에 출시했고, 10월 21일 89개국으로 넓혔다(누적 광고주 10만 곳 이상). "
     "Google은 10월 28일 AI Mode 광고를 미국 외 10개 시장으로 넓혔고 한국은 대상에 없다. Amazon 광고 매출은 3분기 196억 달러로 11% 늘었고, Walmart 글로벌 광고 매출은 같은 분기(8~10월) 25% 늘었다. "
     "네이버는 12월 14일부터 AI탭 쇼핑 답변에 광고를 무과금으로 시험한다. AI가 광고 문구를 쓰고 광고주는 고치거나 끌 수 없다.",
     ["C2-E-002", "C2-E-012", "C2-M-017", "C2-M-004", "C2-M-020", "C2-E-020", "C2-I-001"]),
    ("상담 접점은 브랜드 밖으로 빠져나가고 있다. Gartner가 3,566명을 조사한 결과, 고객은 최근 서비스 상호작용에서 기업 챗봇보다 범용 AI를 이용할 가능성이 약 3배 높았고(절대 이용률은 비공개), "
     "생성형 AI 이용자의 58%는 AI에게 대신 일을 처리시킨 적이 있었다. 반면 87%는 사람 상담원 연결을 필수로 봤다. Gartner는 12월 2028년까지 고객 25%가 환불·이의 제기 같은 서비스 문제를 개인 AI로 시작할 것이라고 예측했다(예측치).",
     ["C2-M-007", "C2-M-009", "C2-M-008", "C2-M-015", "C2-I-002"]),
    ("판매 접점은 주인이 정해지지 않았지만, 리테일러가 결제를 자사에 두는 방식이 늘었다. Google·Microsoft는 AI 화면 안 결제를 열었지만 판매 주체는 리테일러로 남고, OpenAI는 3월 Instant Checkout을 판매자 체크아웃 쪽으로 돌렸다. "
     "Amazon은 9월 Meta 뮤즈를 약관으로 막았고, 12월 21일 Instinct에는 추천만 열었다. 결제는 Amazon 화면에서 하고 추천은 광고 상품을 포함한 Amazon 순위를 따른다. Walmart는 10월 Agent Gateway를 열고 11월 24일 뮤즈를 받았지만 구매 이력은 주지 않았다. "
     "Perplexity 소송에서는 11월 30일 지방법원이 PC용 Comet의 연방 해킹법 청구를 기각했고, 접근을 막는 명령은 없다.",
     ["C2-E-001", "C2-E-013", "C2-E-004", "C2-E-014", "C2-E-025", "C2-E-021", "C2-E-027", "C2-E-022", "C2-I-003", "C2-I-007"]),
    ("공개된 수치가 가장 많은 쇼핑 Agent는 플랫폼 자체 Agent다(외부 범용 AI와의 규모 비교 수치는 없다). Amazon Alexa for Shopping(옛 Rufus)은 3분기 기준 최근 12개월 이용 고객이 4억 명을 넘었고, 2025년에는 연환산 약 120억 달러의 증분 매출을 냈다. "
     "2026년 증분 매출 금액은 3분기까지 공개되지 않았다.",
     ["C2-M-001", "C2-M-002", "C2-I-004"]),
    ("한국은 대형 플랫폼이 Agent를 자사 안에 키우고 외부 Agent는 막는 쪽이다. 네이버 쇼핑 에이전트 이용자는 9월에 3월 대비 약 5배가 됐고, 12월 16일 개인 Agent 버드가 나왔다. 네이버는 12월 2일 외부 Agent 피클의 로그인을 막았고, 쿠팡은 12월 4일부터 승인 없는 Agent의 주문·결제를 금지했다. "
     "카카오는 12월 16일 카톡 채널 AI 상담매니저에 주문·카카오페이 결제를 붙이는 연동 플랫폼을 냈지만 일반 이용자 개시일은 발표하지 않았다. 올리브영·무신사·G마켓 등은 OpenAI 닷츠·Meta 뮤즈와 연동했고, 피클 주간 사용자는 12월 넷째 주 314만 명으로 버드(90만 명)보다 많다. "
     "결제 인프라는 카드사 5곳·카카오뱅크에 PG 2곳이 Visa 프로그램에 더해졌지만 소비자 대상 상용 서비스는 없다.",
     ["C2-M-013", "C2-E-017", "C2-E-006", "C2-E-019", "C2-E-018", "C2-M-019", "C2-M-011", "C2-I-005", "C2-I-006", "C2-I-008"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 외부 Agent의 접근 조건과 한국 출시가 중심이다. 10월 Walmart가 외부 Agent용 Gateway를 열었고 11월 뮤즈를 구매 이력 없이 받았다. 11월 말 Perplexity 소송에서 일부 청구가 기각됐고, 12월 Amazon은 뮤즈 차단을 유지한 채 Instinct에 추천만 열었다. "
               "한국에서는 12월 네이버·쿠팡이 외부 Agent를 막았고, 닷츠(12-03)·뮤즈(12-10)가 국내 커머스와 연동했으며, 네이버 버드와 카카오 비즈니스 커넥트(12-16)가 나왔다. 네이버는 12-14 AI탭 쇼핑 광고 시험을 시작했다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("브랜드 입장에서 2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 두 가지다. 고객 Agent의 쇼핑 접근권이 유지되는가, 그리고 한국 메신저·포털 Agent가 외부 브랜드몰에 결제를 열어주는가. "
                 "R2 시점에 네이버 AI탭 광고 출시 전망은 맞음, 2026년 안 카카오톡 외부 사업자 주문·결제 개방 전망은 틀림으로 판정됐다. R2에서 네이버 AI탭 쇼핑 광고 과금 전환, Amazon 외부 Agent 제휴(결제는 Amazon), 쿠팡 외부 Agent 불허 전망 3건을 더했다.")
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

# 5. 접점별 주도권 지도 -----------------------------------------------
LEVELS = ADOPTION
OWN = {"브랜드": "brand", "플랫폼": "platform", "고객 Agent": "agent", "경합": "contest"}
MAP_LEAD = ("AI로 가장 많이 넘어간 접점은 발견과 상담으로 둘 다 얼리어답터 단계이고, 판매와 관계는 실험 단계다. 판정은 R1과 같다. "
            "발견은 플랫폼이 광고로 쥐고, 상담은 범용 AI 이용 가능성이 기업 챗봇의 약 3배라 고객 Agent 쪽으로 본다(잠정). "
            "판매는 경합이지만 Amazon·Walmart·네이버·쿠팡이 외부 Agent에 결제를 열지 않거나 조건을 달아 리테일러·플랫폼 쪽 사례가 늘었다. Agent 경유 거래의 규모 근거가 없어 주도권은 잠정이다. 관계는 브랜드에 남은 것으로 보인다(규모 근거 없음).")
# (접점, 영문, AI 이전 정도, 잠정, 주도권 글로벌, 한국, (글로벌 잠정, 한국 잠정), 근거 설명, 기록)
MAP = [
    ("발견", "Discovery", "얼리어답터", True, "플랫폼", "플랫폼", (False, False),
     "AI를 주 쇼핑 수단으로 쓰는 소비자는 6개국 평균 14%(C1). Alexa for Shopping 최근 12개월 이용 고객 4억 명 이상. AI 답변 광고는 ChatGPT 89개국, Google AI Mode 미국 외 10개 시장(한국 제외). 한국은 네이버 AI 브리핑 광고(7월)와 AI탭 쇼핑 광고 무과금 시험(12-14~), 네이버 쇼핑 에이전트 9월 이용자 3월 대비 약 5배.", ["C2-M-001", "C2-M-017", "C2-M-005", "C2-E-007", "C2-E-020", "C2-M-013"]),
    ("상담", "Consultation", "얼리어답터", True, "고객 Agent", "브랜드", (True, True),
     "고객 서비스 상호작용에서 범용 AI를 이용할 가능성이 기업 챗봇의 약 3배(절대 이용률 비공개). AI에게 일을 대신 시켜 본 고객 58%(경험). 한국은 카카오 채널 AI 상담매니저 연동(12월), 올리브영·신세계V 자체 AI가 늘지만 이용 데이터는 없음.", ["C2-M-007", "C2-M-009", "C2-E-006", "C2-E-028", "C2-E-029", "C2-E-009"]),
    ("판매", "Commerce", "실험", True, "경합", "플랫폼", (True, True),
     "Google·Microsoft는 AI 안 결제(판매 주체는 리테일러), OpenAI는 판매자 체크아웃 쪽으로. Amazon은 뮤즈 차단 유지, Instinct에는 결제를 Amazon으로 넘기는 조건, Walmart는 Gateway로 조건 설정. 한국은 네이버 외부 Agent 로그인 차단, 쿠팡 승인 없는 주문·결제 금지, 닷츠 연동 8곳도 결제는 각 플랫폼. Agent 경유 거래 비중은 C1에서 다룬다.", ["C2-E-001", "C2-E-013", "C2-E-004", "C2-E-014", "C2-E-025", "C2-E-027", "C2-E-017", "C2-E-019"]),
    ("관계", "Relationship", "실험", True, "브랜드", "브랜드", (True, True),
     "주문·반품·멤버십은 브랜드 몫. Walmart는 Agent별 구매 내역·지출 한도를 고객 계정에 두고 뮤즈에 구매 이력을 주지 않음. Amazon 반복 구매, 네이버 멤버십 혜택 추천이 진입 중이나 이용 규모는 공개되지 않음.", ["C2-E-021", "C2-E-027", "C2-E-011", "C2-E-008"]),
]
TOUCH_DEF = {
    "발견": ("살 만한 제품·브랜드를 처음 알게 되는 일", "제품을 처음 알게 된 경로 중 AI 답변·추천의 비율"),
    "상담": ("구매 전 질문·비교·확인", "구매 전 문의 가운데 직원·콜센터·브랜드 사이트 대신 AI가 답한 비율"),
    "판매": ("주문·결제", "AI 대화나 에이전트 안에서 주문·결제된 거래의 비중"),
    "관계": ("배송 조회·반품·A/S·멤버십·재구매", "구매 후 문의와 재구매 가운데 AI가 처리한 비율"),
}
OWN_DEF = {
    "브랜드": "브랜드 자체 AI·채널에서 처리된다.",
    "플랫폼": "검색·마켓플레이스·메신저(구글·아마존·네이버·카카오)의 AI에서 처리된다.",
    "고객 Agent": "고객이 쓰는 범용 AI(ChatGPT 등)가 브랜드·플랫폼을 대신 상대한다.",
    "경합": "가장 큰 쪽이 과반이 아니거나, 두 쪽이 비슷한 규모로 확인된다.",
}
def tip_touch(t):
    d, m = TOUCH_DEF[t]
    return f"{t} — AI로 넘어가는 일: {d}. 측정: {m}."
def own(o, prov):
    return chip(o, OWN[o], f"{o} — {OWN_DEF[o]}", prov)
criteria_html = criteria_panel([
    ("판정 항목: 네 접점", ["접점", "AI로 넘어가는 일", "측정하는 것"], [[f"<b>{E(k)}</b>", E(v[0]), E(v[1])] for k, v in TOUCH_DEF.items()]),
    adoption_block("축 1. AI 이전 정도"),
    ("축 2. 주도권: 그 접점의 AI 상호작용을 누가 가져가는가", ["판정", "정의"], [[own(k, False), E(v)] for k, v in OWN_DEF.items()]),
], extra_rules=["주도권은 이용량·거래액 같은 규모 근거로 가장 큰 쪽을 정한다. 출시 발표만 있으면 잠정으로 표시한다."])
map_rows = "".join(f"""<div class="rung"><div class="stage"><b tabindex="0" data-tip="{E(tip_touch(ko))}">{E(ko)}</b><span>{E(en)}</span></div>
  <div class="lvcell"><span class="region">AI 이전 정도</span>{gauge(LEVELS, l, adoption_tip(l), lp)}</div>
  <div class="lvcell"><span class="region">주도권 · 글로벌</span>{own(g, op[0])}</div>
  <div class="lvcell"><span class="region">주도권 · 한국</span>{own(k, op[1])}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for ko, en, l, lp, g, k, op, w, ids in MAP)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"C2-T1": "플랫폼 자체 쇼핑 Agent 규모", "C2-T2": "AI 답변 내 광고", "C2-T3": "Agent 거래 프로토콜·결제망",
                   "C2-T4": "상담 접점의 AI 이용 구조", "C2-T5": "브랜드 자체 AI Agent 도입", "C2-T6": "외부 Agent 차단·허용",
                   "C2-T7": "한국 메신저·포털 커머스 Agent", "C2-T8": "리테일 미디어 매출"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문이나 주요 언론으로 확인했다. " + (f"{', '.join(empty_ind)}은 수치 기록이 없다. " if empty_ind else "") +
                "외부 Agent 차단·허용은 주요 사건(Amazon·Walmart·네이버·쿠팡)으로, 브랜드 자체 Agent 도입은 사건(올리브영·국내 리테일러)으로 추적한다. 이용자 수는 패널 추정, 성장률만 공개된 값은 규모 미확인으로 표시했다.")
def fmt_val(r):
    v, u = r.get("value"), r.get("unit", "")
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

page = f"""<title>C2 고객 접점 주도권 R2</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Future Customer Lab</span><span>C2 · Customer Experience &amp; Commerce</span><span>R2 딥리서치 회차 · 2027-01-02</span><span><a href="../../changes.html#C2">변경 이력</a></span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 고객 접점의 주인은 누가 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>접점별 주도권 지도 <small>AI 이전 정도 · 누가 쥐고 있나</small></h2><p class="lead">{E(MAP_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid">{map_rows}</div>
    <p class="frontier-note">접점 이름과 판정에 마우스를 올리거나 누르면 기준이 보입니다</p></section>
  <section><h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2><p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th>기준 시점</th><th>기록</th></tr></thead><tbody>{mrows}</tbody></table></div></section>
  <section><h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table><thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead><tbody>{wrows}</tbody></table></div></section>
  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
    <span>주도권 구분: 브랜드 = 제조사·리테일러 자체 채널, 플랫폼 = 검색·AI 서비스·마켓플레이스·메신저, 고객 Agent = 고객이 직접 고르는 범용 AI·브라우저 Agent.</span>
    <span>다음 회차: 2027년 2월 첫 토요일 순환(C 카테고리 딥리서치).</span>
    <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(C2-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(C2-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "접점별 주도권 지도", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '상담은 고객 Agent, 발견은 플랫폼'
SIGNAL_GAUGE = '고객 접점 4곳 중 AI 이전이 얼리어답터 이상'
SIGNAL_FRONTIER = '상담 → 판매'
signal = {"question": 'C2', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in MAP if r[2] != "실험"), "of": len(MAP)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(LEVELS)
signal["items"] = [[r[0], LEVELS.index(r[2]), bool(r[3])] for r in MAP if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
