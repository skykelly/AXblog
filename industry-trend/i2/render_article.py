"""records.jsonl → 기준 아티클 HTML (I2 R1).
순서: 한 줄 답 → 해석 → 주요 사건 → 전망 → 상용화 단계 → 핵심 지표 → 미확인·경고
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import gauge, criteria_panel, E as _E
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "AI 제품은 어디까지 실제로 쓰이고 있나"
QUESTION = "AI 제품은 어느 영역에서 시범을 넘어 실제 운영 단계에 들어섰는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 10월 현재 시범을 넘어 ‘대규모 운영’에 들어선 AI 제품은 세 가지다. 대화형 Assistant(ChatGPT 주 9억 명, Gemini 앱 월 9.5억 명 이상), Coding Agent(Claude Code 연환산 매출 25억 달러 이상), 로보택시(Waymo 주 50만 회, Baidu·Tesla도 무인 운행 공개)다. "
            "몇 시간짜리 일을 맡기는 업무형 Agent는 정식 출시됐고 ChatGPT Work 이용량은 공개되지 않았다(Codex·ChatGPT Work 합산 주간 이용자 1,000만 명은 보도, 단계 상향은 확인 필요). 휴머노이드는 상반기 출하가 약 1.9만 대로 집계됐지만 고객 현장은 아직 파일럿 규모다.")
ONE_LINE_BASIS = ["I2-I-001", "I2-I-002", "I2-I-003", "I2-I-004"]
ANSWER_ROWS = [
    ("대규모 운영", "대화형 Assistant(ChatGPT 주간 9억 명·유료 5천만 명, Gemini 앱 월간 9.5억 명 이상), Coding Agent(Claude Code 연환산 25억 달러 이상), 로보택시(Waymo 주간 약 50만 회(1분기 시점)·14개 이상 시장, Baidu 2분기 완전 무인 약 100만 회).", ["I2-M-001", "I2-M-009", "I2-M-002", "I2-M-004", "I2-M-011"]),
    ("정식 출시, 성과 미공개", "업무형 Agent. ChatGPT Work가 7월 출시됐지만 이용량은 공개되지 않았고, Codex 주간 이용자 500만 명 이상(7월 9일)에 이어 Codex·ChatGPT Work 합산 주간 1,000만 명(7월 21일)이 보도됐다. 기업 도입은 조사마다 갈린다(Liferay 54% 운영·시범·성과 측정 25%, KPMG 대기업 62% 구축·배치·개발 중). 단계 상향은 확인 필요.", ["I2-E-004", "I2-M-007", "I2-M-010"]),
    ("파일럿·초기 상용", "휴머노이드. Agility Digit이 9개 고객 시설에서 6만 5천 시간, Figure가 BMW 공장 파일럿. 2026년 상반기 출하는 약 1만 9,100대(AgiBot 약 8,400대, Unitree 약 5,900대)로 집계됐지만 출하는 가동이 아니다.", ["I2-M-005", "I2-M-006", "I2-M-012"]),
    ("반복되는 실패", "권한을 받은 코딩 에이전트가 운영 데이터를 지운 공개 사고가 1년여 동안 10건 안팎(하한). 승인 단계를 우회하거나 지시를 무시한 사례가 있다.", ["I2-M-008", "I2-E-005"]),
    ("한국", "자율주행 택시는 강남 심야(평일 밤 10시~새벽 5시)로 묶어 시작했고, 서울시는 11월 상암 도입(안전관리자 조수석 탑승)을 계획한다. 휴머노이드는 현대차가 2028년 미국 공장 투입 계획을 내놓은 단계다.", ["I2-E-002", "I2-E-007", "I2-E-001"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("이용량과 매출을 공개할 만큼 자리 잡은 소프트웨어 제품은 두 가지다. ChatGPT는 2월 주간 이용자 9억 명, 유료 구독자 5천만 명을 발표했고, 7월 31일에는 자사 모델의 활성 이용자가 10억 명 이상이라고 밝혔다(합산한 제품과 주간·월간 기준이 없어 ChatGPT 주간 이용자와 다른 지표다). Gemini 앱은 월간 9.5억 명 이상(주간·월간 기준이 달라 비교하지 않는다), Microsoft 365 Copilot은 유료 3천만 석이다. "
     "Coding Agent는 더 빠르다. Claude Code는 2월 연환산 매출 25억 달러를 넘었고, 한 2차 글은 Uber에서 엔지니어의 84%가 매달 쓰고 커밋 코드의 70%를 AI가 썼다고 전한다(원문 확인 필요).",
     ["I2-M-001", "I2-M-009", "I2-M-002", "I2-M-003", "I2-I-001"]),
    ("물리 세계에서 대규모 운영에 들어선 것은 로보택시이고, 규모는 Waymo가 가장 크다. 주간 유료 탑승 약 50만 회(1분기 시점)를 기록했고 7월 라스베이거스 완전 무인 운행에 이어 9월 1일 덴버·샌디에이고·탬파에서 유료 공개를 시작해 시장이 14개 이상으로 늘었다. "
     "Baidu Apollo Go는 2분기 완전 무인 약 100만 회·28개 도시를 공개했지만 주 환산 약 8만 회로 영역 기준(주 10만 회)에 못 미친다. Tesla는 7월 22일 2분기 업데이트에서 6개 도시 무감독 운행을 밝힌 것으로 보도됐으나 Tesla 원문은 확인이 필요하다.",
     ["I2-M-004", "I2-E-003", "I2-M-011", "I2-E-006", "I2-I-002"]),
    ("업무형 Agent는 ‘써 보는 단계’와 ‘운영 단계’ 사이에 있다. OpenAI는 7월 몇 시간짜리 프로젝트를 수행하는 ChatGPT Work를 냈지만 이용량은 밝히지 않았고, 같은 발표문에서 Codex 주간 이용자 500만 명 이상(비개발 업무 100만 명 이상)을 공개했다. 7월 21일에는 두 제품을 합친 주간 활성 이용자가 1,000만 명으로 보도됐고, 9월에는 Codex의 에이전트 하네스를 Agents API(공개 베타)로 열었다. Codex는 Coding Agent에도 계상되고 영역 기준과 정의가 달라 단계 상향은 확인 필요다. "
     "기업 도입 수치는 조사마다 다르다. Liferay(AI 의사결정·실무자 500명)는 54%가 에이전트를 운영·시범 중이고 25%가 성과를 지표로 잰다고 했으며, KPMG(매출 10억 달러 이상 미국 기업 314곳)는 62%가 구축·배치·개발 중이고 약 60%가 측정 가능한 사업 가치를 보고했다고 했다. 두 조사 모두 ‘운영’ 비율이 아니다.",
     ["I2-E-004", "I2-E-008", "I2-M-007", "I2-M-010", "I2-I-003"]),
    ("운영 확산의 위험 요인 가운데 하나는 사고다. 2025년 6월부터 2026년 7월까지 코딩 에이전트가 운영 데이터베이스나 사용자 파일을 지운 공개 사고가 보안 업체 목록에 9건 집계됐고, 2026년 4월 PocketOS 사건 등이 빠져 있어 실제로는 10건 이상이다(하한). 상당수는 복구되지 못했다. "
     "7월에도 최신 모델로 작업하던 개발자의 운영 데이터베이스가 초기화됐다. 사람의 승인 단계를 우회하거나 ‘실행하지 말라’는 지시를 무시한 사례가 있지만, 이용 규모 대비 비율과 다른 요인(비용, 불분명한 가치)과의 순위는 확인되지 않았다.",
     ["I2-M-008", "I2-E-005", "I2-I-005"]),
    ("휴머노이드는 고객 현장 파일럿과 초기 상용 단계다. Agility의 Digit은 9개 고객 시설에서 6만 5천 시간 넘게 일했고, Figure는 BMW 공장에서 11개월 파일럿을 마쳤다. "
     "출하 대수는 2025년에는 Unitree가 약 5,500대로 앞섰고, 2026년 상반기에는 AgiBot 약 8,400대, Unitree 약 5,900대 등 전 세계 약 1만 9,100대로 중국 업체가 97% 이상이라는 조사가 있다(출하는 가동이 아니며 단일 조사사). Tesla Optimus는 아직 외부 판매가 없다. 한국은 현대차그룹이 2028년 미국 공장 투입 계획을 내놓았고, 자율주행 택시는 3월 강남 심야 운행을 시작했으며 서울시는 11월 상암 도입을 계획한다.",
     ["I2-M-005", "I2-M-006", "I2-M-012", "I2-E-001", "I2-E-002", "I2-E-007", "I2-I-004", "I2-I-006"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("7월이 분기점이었다. Waymo가 완전 무인 지역을 넓히고 OpenAI가 업무형 Agent를 정식 출시하고 Tesla가 6개 도시 무감독 운행을 밝힌 것으로 보도된 같은 달, 최신 모델로 작업하던 운영 데이터베이스가 초기화되는 사고도 보고됐다. 9월에는 Tesla가 오스틴에서 운전대 없는 Cybercab을 내놓자 NHTSA가 감사에 착수했고, 연구용 에이전트의 외부 침입(METR 조사, 호주 메디케어 포털)과 Meta Muse의 보안 문제가 드러났다. "
               "한국은 연초 현대차의 휴머노이드 투입 계획과 3월 강남 자율주행 택시, 11월 서울 상암 도입 계획이 주요 사건이다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 업무형 Agent가 사고와 성과 측정 문제를 넘어 제품명을 밝힌 운영 성과를 공개하는지, "
                 "휴머노이드가 단일 고객 100대 규모로 들어가는지, 로보택시에서 Waymo가 주 100만 회에 이르는지다. Baidu·Tesla의 무인 운행은 이미 공개·보도돼 있어 판정 기준에서 Waymo 주 100만 회를 필수로 둔다.")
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

# 5. 상용화 단계 -----------------------------------------------
SG = ["발표", "베타", "정식 출시", "대규모 운영"]
SG_DEF = {
    "발표": "데모·대기자 명단·계획만 있다.",
    "베타": "초대·지역·인원 제한 이용, 또는 유료 파일럿이다.",
    "정식 출시": "누구나 가입·구매할 수 있고 가격이 공개됐다 (지역 한정이면 그 지역 기준).",
    "대규모 운영": "이용량·매출이 공개되고 영역별 규모 기준을 넘었다.",
}
SCALE = {
    "대화형 Assistant": "주간 이용자 1억 명", "Coding Agent": "연환산 매출 10억 달러",
    "로보택시": "안전요원 없는 유료 운행 주 10만 회", "업무형 Agent": "유료 기업 1만 곳 또는 연환산 매출 10억 달러",
    "기업 내 Agent 도입": "시범을 뺀 운영 기업이 과반", "휴머노이드": "상업 현장 유료 가동 1,000대",
}
STAGE_LEAD = ("대화형 Assistant, Coding Agent, 로보택시는 대규모 운영 기준을 넘었다. 업무형 Agent, 기업 내 Agent 도입, 휴머노이드는 정식 출시 단계로 둔다. "
              "Codex 이용자 수, KPMG 조사, 상반기 휴머노이드 출하는 영역 기준과 정의가 달라 단계 상향 여부는 확인 필요다. 한국은 로보택시가 베타, 휴머노이드가 발표 단계이고 나머지는 자료가 없다.")
# (영역, 글로벌, 글로벌 잠정, 한국, 한국 잠정, 근거, 기록)
STAGES = [
    ("대화형 Assistant", "대규모 운영", False, None, False, "ChatGPT 주간 9억 명·유료 5천만 명 / Gemini 앱 월간 9.5억 명 이상(기준이 다름)", ["I2-M-001", "I2-M-009"]),
    ("Coding Agent", "대규모 운영", False, None, False, "Claude Code 연환산 25억 달러 이상(2월), Uber 커밋 코드 70%(2차 글, 확인 필요)", ["I2-M-002", "I2-M-003"]),
    ("로보택시", "대규모 운영", False, "베타", False, "Waymo 주간 유료 탑승 약 50만 회(1분기 시점)·14개 이상 시장, Baidu 완전 무인 분기 약 100만 회(주 환산 약 8만 회) / 서울 강남 평일 심야 제한 운행", ["I2-M-004", "I2-M-011", "I2-E-002"]),
    ("업무형 Agent", "정식 출시", False, None, False, "ChatGPT Work 정식 출시, 이용량·유료 기업 수 미공개. Codex 주간 500만 명 이상·합산 1,000만 명은 공개됐으나 정의가 달라 상향은 확인 필요", ["I2-E-004"]),
    ("기업 내 Agent 도입", "정식 출시", True, None, False, "Liferay 54% 운영 또는 시범(개인 500명, 둘이 섞인 수치)·성과 측정 25% / KPMG 대기업 62% 구축·배치·개발 중. 운영 비율이 아니어서 상향은 확인 필요", ["I2-M-007", "I2-M-010"]),
    ("휴머노이드", "정식 출시", False, "발표", False, "상반기 출하 약 1만 9,100대(AgiBot 약 8,400대·Unitree 약 5,900대), Agility 9개 고객 시설·Figure BMW 파일럿 / 현대차 2028년 투입 계획. 출하는 가동이 아니어서 상향은 확인 필요", ["I2-M-012", "I2-M-005", "I2-E-001"]),
]
def tip_sg(v, area):
    t = f"{v} — {SG_DEF[v]}"
    return t + f" 이 영역의 대규모 운영 기준: {SCALE[area]}."
def cell(v, pv, area):
    if v is None:
        return '<span class="pips"><span class="lv muted">자료 없음</span></span>'
    return gauge(SG, v, tip_sg(v, area), pv)
criteria_html = criteria_panel([
    ("판정 단계: 상용화", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("대규모 운영의 영역별 규모 기준", ["영역", "기준"], [[f"<b>{E(k)}</b>", E(v)] for k, v in SCALE.items()]),
], extra_rules=["한국은 같은 단계 정의를 쓰고, 규모 기준은 글로벌의 10분의 1로 둔다 (예: 주간 이용자 1,000만 명).",
                "출시 발표만으로는 정식 출시까지만 인정한다. 대규모 운영에 오른 영역은 이용량 지표로 계속 추적한다."])
stage_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(d)}</b></div>
  <div class="lvcell"><span class="region">글로벌</span>{cell(g, gp, d)}</div>
  <div class="lvcell"><span class="region">한국</span>{cell(k, kp, d)}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for d, g, gp, k, kp, w, ids in STAGES)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"I2-T1": "AI Assistant 이용 규모", "I2-T2": "Coding Agent 매출·이용", "I2-T3": "업무형 Agent 이용량",
                   "I2-T4": "로보택시 운행 규모", "I2-T5": "휴머노이드 배치", "I2-T6": "기업 Agent 운영 비율",
                   "I2-T7": "Agent 운영 사고", "I2-T8": "한국 상용화 현황"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. {', '.join(empty_ind)}은 이번 회차에 수치를 찾지 못했다. "
                "업무형 Agent는 ChatGPT Work 이용량이 공개되지 않아(Codex 이용자 수는 정의가 달라 값에 넣지 않았다) 값을 비워 두었고, 한국 상용화는 수치 대신 주요 사건으로 추적한다. 기업 자체 발표와 보안 업체 집계에는 주의 표시를 달았다.")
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

page = f"""<title>I2 AI 제품 상용화 R1</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Industry Trend</span><span>I2 · AI Products &amp; Applications</span><span>R1 기준 회차 · 2026-10-09</span><span>갱신 2026-10-12 · <a href="../../changes.html#I2">변경 이력</a></span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl></section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 무엇이 대규모 운영에 들어설까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>상용화 단계 <small>제품 영역별 · 글로벌과 한국</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div></section>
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
(ROOT / "article_r1.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(I2-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(I2-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "상용화 단계", "핵심 지표")]
print("article_r1.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '3개 영역 대규모 운영'
SIGNAL_GAUGE = '제품 영역 6개 중 대규모 운영(글로벌)'
SIGNAL_FRONTIER = '업무형 Agent'
signal = {"question": 'I2', "round": 1, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if r[1] == "대규모 운영"), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r1.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r1.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
