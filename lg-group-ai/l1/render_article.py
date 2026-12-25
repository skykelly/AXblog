"""records.jsonl → 아티클 HTML (L1 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 수요 확보 단계와 계약 원장 → 핵심 지표 → 미확인·경고
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import gauge, chip, criteria_panel
L_RULE = "단계를 올리려면 회사 공식 발표, 공시, 고객사 발표 중 하나가 필요하다. 출처를 밝히지 않은 언론 보도만 있으면 잠정으로 둔다."
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "LG는 AI 데이터센터 수요를 어디까지 계약과 매출로 잡았나"
QUESTION = "LG는 AI 데이터센터의 냉각·전력·구축·운영 수요를 어떤 제품과 계약으로 확보하고 있으며, 그 수요는 계약·매출로 어디까지 확인되는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 LG는 냉각·전력·구축·운영 네 제품군에서 AI 데이터센터 수요를 '계약' 단계까지 확보했고, GPU 인프라도 계열사 계약(2,349억 원)으로 계약 단계에 들어섰다(공시 원문 미확인, 잠정). "
            "LG전자 냉각 수주는 3분기 누적 3조 원을 넘었고(Air Control Concept 5GW 칠러 장기 계약 포함), LG에너지솔루션은 빅테크와 첫 BESS 직접 공급 계약을 맺었으며, LG CNS는 LG전자·LG에너지솔루션과 함께 자카르타 30MW급 AI 데이터센터를 완공했다. "
            "그러나 AI 데이터센터 매출을 따로 공개한 곳은 아직 없다. 삼송 구축 매출은 LG CNS AI·클라우드 매출에 섞여 반영되기 시작했고, 파주 AIDC 1동은 2027년 6월 준공 예정이며, CDU는 인증만 있고 공급 계약은 없다.")
ONE_LINE_BASIS = ["L1-I-001", "L1-I-002", "L1-I-003", "L1-I-005", "L1-I-006", "L1-I-009", "L1-E-018"]
ANSWER_ROWS = [
    ("냉각 (LG전자)", "계약·고객 공개. 3분기 누적 수주 3조 원 초과, Air Control Concept 5GW 칠러 장기 공급(금액·기간 미공개), 미국 버지니아 칠러 공장 2027년 상반기 생산 목표. CDU는 NVIDIA DSX Ready 인증과 4MW급 인증 추진 단계로, 공급 계약은 없다. 냉각 매출은 미분리.", ["L1-M-010", "L1-E-010", "L1-E-020", "L1-E-013", "L1-E-022"]),
    ("전력·ESS (LG에너지솔루션)", "계약·AI 데이터센터 고객 비공개. 3분기 빅테크와 첫 BESS 직접 공급 계약(고객·물량 미공개). 이름이 공개된 계약은 전력회사 DTE에너지 6GWh. ESS 수주잔고 약 160GWh, 데이터센터 비중과 ESS 매출은 미공개.", ["L1-E-015", "L1-E-025", "L1-M-014", "L1-M-003"]),
    ("구축 (LG CNS)", "계약, 매출 반영 시작. 상반기 DBO 수주 1조 원 이상, 자카르타 1단계 30MW급 완공(발주 KMG). 삼송 구축 매출이 3분기 AI·클라우드 매출(9,615억 원)에 반영되기 시작했지만 따로 공개되지 않는다.", ["L1-M-005", "L1-E-016", "L1-M-017"]),
    ("운영 (LG CNS·LG유플러스)", "계약. LG유플러스 AIDC 매출 3분기 1,317억 원(기존 IDC 임대 포함). 파주 1동만 본계약, 2027년 6월 준공 예정, 2~4동은 수요 확인·투자 승인 단계. 네이버클라우드 9년 6,034억 원.", ["L1-M-012", "L1-E-017", "L1-E-019", "L1-M-006"]),
    ("GPU 인프라 (LG CNS)", "계약(잠정). LG AI연구원 학습 인프라 계약 2,349억 원(2026-11 ~ 2029-09, 계열사 간 계약, 공시 원문 미확인). 외부 고객 GPU 클라우드 계약은 확인되지 않는다.", ["L1-E-018", "L1-M-008"]),
    ("협의 단계", "Microsoft와는 냉각·전력·IT 공급 기회 탐색(주문·금액 미공개). LG유플러스는 외부 DBO 2~3건 협의, LG전자는 GS건설·GRC와 액침냉각 MOU.", ["L1-E-012", "L1-E-028", "L1-E-023"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 LG는 냉각·전력·구축·운영 네 제품군 모두에서 AI 데이터센터 수요를 '계약' 단계까지 확보했다. LG전자 북미 5GW 칠러 장기 계약과 냉각 수주 6,000억 원 이상, LG에너지솔루션 ESS 수주 3조 원(하이퍼스케일러 AI 데이터센터 포함), LG CNS DBO 수주 1조 원 이상, 네이버클라우드 6,034억 원 입주 계약이다. "
               "그러나 AI 데이터센터 매출로 따로 확인된 것은 아직 없다. 냉각·ESS 매출은 기존 사업에 섞여 있고, 파주 AIDC는 2027년 가동이다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "냉각 수주가 6,000억 원 이상에서 3분기 누적 3조 원 초과로 늘었고, 빅테크 BESS 직접 계약, 자카르타 완공(계열사 공동 참여), 삼송 구축 매출 반영 시작, GPU 인프라 계약이 더해졌다. 'AI 데이터센터 매출 분리 공개 없음' 판정은 그대로다.",
     ["L1-M-010", "L1-E-015", "L1-E-016", "L1-M-017", "L1-E-018"]),
    ("GPU 클라우드 · 수요 확보 단계", "발표·전시", "계약 (잠정)",
     "LG CNS가 LG경영개발원과 GPU·스토리지 공급과 구축·운영을 포함한 2,349억 원 계약을 맺었다고 두 언론이 공시를 근거로 보도했다. 공시 원문을 열지 못했고 그룹 계열사 간 계약이라 잠정으로 둔다.",
     ["L1-E-018"]),
    ("GPU 클라우드 · 고객 공개", "해당 없음", "고객 공개 (계열사)", "계약 상대(LG경영개발원 LG AI연구원)가 공개됐다. 외부 고객 계약은 아직 없다.", ["L1-E-018"]),
    ("포털 칩 · 게이지", "4개 제품군 계약 단계 · 5개 중 4개", "5개 제품군 계약 단계 · 5개 중 5개 (1개 잠정)", "GPU 클라우드 단계를 올린 결과다.", ["L1-E-018"]),
    ("해석 · One LG 패키지", "외부 고객 대상 패키지 수주는 확인되지 않음", "자카르타에서 외부 고객 사례 확인",
     "자카르타 AI 데이터센터(발주 KMG)에 LG CNS 설계·구축, LG전자 공조, LG에너지솔루션 배터리가 함께 들어갔다(단정반증).", ["L1-E-016", "L1-I-006"]),
    ("해석 · 운영 매출 시점", "매출은 2027년부터", "기존 데이터센터 매출은 있음, AI 전용 시설 매출은 2027년부터",
     "LG유플러스가 기존 IDC 임대를 포함한 AIDC 매출(3분기 1,317억 원)을 따로 공개하고 있다(누락정정).", ["L1-M-012", "L1-I-004"]),
    ("전망 L1-F-002 (2026년 냉각 수주 1조 원)", "진행 중", "맞음 (2026-12-17 판정)", "3분기 누적 수주가 3조 원을 넘었다.", ["L1-M-010", "L1-F-002"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">냉각·전력·구축·운영 네 제품군의 단계(계약)와 고객 공개 표시는 유지했다. 구축의 삼송 매출과 운영의 AIDC 매출은 AI 데이터센터 매출로 따로 공개된 값이 아니어서 '공급·매출'로 올리지 않았다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("냉각은 수주 규모가 가장 빠르게 커진 영역이다. LG전자의 AI 데이터센터 냉각 수주는 2026년 상반기 6,000억 원 이상에서 3분기 누적 3조 원 초과로 늘었다. 이 안에는 10월 북미 Air Control Concept과 맺은 총 5GW 규모(영문 자료는 5GW 초과)의 공랭식 칠러 장기 공급 계약이 들어 있고, 금액과 기간은 공개되지 않았다. "
     "같은 시기 LG전자는 미국 버지니아주 윈저에 칠러 공장을 짓고 2027년 상반기 생산을 목표로 한다고 밝혔다. 투자액은 10월 1일 자료에서 1,500억 원, 10월 28일 자료에서 2,200억 원으로 다르다. ES사업본부 1~9월 설비투자는 1,927억 원으로 1년 전의 약 2.7배다. "
     "다만 냉각 매출은 ES사업본부(3분기 매출 2조 1,736억 원, 영업이익 872억 원) 안에 섞여 따로 공개되지 않는다.",
     ["L1-M-001", "L1-M-010", "L1-E-010", "L1-E-020", "L1-E-014", "L1-M-013", "L1-M-011", "L1-I-001"]),
    ("CDU는 인증이 쌓였지만 계약은 나오지 않았다. NVIDIA 인증은 7월 일부 모델에서 9월 DSX Ready 대용량 모델(2.5MW와 2.6MW 표기가 함께 있음)로 넓어졌고, 4MW급 인증도 추진 중이라고 보도됐다. Air Control Concept과도 CDU는 협의 단계다. "
     "LG전자가 후원한 IDC 설문에서 미국 데이터센터 운영자의 39%는 새 냉각 공급사 검증에 1년 넘게 걸린다고 답했다. 액침냉각은 GS건설·GRC와의 MOU 단계다.",
     ["L1-E-011", "L1-E-013", "L1-E-022", "L1-E-010", "L1-E-024", "L1-E-023", "L1-I-009"]),
    ("전력·ESS는 계약이 늘었지만 AI 데이터센터 고객은 여전히 드러나지 않는다. LG에너지솔루션은 3분기에 빅테크와 첫 BESS 직접 공급 계약을 맺었지만 고객명·물량·금액을 밝히지 않았다. 이름이 공개된 계약은 5월 AI 데이터센터 사업을 하는 전력회사 DTE에너지와 맺은 6GWh다. "
     "3분기 말 ESS 수주잔고는 약 160GWh, 출하량은 전분기보다 60% 넘게 늘었지만 데이터센터 비중과 출하 규모는 공개되지 않았다. 북미 ESS 생산능력은 2026년 말 50GWh 이상, 2027년 말 70GWh 이상이 목표다.",
     ["L1-E-015", "L1-E-025", "L1-M-014", "L1-M-004", "L1-M-016", "L1-I-002"]),
    ("구축과 운영에서는 매출 반영이 시작됐지만 AI 데이터센터 매출로 따로 공개되지는 않는다. LG CNS는 11월 자카르타 AI 데이터센터 1단계(30MW급)를 완공했고, 3분기부터 삼송 AI 데이터센터 구축 매출이 AI·클라우드 매출(9,615억 원, 전체의 약 58%)에 반영되기 시작했다. 외부 고객용 데이터센터는 약 350MW를 운영 중이라고 밝혔다. "
     "LG유플러스 AIDC 매출은 3분기 1,317억 원(27.7% 증가)이지만 기존 IDC 임대를 포함한다. 파주 AIDC는 1동(50MW)만 고객과 본계약을 맺었고 2027년 6월 준공 예정이며, 2~4동은 수요 확인과 투자 승인(합계 한도 2조 7,535억 원) 단계다. "
     "LG CNS는 LG AI연구원 학습 인프라 계약 2,349억 원으로 GPU 인프라 공급·운영 계약을 처음 맺었지만, 그룹 계열사 간 계약이다.",
     ["L1-E-016", "L1-M-017", "L1-M-018", "L1-M-012", "L1-E-017", "L1-E-019", "L1-E-018", "L1-I-003", "L1-I-004", "L1-I-005"]),
    ("계열사 묶음 수주는 외부 고객 사례가 처음 확인됐다. 자카르타 AI 데이터센터(발주 KMG)에 LG CNS 설계·구축, LG전자 공조, LG에너지솔루션 배터리가 함께 들어갔다. 9월 DCWA 2026에서도 세 계열사가 냉각·배터리·모듈형 데이터센터를 함께 전시했다. "
     "Microsoft와는 9월 사장단 파트너십 이후 주문·금액이 공개되지 않았다. 경쟁사는 더 빨리 커지고 있다. Vertiv의 3분기 매출은 약 43억 달러(61% 증가)로 LG전자 ES사업본부 전체보다 크고 유기적 수주는 두 배 넘게 늘었으며, Schneider Electric도 데이터센터 수요가 세 자릿수 증가율이라고 밝혔다.",
     ["L1-E-016", "L1-E-021", "L1-I-006", "L1-E-012", "L1-I-007", "L1-M-019", "L1-M-020", "L1-I-008"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 수주 확대와 완공이 중심이다. 10월 LG전자가 Air Control Concept과 5GW 칠러 장기 계약을 맺고 미국 버지니아 칠러 공장 계획을 발표했다. 11월에는 LG CNS가 자카르타 AI 데이터센터 1단계를 계열사와 함께 완공했고, LG에너지솔루션이 빅테크와 첫 BESS 직접 공급 계약을 공개했으며, LG유플러스가 파주 AIDC 4동 투자를 승인했다. "
               "12월에는 LG CNS가 LG AI연구원 학습 인프라 계약 2,349억 원을 맺었다. CDU는 4MW급 인증 추진 보도 외에 공급 계약 발표가 없다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 계약이 매출로 확인되는지(냉각 매출 1조 원, 파주 AIDC 가동과 고객 확보), 그리고 계열사가 함께 들어간 해외 수주가 이어지는지다. "
                 "R2 시점에 2026년 냉각 수주 1조 원 전망(L1-F-002)은 맞음으로 판정됐고, 2026년 말 CDU 계약 공개 전망(L1-F-001)은 12월 26일까지 충족되지 않았다(12-31 마감 뒤 판정). R2에서 버지니아 공장 가동, 2027년 말까지 CDU 계약, 파주 1동 준공 전망 3건을 더했다.")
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

# 5. 제품군별 수요 확보 단계와 계약 원장 ----------------------------
SG = ["발표·전시", "실증·협의", "계약", "공급·매출"]
SG_DEF = {
    "발표·전시": "제품·솔루션 발표, 전시, MOU, 투자·구축 계획.",
    "실증·협의": "특정 고객과의 PoC·인증·공급 협의가 공식 확인됐다.",
    "계약": "공급·수주 계약이 공시나 공식 발표로 확인됐다 (규모나 고객 중 하나 이상 공개).",
    "공급·매출": "AI 데이터센터 매출이 따로 공개됐다.",
}
STAGE_LEAD = ("냉각·전력·구축·운영 네 제품군이 계약 단계에 있고, GPU 인프라는 계열사 계약으로 계약 단계에 들어섰다(잠정). AI 데이터센터 매출을 따로 공개한 제품군은 아직 없다. "
              "구축(삼송 구축 매출이 AI·클라우드 매출에 반영)과 운영(기존 IDC 포함 AIDC 매출)은 매출이 나오지만 AI 데이터센터 매출로 분리되지 않아 '공급·매출'로 올리지 않았다.")
CUST = {"고객 공개": "brand", "고객 일부 공개": "platform", "고객 비공개": "agent", "해당 없음": "contest"}
CUST_DEF = {"고객 공개": "계약 상대 이름이 공개됐다.", "고객 일부 공개": "일부 계약만 상대가 공개됐다.",
            "고객 비공개": "상대가 공개된 계약이 없다.", "해당 없음": "아직 계약 전이다."}
# (제품군, 단계, 잠정, 고객 공개, 근거, 기록)
STAGES = [
    ("냉각 (LG전자)", "계약", False, "고객 공개", "Air Control Concept 5GW 장기 공급, 3분기 누적 수주 3조 원 초과. CDU는 인증 단계, 냉각 매출 미분리", ["L1-M-010", "L1-E-010", "L1-E-013"]),
    ("전력·ESS (LG에너지솔루션)", "계약", False, "고객 비공개", "빅테크 BESS 직접 계약(고객 비공개), 하이퍼스케일러 AI 데이터센터 프로젝트 포함 수주. 공개된 DTE에너지 6GWh는 전력회사 계약으로 AI 데이터센터 전용 여부 미공개", ["L1-E-015", "L1-M-003", "L1-E-025"]),
    ("구축·DBO (LG CNS)", "계약", False, "고객 일부 공개", "상반기 DBO 수주 1조 원+, 자카르타 1단계 완공(발주 KMG). 삼송 구축 매출 반영 시작, 금액 미분리", ["L1-M-005", "L1-E-016", "L1-M-017"]),
    ("운영·코로케이션 (LG CNS·U+)", "계약", False, "고객 일부 공개", "네이버클라우드 6,034억 원(2035년까지), 파주 1동 본계약(고객 비공개, 2027년 6월 준공 예정). AIDC 매출은 기존 IDC 포함", ["L1-M-006", "L1-E-017", "L1-M-012"]),
    ("GPU 클라우드 (LG CNS·U+)", "계약", True, "고객 공개", "LG AI연구원 학습 인프라 계약 2,349억 원(계열사 간, 공시 원문 미확인). 외부 고객 계약은 미확인", ["L1-E-018", "L1-M-008"]),
]
def tip_sg(v):
    return f"{v} — {SG_DEF[v]}"
def side(c, pv=False):
    return chip(c, CUST[c], f"{c} — {CUST_DEF[c]}", pv)
stage_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(d)}</b></div>
  <div class="lvcell">{gauge(SG, st, tip_sg(st), pv)}</div>
  <div class="lvcell">{side(c)}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for d, st, pv, c, w, ids in STAGES)
criteria_html = criteria_panel([
    ("판정 단계: 수요 확보", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시: 고객 공개 정도", ["판정", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
], extra_rules=[L_RULE])
LEDGER_LEAD = "확인된 계약을 한 줄씩 기록했다. 규모·기간이 공개되지 않은 항목은 미공개로 두고, 계획·협의 단계는 상태 칸에 따로 표시했다."
LEDGER = [
    ("LG전자", "Air Control Concept (북미)", "AI 데이터센터 칠러 장기 공급 (CDU 협의 중)", "총 5GW (영문 자료 5GW 초과), 금액 미공개", "2026-10 체결, 기간 미공개, 순차 공급", ["L1-E-010"]),
    ("LG에너지솔루션", "빅테크 (비공개)", "BESS 직접 공급 (전력망 연계 없는 BTM 방식)", "미공개", "2026 3분기 체결", ["L1-E-015"]),
    ("LG에너지솔루션", "하이퍼스케일러 AI 데이터센터 프로젝트 (비공개)", "ESS", "미공개 (상반기 ESS 수주 3조 원+에 포함)", "2026 상반기 수주", ["L1-M-003"]),
    ("LG에너지솔루션", "DTE에너지 (미국 전력회사)", "ESS 배터리 공급", "총 6GWh, 금액 미공개", "2026-05 체결 (기준선)", ["L1-E-025"]),
    ("LG CNS (+LG전자 공조, LG에너지솔루션 배터리)", "KMG (시나르마스·한국투자리얼에셋운용 합작)", "자카르타 AI 데이터센터 설계·구축", "1단계 30MW급, 약 1,000억 원 보도. 확장 규모 220MW·400MW 상충", "2026-11 1단계 완공, 임차 고객 비공개", ["L1-M-005", "L1-E-016"]),
    ("LG CNS", "네이버클라우드", "삼송 데이터센터 입주", "6,034억 원", "2026-07 ~ 2035-05", ["L1-E-004"]),
    ("LG CNS", "LG경영개발원 (LG AI연구원)", "파운데이션 모델 학습용 GPU·스토리지 공급, 인프라 구축·운영", "2,349억 원 (부가세 별도)", "2026-11-18 ~ 2029-09-30, 계열사 간 계약, 공시 원문 미확인", ["L1-E-018"]),
    ("LG유플러스", "비공개", "파주 AIDC 1동 50MW", "미공개 (1동 투자 한도 6,156억 원)", "본계약, 2027-06 준공 예정", ["L1-E-017", "L1-E-019"]),
    ("LG유플러스", "비공개", "파주 AIDC 2~4동", "미공개 (투자 한도 2·3동 1조 3,489억 원, 4동 7,890억 원)", "수요 확인·투자 승인, 본계약 미체결", ["L1-E-017", "L1-E-019"]),
    ("LG유플러스", "자산운용사 등 (비공개)", "외부 데이터센터 DBO 2~3건", "미공개", "협의 단계", ["L1-E-028"]),
    ("LG전자", "GS건설·GRC", "액침냉각 표준 설계·통합 솔루션 개발", "금액 없음", "2026-10 MOU, 공급 계약 아님", ["L1-E-023"]),
    ("LG 계열사", "Microsoft", "냉각·전력·IT 인프라 공급 기회 탐색", "미공개", "2026-09 사장단 파트너십, 공급 계약 미확인", ["L1-E-001", "L1-E-012"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: 다섯 제품군 모두 '계약' 단계(GPU 클라우드는 잠정), AI 데이터센터 매출로 따로 확인된 제품군은 아직 없다."

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L1-T1": "냉각 수주", "L1-T2": "냉각 사업 규모", "L1-T3": "전력·ESS 수주",
                   "L1-T4": "ESS 매출·생산능력", "L1-T5": "구축(DBO) 수주", "L1-T6": "운영·임대 계약",
                   "L1-T7": "AIDC 용량·GPU", "L1-T8": "글로벌 경쟁사 비교"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문 또는 주요 언론 보도로 확인했다. "
                "회사 목표(칠러 매출 1조 원, ESS 수주 90GWh, 북미 ESS 70GWh, 수주 매출 5조 원 등)는 실적과 구분해 표시했다. 수주액·잔고는 매출이 아니며, 계열사 전체 매출은 AI 데이터센터 매출로 쓰지 않는다. 금액·고객이 공개되지 않은 계약에는 주의 표시를 달았다.")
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

page = f"""<title>L1 LG AI 데이터센터 · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L1 · AI Data Center / Infra</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 계약이 매출이 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>수요 확보 단계와 계약 원장 <small>제품군별 · 계약 단위</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">계약 원장</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>계열사</th><th>상대</th><th>내용</th><th>규모</th><th>기간·상태</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L1-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L1-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "수요 확보 단계와 계약 원장", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '5개 제품군 계약 단계'
SIGNAL_GAUGE = '제품군 5개 중 계약 이상'
SIGNAL_FRONTIER = '계약 → 공급·매출'
signal = {"question": 'L1', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if SG.index(r[1]) >= SG.index("계약")), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
