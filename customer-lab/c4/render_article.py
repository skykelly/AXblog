"""records.jsonl → 아티클 HTML (C4 R2 딥리서치 회차, 2027-01-02).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 생활 영역별 자율 수준 → 핵심 지표 → 미확인·경고
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import gauge, criteria_panel, table
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "집 안의 AI는 어디까지 스스로 하나"
QUESTION = "집 안에서 AI가 스스로 판단·실행하는 범위는 어디까지 왔으며, 고객은 어느 수준의 자율을 받아들이는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2027년 1월 현재 집 안 AI의 출하 제품 표준은 여전히 ‘정해준 조건대로 알아서 하는 것(L2)’이다. 상황을 판단해 여러 기기를 엮는 L3는 카메라 장면 자동화·Home MCP 같은 얼리액세스 기능에 머문다. "
            "물리 작업(L4)은 1X NEO가 2026년 12월 지인·가족 인도를 시작했지만 대수가 공개되지 않았고, 일반 가정 인도는 2026년 안에 시작되지 않았다. "
            "고객은 조건 자동화(L2)까지 받아들이고, 주요 회사도 실행 전 사람 확인을 남기는 쪽으로 설계한다. 한국에서는 Gemini for Home 얼리액세스가 열렸고 AI 가전 우려 수준은 52.2%로 1년 새 7.1%p 올랐다.")
ONE_LINE_BASIS = ["C4-I-001", "C4-I-002", "C4-E-019", "C4-I-005", "C4-I-007", "C4-M-018"]
ANSWER_ROWS = [
    ("AI가 스스로 하는 것", "정해준 조건에 따른 자동 실행(L2). 씽큐 온은 사용자가 설치한 센서가 습도를 알리면 제습기를 자동으로 켜고, 로봇청소기는 부재 중 움직임을 감지해 사진을 보낸다. HomeView는 Siri 요청 한 번으로 여러 액세서리·장면을 제어한다.", ["C4-E-001", "C4-E-007", "C4-E-022"]),
    ("막 시작된 것", "상황 판단 실행(L3)의 입구. Gemini for Home의 카메라 장면 자동화와 에이전트가 자동화를 만드는 Home MCP가 나왔지만 얼리액세스다(잠정). Gemini for Home은 한국 포함 26개국 얼리액세스이고 정식 출시 국가는 없다. Alexa+(13개국)와 HomeView(7개국 판매)는 한국에 없다.", ["C4-E-025", "C4-E-020", "C4-E-002", "C4-E-012", "C4-E-014", "C4-E-015"]),
    ("아직 못 하는 것", "물리 작업 위임(L4)의 일반 보급. 1X는 NEO를 사전 주문한 지인·가족에게 인도하기 시작하고 원격 조종 모드를 뺐지만 인도 대수와 성공률을 밝히지 않았다. Weave 빨래 개기 로봇은 원격 직원이 개입한다. LG CLOiD는 CES 2027 이족 보행형 공개 예고만 있고 가격·일정이 없다.", ["C4-E-019", "C4-E-024", "C4-E-013"]),
    ("고객이 받아들이는 것", "사람이 조건을 정하거나 실행 전에 확인하는 자율까지. 한국 AI 가전 구매 의향자의 우려 수준은 52.2%, 개인정보 유출 우려는 58.2%(언론 인용)이고, 'AI가 스스로 판단해 불편하다'는 응답은 15.8%다. 미국 소비자 65%가 홈 로봇에 관심을 보였지만 69%는 5,000달러 넘게 낼 생각이 없다.", ["C4-M-018", "C4-M-002", "C4-M-003", "C4-I-005", "C4-M-022"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 집 안 AI는 ‘정해준 조건대로 알아서 하는 것(L2)’까지 제품이 됐고, 생성형 AI 허브가 나왔지만 상황을 판단해 여러 기기를 엮는 L3는 아직 입구 단계다. "
               "고객은 조건 자동화(L2)까지 받아들이고, AI가 스스로 판단하는 데에는 거부감이 커지고 있다. 한국 AI 가전 구매 의향자 중에서는 신중한 수용자(45.7%)가 처음으로 긍정 수용자(36.3%)를 넘었다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "L2 표준·L3 입구 판정은 그대로다. 1X NEO 지인·가족 인도 시작과 일반 가정 인도 미개시(C4-F-001 틀림), 주요 회사의 사람 확인 설계, 한국 Gemini for Home 얼리액세스, 우려 수준 52.2%를 더했다.",
     ["C4-E-019", "C4-F-001", "C4-I-005", "C4-E-012", "C4-M-018"]),
    ("가사 물리 작업 · 출시된 기술", "L2", "L2 (잠정)",
     "NEO 지인·가족 인도와 Weave 빨래 로봇 배송 보도가 나왔다. 일반 소비자가 사서 받을 수 있는 제품인지 확인되지 않아(인도 대수 미공개, Weave 원문 미열람) L2를 유지하고 잠정으로 둔다.",
     ["C4-E-019", "C4-E-024"]),
    ("해석 C4-I-002 · 홈 로봇 단계", "시연에서 선판매로 넘어가는 단계, 원격 사람 운영에 의존", "선판매에서 제한 인도로 넘어옴, 원격 조종 모드 제외",
     "1X가 12월 지인·가족 인도를 시작하고 Expert Mode를 제품에서 뺐다.", ["C4-E-019", "C4-I-002"]),
    ("해석 C4-I-005 · 회사의 자율 설계", "메시지가 한쪽으로 모이지 않음(씽큐 클로는 위임형 예시)", "실행 전 사람 확인 쪽으로 모임",
     "씽큐 클로는 행동을 제안하고 사용자 확인 뒤 실행하는 방식이다(단정반증). 삼성 DX부문장은 어디까지 맡길지 사용자가 정해야 한다고 밝혔다.", ["C4-E-008", "C4-M-017", "C4-I-005"]),
    ("해석 신규", "없음", "한국 허브 진입(중립) · 개인정보 신뢰(약화) · 스마트 가전 수요(약화)",
     "한국에서 쓸 수 있는 생성형 허브, IP 카메라 보안 점검과 우려 수준 상승, 스마트홈 가전 출하 감소를 근거로 더했다.", ["C4-I-007", "C4-I-008", "C4-I-009"]),
    ("전망 C4-F-001 (2026년 안 NEO 일반 고객 배송)", "진행 중", "틀림 (2027-01-02 판정)",
     "마감까지 인도는 사전 주문한 지인·가족에 그쳤고, 1X는 그 밖의 가정 인도 일정을 내놓지 않았다.", ["C4-E-019", "C4-F-001"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">고객 수용 판정(환경 제어·보안·가사 L2, 장보기 L1)과 포털 칩·게이지(수용은 L2, L3에는 거부 신호 · 4개 중 3개)는 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2027-01-02)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("출하 제품의 표준은 여전히 조건 자동화(L2)다. 생성형 AI 허브는 늘었다. Amazon Alexa+는 일본(10월 얼리액세스)까지 13개국으로, Apple HomeView는 11월 7개국 판매로, Google Gemini for Home은 26개국 얼리액세스로 넓어졌다. "
     "Siri 요청 한 번으로 여러 기기를 제어하는 기능(HomeView 27.3), 카메라가 본 장면으로 루틴을 실행하는 기능, 에이전트가 자동화를 만드는 Home MCP도 나왔다. "
     "카메라 자동화와 Home MCP는 얼리액세스이고, AI가 상황을 판단해 실행하고 사람은 사후 확인만 하는 L3를 일반 출시 제품에서 보인 사례는 없다.",
     ["C4-E-014", "C4-E-015", "C4-E-002", "C4-E-022", "C4-E-025", "C4-E-020", "C4-I-001"]),
    ("한국에서 쓸 수 있는 생성형 허브는 씽큐 온과 Gemini for Home 얼리액세스(12월 15일 순차 배포 시작)다. Alexa+와 HomeView는 한국에 없다. "
     "설치 기반에서는 삼성 SmartThings 이용자가 11월 4억 8천만 명 이상(정의 미기재)이고, LG전자는 B2B AI 홈 솔루션 씽큐 프로를 북미에 2,500가구 넘게 공급한 뒤 2027년 1월 국내에 내놓는다. "
     "Amazon은 Alexa 기기 6억 대 이상 가운데 97%가 Alexa+를 지원할 수 있다고 밝혔지만 사용자 수는 공개하지 않았다.",
     ["C4-E-012", "C4-E-001", "C4-I-007", "C4-M-017", "C4-E-023", "C4-M-008", "C4-I-006"]),
    ("물리 작업은 선판매에서 제한 인도로 넘어왔다. 1X는 12월 사전 주문한 지인·가족에게 NEO 인도를 시작하고 원격 조종 모드(Expert Mode)를 뺐지만, 인도 대수와 자율 작업 성공률은 밝히지 않았다. 개발자 인도는 2027년이고 그 밖의 가정 일정은 없다. "
     "Weave는 원격 직원이 개입하는 7,999달러 빨래 개기 로봇을 베이 지역 가정에 배송한다고 보도됐다. LG전자는 CES 2027에서 CLOiD 이족 보행형을 공개한다고 밝혔지만 가격·일정은 없다. "
     "미국 소비자 65%가 홈 로봇에 관심을 보였지만 69%는 5,000달러 넘게 낼 생각이 없었다. NEO 가격은 2만 달러다.",
     ["C4-E-019", "C4-M-006", "C4-E-024", "C4-E-013", "C4-M-022", "C4-I-002"]),
    ("한국 AI 가전 구매 의향자의 수용은 신중 쪽에 있다. 오픈서베이 조사(구매 의향자 1,000명)에서 가장 큰 유형은 신중한 수용층이고, 우려 수준은 52.2%로 1년 새 7.1%p 올랐다. 기대 수준은 82.0%다. "
     "개인정보 유출 우려(58.2%, 언론 인용)는 가격 걱정(58.3%)과 같은 수준이다. 11월에는 국내 시판 IP 카메라 10종 모두 보안 설정이 미흡하다는 점검 결과가 나왔다.",
     ["C4-M-001", "C4-M-018", "C4-M-002", "C4-E-017", "C4-I-003", "C4-I-004", "C4-I-008"]),
    ("주요 회사의 자율 설계는 실행 전 사람 확인을 남기는 쪽으로 모였다. LG 씽큐 클로는 행동을 제안하고 사용자 확인 뒤 실행하고, 삼성 SmartThings Now는 제안 카드로 사용자가 결정하게 하며, Google Home은 해당 기기가 여럿이면 되묻는다. "
     "Amazon이 일부 기기를 동의 절차 없이 Alexa+로 바꿨을 때는 불만이 보도됐다. 수요 쪽에서는 2026년 글로벌 와이파이 스마트홈 가전 출하가 12% 줄었고, 스마트 기능을 주요 구매 기준으로 꼽은 대형 가전 구매자는 10% 미만이다.",
     ["C4-E-008", "C4-E-009", "C4-E-020", "C4-E-027", "C4-M-019", "C4-M-020", "C4-I-005", "C4-I-009"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("조사 기간(2026년 10월~2027년 1월)의 사건은 세 갈래다. 생성형 허브는 Apple HomeView 판매(7개국), Alexa+ 일본 진출, Gemini for Home 한국 얼리액세스로 넓어졌고, 한국에서 쓸 수 있는 것은 씽큐 온과 Gemini 얼리액세스다. "
               "홈 로봇은 1X가 지인·가족 인도를 시작했고 LG전자는 CES 2027 CLOiD 공개를 예고했다. 한국에서는 시판 IP 카메라 10종 모두 보안 설정 미흡이 확인됐다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 기술이 L3로 올라가는 속도에 고객 수용이 따라붙느냐, 그리고 홈 로봇이 일반 가정에 들어가느냐다. "
                 "첫 이정표였던 ‘2026년 안 1X NEO 일반 고객 배송’은 지인·가족 인도에 그쳐 틀림으로 판정했고, 이는 비관 시나리오 쪽 신호다. 1X 누적 인도, Alexa+·Gemini for Home의 한국 단계, LG CLOiD 판매, 한국 우려 수준에 대한 세부 전망 5개를 더했다.")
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

# 5. 생활 영역별 자율 수준 -----------------------------------------------
AL = ["L1", "L2", "L3", "L4"]
AL_NAME = {"L1": "제안", "L2": "조건 자동화", "L3": "상황 판단 실행", "L4": "위임"}
AL_DEF = {
    "L1": "AI가 상태를 알리고 추천하며, 실행은 사람이 한다.",
    "L2": "사람이 정한 조건·루틴대로 AI가 실행한다.",
    "L3": "AI가 상황을 판단해 여러 기기를 엮어 실행하고, 사람은 사후에 확인한다.",
    "L4": "목표만 주면 물리 작업까지 스스로 해낸다.",
}
MAP_LEAD = ("출시된 기술은 모든 영역이 조건 자동화(L2)다. 환경 제어는 상황 판단 실행(L3)의 입구에 있으나 해당 기능이 얼리액세스라 L2로 판정했다(잠정). 가사 물리 작업은 NEO 지인·가족 인도와 Weave 배송 보도가 나왔지만 일반 소비자 제품으로 확인되지 않아 L2(잠정)다. "
            "고객 수용은 환경 제어·보안·가사가 L2, 장보기가 L1이다. 고객은 조건을 정하고 결과를 확인하는 자율까지 받아들이고, AI가 스스로 판단하는 L3에는 거부 신호가 남아 있다.")
# (영역, 영문, 출시된 기술, 기술 잠정, 고객 수용, 수용 잠정, 근거 설명, 기록)
MAP = [
    ("환경 제어", "Climate · Light", "L2", True, "L2", False,
     "씽큐 온(센서 설치 시 습도 조건 자동 작동)·Alexa+(13개국)·HomeView(7개국, 여러 기기 한 번에 제어)는 L2. 카메라 장면 자동화와 Home MCP는 얼리액세스라 L3 출하 근거가 아님. 연결 기기 보유 미국 가구의 40%가 루틴·연동을 설정해 씀(2024년 기사, 조사 시점 미상, B). "
     "거부 신호: 'AI가 스스로 판단하는 것이 불편' 15.8%(+5.1%p), 루틴은 직접·예약 시작을 선호.", ["C4-E-001", "C4-E-005", "C4-E-015", "C4-E-022", "C4-E-025", "C4-E-020", "C4-M-011", "C4-M-003"]),
    ("보안·돌봄", "Security · Care", "L2", False, "L2", False,
     "움직임 감지 시 촬영·알림, 부재 중 자동화 루틴, HomeView 얼굴 인식(최대 6명) 개인화. 스마트홈 기기를 가진 보안 시스템 이용 가구의 53%가 자동 연동을 씀(B). 반대 근거: 국내 시판 IP 카메라 10종 모두 보안 설정 미흡(시험 결과).", ["C4-E-007", "C4-E-021", "C4-M-012", "C4-E-017"]),
    ("가사 물리 작업", "Chores", "L2", True, "L2", True,
     "로봇청소기의 예약·조건 청소가 확인된 출하 제품의 최고 수준. 1X NEO는 지인·가족 인도를 시작했지만 대수 미공개, Weave 빨래 로봇 배송은 원문 미열람, LG CLOiD는 공개 예고 단계(다음 수준 신호). "
     "미국 소비자 65%가 홈 로봇에 관심, 69%는 5,000달러 넘게 낼 생각 없음(의향 설문). 로봇청소기 예약 사용 비율은 확인되지 않음.", ["C4-E-019", "C4-E-024", "C4-E-013", "C4-M-022"]),
    ("장보기·소모품", "Replenishment", "L2", False, "L1", True,
     "Alexa+는 사용자가 정한 가격에 닿으면 자동 구매(미국, 원문 미열람 B), 반복 주문은 사람이 정한 조건대로 실행하는 L2. 결제까지 맡기겠다는 의향은 9%(C1)로 수용 근거가 의향뿐이라 한 단계 낮춰 적용.", ["C4-E-026", "C4-M-009", "C4-I-005"]),
]
AXIS_DEF = [
    ("출시된 기술", "일반 소비자가 사서 받을 수 있는(출하·배송된) 제품이 지원하는 최고 수준. 시연·선판매는 인정하지 않고 '다음 수준 신호'로만 적는다."),
    ("고객 수용", "그 수준의 기능을 쓸 수 있는 기기를 가진 고객 중 실제로 켜고 쓰는 비율이 25% 이상인 최고 수준."),
]
GRADE_DEF = [
    ("A", "제조사·플랫폼이 공개한 이용자 수·사용 비율 (분모 확인 가능)", "확정"),
    ("B", "실사용 설문 ('쓰고 있다')", "확정"),
    ("C", "수용 의향 설문 ('맡기겠다', '불편하다')", "한 단계 낮춰 적용하고 잠정"),
]
def tip_al(v):
    return f"{v} {AL_NAME[v]} — {AL_DEF[v]}"
def tip_axis(name):
    return dict(AXIS_DEF)[name]
def lvl(v, prov, axis):
    return gauge(AL, v, f"{tip_al(v)} ({axis}: {tip_axis(axis)})", prov, label=f"{v} {AL_NAME[v]}")
criteria_html = criteria_panel([
    ("판정 단계: 자율 수준 (L0 수동은 AI가 없는 기준선)", ["수준", "이름", "정의"],
     [[gauge(AL, k, label=k), E(AL_NAME[k]), E(v)] for k, v in AL_DEF.items()]),
    ("두 축", ["축", "기준"], [[f"<b>{E(k)}</b>", E(v)] for k, v in AXIS_DEF]),
    ("고객 수용의 근거 등급", ["등급", "근거", "판정"], [[f"<b>{E(a)}</b>", E(b_), E(c)] for a, b_, c in GRADE_DEF]),
], extra_rules=["회사마다 분모(앱 가입자, 월 활성 사용자, 연결 기기 수)가 달라 판정 근거에 분모를 함께 적는다.",
                "자율 기능을 끄는 비율, 사생활·오작동 불만, 기능 철회 같은 거부 신호를 반대 근거로 함께 적는다. 거부 신호가 뚜렷하면 그 단계는 잠정으로 둔다."])
map_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(ko)}</b><span>{E(en)}</span></div>
  <div class="lvcell"><span class="region">출시된 기술</span>{lvl(t, tp, "출시된 기술")}</div>
  <div class="lvcell"><span class="region">고객 수용</span>{lvl(c, cp, "고객 수용")}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for ko, en, t, tp, c, cp, w, ids in MAP)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"C4-T1": "생성형 AI 홈 허브 출시·보급", "C4-T2": "AI 허브가 닿는 설치 기반", "C4-T3": "홈 로봇 출시·판매",
                   "C4-T4": "AI 가전 기능 경험률", "C4-T5": "AI 자율에 대한 수용 태도", "C4-T6": "개인정보·통제 우려",
                   "C4-T7": "연결 표준 기기 수", "C4-T8": "AI 가전 판매 비중"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 확보했다. {', '.join(empty_ind) or '없음'}은 이번 회차에 수치를 찾지 못했다. "
                "홈 허브 출시는 주요 사건으로 추적한다. AI 가전 판매 비중은 공식 수치가 없어 인기 순위 안 품목 수(CEO스코어)와 와이파이 스마트홈 가전 출하 비중(카운터포인트)으로 대신 보며, 둘 다 AI 탑재 판매 비중이 아니다. 한국이 빠진 글로벌 설문(Okta)은 한국 판정에 쓰지 않는다.")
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

page = f"""<title>C4 집 안 AI 자율 수준 R2</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Future Customer Lab</span><span>C4 · Physical AI, Products &amp; Living</span><span>R2 딥리서치 회차 · 2027-01-02</span><span>R1 2026-10-09 · <a href="../../changes.html#C4">변경 이력</a></span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 집 안 AI는 어디까지 스스로 하게 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>생활 영역별 자율 수준 <small>출시된 기술 · 고객 수용 (L1~L4)</small></h2><p class="lead">{E(MAP_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{map_rows}</div>
    <p class="frontier-note">판정에 마우스를 올리거나 누르면 기준이 보입니다</p></section>
  <section><h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2><p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th>기준 시점</th><th>기록</th></tr></thead><tbody>{mrows}</tbody></table></div></section>
  <section><h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table><thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead><tbody>{wrows}</tbody></table></div></section>
  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
        <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
    <span>다음 회차: 2027년 2월 첫 토요일 순환(R3). 주간 수집은 매주 월요일.</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(C4-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(C4-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "생활 영역별 자율 수준", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '수용은 L2, L3에는 거부 신호'
SIGNAL_GAUGE = '생활 영역 4개 중 고객 수용이 L2 이상'
SIGNAL_FRONTIER = '환경 제어 L3 입구'
signal = {"question": 'C4', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in MAP if AL.index(r[4]) >= 1), "of": len(MAP)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(AL)
signal["items"] = [[r[0], AL.index(r[4]), bool(r[5])] for r in MAP if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
