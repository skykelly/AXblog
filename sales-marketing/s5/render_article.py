"""records.jsonl → 아티클 HTML (S5 R2 딥리서치 회차, 2026-12-19).
R1 보관본(article_r1.html·signal_r1.json)은 다시 만들지 않는다.
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 영역별 주도 기업과 조건 순위 → 핵심 지표 → 미확인·경고
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "영업·마케팅 AI 예산은 누가 가져가고, 무엇이 도입을 가르나"
QUESTION = "어떤 기업과 제품이 영업·마케팅 예산과 고객 접점을 확보하고 있으며, 도입 확대와 수익성을 결정하는 조건은 무엇인가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 영업·마케팅 AI 예산과 고객 접점을 가장 크게 확보한 곳은 여전히 광고 플랫폼이다. Meta의 3분기 광고 매출은 630억 달러로 26% 늘었고, AI 답변 속 광고(ChatGPT 하루 매출 연환산 30억 달러)는 이제 시작 단계다. "
            "CRM 강자는 AI 매출 수치 대신 인수로 영역을 넓히고(Salesforce의 Fin·Braze·Cresta), 고객 서비스 AI에서는 Sierra가 기업가치 300억 달러로 커졌다. "
            "도입을 가르는 조건은 여전히 성과 증명이다. 과금은 해결·행동 단위로 잘게 나뉘고, 좌석에 기대는 SaaS의 성장 전망은 낮아졌다(HubSpot 4분기 12%, Adobe ARR 약 3%).")
ONE_LINE_BASIS = ["S5-I-001", "S5-I-002", "S5-I-003", "S5-I-004", "S5-I-005", "S5-I-006"]
ANSWER_ROWS = [
    ("광고·미디어 AI", "Meta·Google이 굳혔다. Meta 3분기 광고 매출 +26%. 구글 검색 매출 증가율은 12%로 낮아졌고 AI Mode 수익화는 낮다. 한국은 네이버 광고 +5.5%, 성과형 과금 전환 예고.", ["S5-M-018", "S5-M-019", "S5-M-015", "S5-E-015"]),
    ("CRM·영업", "Salesforce는 Agentforce 연환산 매출 대신 작업 단위(분기 72억)를 공개하고 Fin·Braze·Cresta 인수로 넓힌다. HubSpot 4분기 성장 전망 12%.", ["S5-E-010", "S5-E-018", "S5-E-011", "S5-M-012"]),
    ("고객 서비스 AI", "신생 기업과 CRM이 경합. Sierra 기업가치 300억 달러·연환산 4억 달러 이상, Salesforce는 Fin 인수를 마쳤다.", ["S5-M-011", "S5-E-018"]),
    ("과금", "좌석 → 사용량 → 성과·행동. Zendesk 결과당 과금, Salesforce 외부 에이전트 행동당 0.01~0.1달러, Microsoft 작업 난이도별 크레딧.", ["S5-E-012", "S5-E-013", "S5-E-017"]),
    ("수익성 위협", "좌석에 기대는 SaaS의 성장 전망이 낮아졌다(HubSpot 4분기 12%, Adobe FY2027 ARR 약 3%). Klaviyo·Braze는 20%대 성장 유지.", ["S5-M-012", "S5-M-010", "S5-M-013"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 ---------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 영업·마케팅 AI 예산과 고객 접점을 가장 크게 확보한 곳은 광고 플랫폼이다. Meta Advantage+ 하나가 연환산 750억 달러로 Salesforce Agentforce(15억 달러)의 50배다. "
               "CRM 기존 강자는 AI 매출을 빠르게 키우지만 아직 전체 매출의 3% 수준이고, 고객 서비스 AI에서는 Sierra 같은 신생 기업이 기업가치 150억 달러로 빠르게 치고 올라온다. "
               "도입 확대를 가르는 조건은 성과 증명이며, 그래서 과금이 좌석에서 해결·성과당으로 옮겨가고 있다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "최대 승자(광고 플랫폼)와 핵심 조건(성과 증명)은 같다. Salesforce가 Agentforce 연환산 매출을 공개하지 않고 인수로 넓혔고, Sierra 기업가치가 두 배가 됐으며, 좌석 의존 SaaS의 성장 전망이 낮아져 문장을 바꿨다.",
     ["S5-E-010", "S5-E-018", "S5-M-011", "S5-M-012", "S5-M-010"]),
    ("영역별 방향", "굳어짐 1 · 경합 3 · 흔들림 1", "굳어짐 1 · 경합 3 · 흔들림 1 (유지)",
     "광고·미디어 AI는 Meta 광고 +26%로 굳어짐 유지. 구글 검색 둔화와 ChatGPT 광고 진입은 선두를 바꿀 규모가 아니다. CRM·고객 서비스는 인수와 신생 기업 성장이 함께 진행돼 경합 유지.",
     ["S5-M-018", "S5-M-019", "S5-M-016", "S5-M-011", "S5-E-018"]),
    ("조건 순위", "① 성과 증명 ② 성과당 과금 ③ 기존 상품 내장 ④ 좌석 과금 약화 ⑤ 신생 기업의 속도", "같음 (유지)",
     "좌석 과금 약화가 시장 평가에서 실적 전망으로 옮겨 왔지만, 성과 증명과 성과당 과금을 넘을 만큼 여러 영역에서 수치로 확인되지는 않았다.",
     ["S5-M-012", "S5-M-010", "S5-M-013", "S5-E-012"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(b)}</td><td>{E(a)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, b, a, w, ids in CHANGES)


# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("영업·마케팅 AI의 돈은 여전히 광고 플랫폼으로 가장 많이 간다. Meta의 3분기 광고 매출은 630억 달러로 26% 늘었고, 광고 노출은 10%, 광고당 가격은 14% 올랐다. 7월 분기 Advantage+는 연환산 750억 달러였다. "
     "dentsu는 2027년 상위 12개 시장 광고비의 75%가 알고리즘 구동 매체로 집행될 것으로 봤다. AI 답변 속 광고는 이제 시작 단계다. ChatGPT 광고는 하루 매출 연환산 30억 달러이고, 구글은 AI Mode의 수익화가 아직 낮다고 밝혔다.",
     ["S5-M-018", "S5-M-001", "S5-M-020", "S5-M-016", "S5-M-019", "S5-I-001"]),
    ("CRM 기존 강자는 AI 영역을 인수로 넓힌다. Salesforce는 9월 Fin(구 Intercom) 인수를 마쳤고 10~11월 Braze(약 57억 달러)·Cresta 인수를 발표했다. 12월 실적에서는 Agentforce 연환산 매출 대신 에이전트 작업 단위(분기 72억)를 공개했다. "
     "ServiceNow는 올해 AI 계약가치 목표를 10억 달러에서 17억 달러로 올렸다. HubSpot은 3분기 17% 성장했지만 4분기 전망을 12%로 낮췄다.",
     ["S5-E-018", "S5-E-011", "S5-E-014", "S5-E-010", "S5-M-021", "S5-M-012", "S5-I-002"]),
    ("고객 서비스 AI는 신생 기업과 기존 강자가 가장 치열하게 맞붙는 영역이다. Sierra는 11월 17억 5천만 달러를 유치해 기업가치 300억 달러가 됐고, 회사가 밝힌 연환산 매출은 4억 달러 이상이다. "
     "Fin은 고객 3만 곳 이상, 평균 해결률 76%다. 한국에서는 채널톡이 ARR 500억 원, AI 상담 에이전트의 월평균 해결 130만 건을 밝혔다.",
     ["S5-M-011", "S5-E-018", "S5-M-017", "S5-I-003"]),
    ("과금은 좌석에서 사용량을 거쳐 성과·행동 단위로 잘게 나뉜다. Zendesk는 11월 AI가 해결한 건·완료한 작업에만 과금하는 플랫폼을 냈다. Salesforce는 외부 AI 에이전트의 데이터 접근에 행동당 0.01~0.1달러를 매기기로 했고, Microsoft는 2027년 1월부터 작업 난이도별 크레딧을 적용한다. "
     "네이버도 광고 과금을 클릭·키워드에서 구매·거래 성과 중심으로 바꾸겠다고 밝혔다.",
     ["S5-E-012", "S5-E-013", "S5-E-017", "S5-E-015", "S5-I-004"]),
    ("좌석 과금 약화 우려는 시장 평가에서 실적 전망으로 옮겨 왔다. Adobe는 2027회계연도 ARR 증가율을 약 3%로 제시했고, AI-first 매출은 4억 5천만 달러 이상으로 3배 넘게 늘었다. "
     "반면 Klaviyo(25%)·Braze(24%)·ServiceNow 구독 매출(21%)은 20%대 성장을 유지했고, Sprinklr는 매출이 2% 줄었다. 한국은 3분기 네이버 광고 매출이 5.5%, 카카오 톡비즈 광고형 매출이 11% 늘었고, 네이버는 AI 투자로 영업이익이 20.9% 줄었다.",
     ["S5-M-010", "S5-M-013", "S5-M-021", "S5-M-015", "S5-I-005", "S5-I-007", "S5-I-008"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("9~12월에는 기존 강자의 인수와 과금 개편이 이어졌다. Salesforce는 Fin 인수를 마치고 Braze·Cresta 인수를 발표했고, 12월 실적에서는 Agentforce 연환산 매출 대신 작업 단위를 공개했다. "
               "Zendesk·Salesforce·Microsoft가 결과·행동·난이도 단위 과금을 내놓았고, 네이버는 성과형 광고 전환을 예고했다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말 기준 두 시나리오는 유지한다. 세부 전망 6개 중 2개가 맞았고(Zendesk 해결당 과금, Sierra 연환산 3억 달러), 2개는 회사가 지표를 공개하지 않거나 정의를 바꿔 판정 불가가 됐다. "
                 "다음 신호는 IGV 연말 종가, 2월 Meta 4분기 실적, 6월 Adobe 2분기 ARR, ChatGPT 광고 매출이다.")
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

# 5. 영역별 주도 기업과 조건 순위 -----------------------------------
MAP_LEAD = ("영업·마케팅 AI를 다섯 영역으로 나누고, 영역마다 지금 예산과 고객 접점을 가장 많이 확보한 기업·제품과 그 자리의 방향(굳어짐·경합·흔들림)을 판정했다.")
OWN = {"굳어짐": "brand", "경합": "contest", "흔들림": "agent"}
MAP = [
    ("광고·미디어 AI", "Meta·Google (한국: 네이버)", "굳어짐", "Meta 3분기 광고 매출 630억 달러(+26%), 7월 분기 Advantage+ 연환산 750억 달러. 구글 검색 증가율 12%로 둔화, AI Mode 수익화 낮음. ChatGPT 광고는 하루 매출 연환산 30억 달러로 진입. 네이버 광고 +5.5%", ["S5-M-018", "S5-M-001", "S5-M-019", "S5-M-016", "S5-M-015"]),
    ("CRM·영업", "Salesforce·HubSpot·Microsoft", "경합", "Salesforce는 Agentforce 수치 대신 작업 단위 공개, Braze 인수 발표. HubSpot 4분기 전망 12%. ServiceNow AI 계약가치 목표 17억 달러", ["S5-E-010", "S5-E-011", "S5-M-012", "S5-M-021"]),
    ("고객 서비스 AI", "Sierra 등 신생 기업 vs CRM", "경합", "Sierra 기업가치 300억 달러·연환산 4억 달러 이상. Salesforce Fin 인수 완료·Cresta 인수 발표, Zendesk 결과당 과금. 한국 채널톡 ARR 500억 원", ["S5-M-011", "S5-E-018", "S5-E-014", "S5-E-012", "S5-M-017"]),
    ("마케팅 콘텐츠", "Adobe vs 광고 플랫폼 내장 도구", "흔들림", "Adobe FY2027 ARR 증가 전망 약 3%, AI-first 매출 4억 5천만 달러 이상. 마케팅 자동화는 Klaviyo 25%·Braze 24% 성장, Sprinklr -2%", ["S5-M-010", "S5-M-013", "S5-M-001"]),
    ("AI 검색 노출 측정", "Profound 등 신생 기업", "경합", "새로 생긴 영역. Profound 기업가치 10억 달러, 고객 700곳 이상. 2월 이후 새 수치 없음", ["S5-E-003"]),
]
map_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(k)}</b></div><div class="lvcell">{E(who)}</div>
  <div class="lvcell"><span class="own {OWN[d]}">{E(d)}</span></div><p class="why">{E(w)} {tags(ids)}</p></div>""" for k, who, d, w, ids in MAP)
FACTOR_LEAD = ("도입 확대와 공급자 수익성을 가르는 조건을 영향 크기 순으로 놓았다. 순위는 여러 영역에 걸치는지와 이미 수치로 나타났는지를 기준으로 매겼다.")
FCLS = {"제약": "agent", "촉진": "brand", "중립": "contest"}
FACTORS = [
    (1, "제약", "성과 증명", "마케팅 예산은 매출의 7.8%로 그대로, AI 준비된 조직 30%. HubSpot 신규 Pro 이상 고객 중 에이전트 사용 20%", ["S5-M-008", "S5-M-012", "S5-I-006"]),
    (2, "촉진", "성과당 과금", "HubSpot·Salesforce·Sierra에 이어 Zendesk 결과당 과금. 성과 과금을 쓰는 Sierra는 연환산 4억 달러 이상", ["S5-M-004", "S5-E-012", "S5-M-011", "S5-I-004"]),
    (3, "촉진", "기존 상품에 내장", "광고 플랫폼 AI는 별도 구매 없이 확산(Meta 광고 +26%), dentsu는 2027년 상위 12개 시장 광고비 75%가 알고리즘 구동으로 봄. CRM은 인수로 AI를 묶음", ["S5-M-018", "S5-M-020", "S5-E-018"]),
    (4, "제약", "좌석 과금 약화", "HubSpot 4분기 전망 12%, Adobe FY2027 ARR 약 3%. Salesforce·Microsoft는 행동·작업 단위 과금을 도입", ["S5-M-012", "S5-M-010", "S5-E-013", "S5-E-017", "S5-M-006"]),
    (5, "중립", "신생 기업의 속도", "Sierra 기업가치 6개월 새 150억→300억 달러. 기존 강자는 인수로 대응(Fin·Cresta). 시장 전체로는 도입 촉진", ["S5-M-003", "S5-M-011", "S5-E-018", "S5-E-014"]),
]
factor_rows = "".join(f"""<tr><td class="num">{n}</td><td><span class="own {FCLS[k]}">{E(k)}</span></td><td class="tgt">{E(f)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for n, k, f, w, ids in FACTORS)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"S5-T1": "광고 플랫폼 AI 매출", "S5-T2": "CRM AI 매출", "S5-T3": "AI 네이티브 가치·매출",
                   "S5-T4": "과금 방식", "S5-T5": "도입 고객 수", "S5-T6": "기존 SaaS 성장·가치",
                   "S5-T7": "마케팅 예산 중 AI", "S5-T8": "한국 영업·마케팅 AI 시장"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. "
                "비상장사 기업가치·매출은 회사 발표·투자 보도 기준이다. 구글 검색 매출 금액, ServiceNow AI 계약가치처럼 보도 기준이거나 정의가 다른 값은 확인 표시를 달았다.")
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

page = f"""<title>S5 영업·마케팅 AI 시장 R2 딥리서치 회차 · 2026-12-19</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Sales &amp; Marketing</span><span>S5 · Market, Competition &amp; Economics</span><span>R2 딥리서치 회차 · 2026-12-19</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl></section>
  <section><h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead">한 줄 답 문장은 바뀌었고, 영역별 방향과 조건 순위는 R1 판정을 유지한다.</p>
    <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1</th><th>R2</th><th>이유</th></tr></thead><tbody>{change_rows}</tbody></table></div></section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 누가 예산을 가져갈까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>영역별 주도 기업과 조건 순위 <small>누가 예산을 가져가나 · 무엇이 도입을 가르나</small></h2><p class="lead">{E(MAP_LEAD)}</p>
    <div class="ladder mapgrid layers">{map_rows}</div>
    <h3 class="subhead">도입 확대·수익성 조건 순위</h3><p class="lead">{E(FACTOR_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th style="white-space:nowrap">순위</th><th>방향</th><th>조건</th><th>근거</th></tr></thead><tbody>{factor_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(S5-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(S5-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "영역별 주도 기업과 조건 순위", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '광고 플랫폼만 굳어짐'
SIGNAL_GAUGE = '영역 5개 중 주도 기업이 굳어진 곳'
SIGNAL_FRONTIER = 'CRM·고객 서비스'
signal = {"question": 'S5', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in MAP if r[2] == "굳어짐"), "of": len(MAP)}
# 포털 띠 대신 글자
signal["kind"] = "text"
signal["text"] = " · ".join(f"{k} {sum(1 for r in MAP if r[2] == k)}" for k in ("굳어짐", "경합", "흔들림") if any(r[2] == k for r in MAP))
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
