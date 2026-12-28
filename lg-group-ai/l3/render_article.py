"""records.jsonl → 아티클 HTML (L3 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 제품군별 공급 단계 → 핵심 지표 → 미확인·경고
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

TITLE = "LG의 차량용 AI는 어느 고객·차종까지 들어갔나"
QUESTION = "LG의 차량용 AI·소프트웨어·부품은 어떤 고객과 차종에 적용되며, 공급 범위와 수익 기회는 어떻게 확대되는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 고객과 차종을 밝힌 LG의 공급은 세 건이다. LG전자의 르노 New Trafic E-Tech Electric 통합 콕핏과 제네시스 GV90 6종(CID·통합 인포테인먼트·후석 화면·통신제어 모듈), LG유플러스의 KGM 신형 렉스턴 PHEV용 AI 에이전트(2027년 1월 출시 예정)다. "
            "GV90의 OLED 패널은 삼성디스플레이가 공급한다고 보도돼 계열사 묶음 공급은 확인되지 않았다. 양산 단계에 있는 것은 텔레매틱스(1위, 5G 유럽 양산)와 차량용 OLED 같은 기존 강점이고, ADAS·라이다·배터리 SW는 콘셉트이거나 고객명 없는 단계다. "
            "수익은 이익률에서 보인다. VS 1~3분기 누적 영업이익률은 약 6.7%(계산)로 Aumovio(3.5%, 조정 기준)와 보쉬 그룹(4.6%, 상반기)보다 높지만, 분기 매출은 두 분기 연속 줄었고 수주잔고 금액은 공개되지 않았다.")
ONE_LINE_BASIS = ["L3-I-008", "L3-I-011", "L3-I-009", "L3-I-003", "L3-I-004", "L3-I-002", "L3-I-007"]
ANSWER_ROWS = [
    ("고객·차종 공개", "르노 New Trafic E-Tech Electric 통합 콕핏, 제네시스 GV90 6종(LG전자), KGM 신형 렉스턴 PHEV AI 에이전트 익시 드라이빙(LG유플러스, 2027년 1월 출시 예정). 물량·금액은 모두 비공개.", ["L3-E-006", "L3-E-013", "L3-E-008"]),
    ("양산 적용", "텔레매틱스 2025년 4분기 점유율 23%(1위), 5G 텔레매틱스 유럽 프리미엄 완성차 양산. 차량용 OLED 15.9%(2위, 집계 기관 확인 필요). LG이노텍 통신 모듈·조명·차량 카메라. 고객명은 대부분 비공개.", ["L3-M-003", "L3-E-016", "L3-M-005", "L3-M-008"]),
    ("수주(고객 비공개)", "LG전자 인도법인 승용차 TCU 프로그램(2028년 양산 목표), LG이노텍 라이다 2028년 탑재 목표(보도 기준, 잠정).", ["L3-E-017", "L3-M-004"]),
    ("콘셉트·개발", "윈드실드 디스플레이 PoC, HPC/ADAS개발담당 신설, SDA 텔레매틱스 실주행 시험, LG이노텍 센서 통합 모듈(SAM), 배터리 SW 5종 마켓 등록.", ["L3-E-020", "L3-E-019", "L3-E-022", "L3-E-011", "L3-M-006"]),
    ("수익", "VS 3분기 매출 2조 8,261억 원·영업이익률 약 6.7%. 1~3분기 누적 매출 8조 9,164억 원(+6.9%)·영업이익 5,932억 원(+48.0%). Aumovio 3.5%(조정 EBIT)·보쉬 그룹 4.6%(상반기)보다 높다. 수주잔고 금액 비공개.", ["L3-M-007", "L3-M-009", "L3-M-013", "L3-M-014"]),
    ("역풍", "VS 분기 매출 두 분기 연속 감소, 완성차 수요 회복 제한. GV90 OLED 패널은 삼성디스플레이 공급 보도.", ["L3-I-007", "L3-E-014"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 고객과 차종을 밝힌 LG의 AI·SDV 수주는 르노 'New Trafic E-Tech Electric'(유럽 첫 상용 SDV)의 통합 콕핏 한 건이다. 부품 공급사에서 통합 솔루션 공급사로 넓어지는 첫 공개 사례다. "
               "양산 적용 단계에 있는 것은 텔레매틱스(점유율 23%, 1위)와 차량용 OLED(15.9%, 2위) 같은 기존 강점이고, AI 캐빈·ADAS·라이다는 콘셉트이거나 고객명 없는 수주 단계다. 수익 기회는 이익률에서 먼저 보인다. VS 영업이익률 6~7%는 보쉬 모빌리티의 3배가 넘는다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "고객·차종 공개 공급에 제네시스 GV90 6종과 LG유플러스 AI 에이전트(KGM 렉스턴 PHEV)가 더해졌다. GV90 OLED 패널의 삼성디스플레이 공급 보도로 계열사 묶음 공급 한계를 적었다. 수익 비교는 1~3분기 누적과 2026년 Tier 1 값으로 바꿨다.",
     ["L3-E-013", "L3-E-008", "L3-E-014", "L3-M-009", "L3-M-013", "L3-M-014"]),
    ("고객·차종 공개 공급", "르노 통합 콕핏 1건", "르노 통합 콕핏, GV90 6종(LG전자), KGM 렉스턴 PHEV AI 에이전트(LG유플러스) 3건",
     "LG전자 글로벌 뉴스룸(A)과 LG 보도자료(A) 원문 확인. GV90 6종 공급은 전망 F-002의 통합 콕핏·SDV 수주로 인정한다(2026-12-28 기준 보완). 발표일(10-08)이 전망 작성 전이라 적중으로 세지 않으며, 작성 후의 새 수주를 기다린다.", ["L3-E-006", "L3-E-013", "L3-E-008", "L3-I-008"]),
    ("공급 단계 · AI 신영역 고객 공개 수주 이상", "5개 중 1개", "6개 중 2개",
     "LG유플러스 차량용 AI 에이전트 행을 더했다(고객·차종 공개, A 원문). 라이다는 고객 비공개(잠정), AI 캐빈·ADAS·배터리 SW는 콘셉트 유지.", ["L3-E-008", "L3-I-011"]),
    ("공급 단계 · 기존 강점", "텔레매틱스·차량용 OLED 2행", "4행 (인포테인먼트·캐빈 시스템 GV90 고객 공개, LG이노텍 통신·조명·카메라 양산 추가)",
     "GV90 6종 발표와 LG이노텍 3분기 실적 보도자료(A) 확인.", ["L3-E-013", "L3-M-008"]),
    ("수익 비교 기준", "VS 1분기 6.9% vs 보쉬 모빌리티 1.8%(3배)·콘티넨탈 3.9% (전년 연간)", "VS 1~3분기 누적 약 6.7%(계산) vs Aumovio 3.5%(조정 EBIT)·보쉬 그룹 4.6%(상반기). 정의 차이로 배수 비교 안 함",
     "콘티넨탈 자동차 부문이 Aumovio로 분리됐고, 2026년 경쟁사 값은 정의가 다르다.", ["L3-M-009", "L3-M-012", "L3-M-013", "L3-M-014", "L3-I-002"]),
    ("르노 차종 표현", "'유럽 첫 상용 SDV'", "'르노그룹의 첫 상용 SDV' (LG 원문, 언론 표현 병기)",
     "LG전자 원문(A)은 '르노그룹의 첫 상용 SDV'로 소개한다. 단정반증으로 고쳤다.", ["L3-E-006", "L3-I-001"]),
    ("차량용 OLED 점유율 15.9%", "확정값", "집계 기관 확인 필요",
     "원문 기사 그래픽에 집계 기관이 적혀 있지 않다. 단계(양산 적용)는 유지.", ["L3-M-005"]),
    ("포털 칩", "AI 신영역 공개 수주 1건", "AI 신영역 공개 수주 2건", "공급 단계 표의 AI 신영역 판정 결과다.", ["L3-E-006", "L3-E-008"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">양산 단계가 기존 강점에 머문다는 판정과 수익은 이익률에서 먼저 보인다는 판정은 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("고객과 차종을 밝힌 공급은 R1의 한 건에서 세 건으로 늘었다. LG전자는 10월 6일 르노그룹의 첫 상용 SDV인 New Trafic E-Tech Electric에 계기판과 인포테인먼트를 통합 제어하는 콕핏을 공급한다고 발표했고, 10월 8일 제네시스 GV90에 CID·통합 인포테인먼트·후석 화면·통신제어 모듈 등 6종을 공급한다고 밝혔다. "
     "GV90에 들어간 통신제어 모듈은 11월 기능안전 최고 등급(ASIL D) 인증을 받았다. 두 건 모두 물량과 금액은 공개되지 않았다.",
     ["L3-E-006", "L3-E-013", "L3-E-015", "L3-I-001", "L3-I-008"]),
    ("계열사 묶음 공급은 확인되지 않았다. GV90의 24.6인치 CID와 13.2인치 후석 OLED 패널은 삼성디스플레이가 8월부터 출하한다고 보도됐다. LG디스플레이의 차량용 OLED 점유율은 2025년 15.9%로 삼성디스플레이(70.2%)에 크게 뒤지고, 이 수치의 집계 기관은 기사에 적혀 있지 않다. "
     "LG디스플레이 3분기 차량용 매출 비중 약 10%는 녹취 게재 사이트(C)에서만 확인돼 판단에 쓰지 않는다.",
     ["L3-E-014", "L3-M-005", "L3-M-010", "L3-I-009"]),
    ("공급 확대가 가장 구체적인 곳은 텔레매틱스다. LG전자는 8월 5G R16 텔레매틱스를 유럽 프리미엄 완성차 양산 모델에 적용했다. 12월에는 인도법인이 승용차 TCU 프로그램을 확보해 2028년 양산을 목표로 전장 사업에 진출했고, 주주가 정관 변경을 승인했다. "
     "SDA 기반 차세대 제품은 T-Mobile 미국 상용망 실주행 시험을 마치고 CES 2027 혁신상 2개를 받았다. 고객명은 모두 비공개다.",
     ["L3-E-016", "L3-E-017", "L3-E-018", "L3-E-022", "L3-E-021", "L3-I-010"]),
    ("AI 고유 영역에서 고객과 차종이 공개된 것은 LG유플러스의 차량용 AI 에이전트 익시 드라이빙이 처음이다. 2027년 1월 출시 예정인 KGM 신형 렉스턴 PHEV에 들어간다. LG전자는 Google과 Gemini 통합을 발표했지만 고객명이 없고(LG 원문 미확인), 윈드실드 디스플레이는 PoC 단계이며, 12월 1일자로 HPC/ADAS개발담당을 만들었다. "
     "LG이노텍은 데이터 수집 차량을 운행하고 센서 통합 모듈(SAM)을 CES 2027에서 처음 공개하지만 라이다 고객은 밝히지 않았다.",
     ["L3-E-008", "L3-E-009", "L3-E-020", "L3-E-019", "L3-E-024", "L3-E-011", "L3-I-011", "L3-I-004"]),
    ("수익은 이익률에서 먼저 보인다. VS사업본부의 1~3분기 누적 매출은 8조 9,164억 원으로 6.9% 늘었고, 영업이익은 5,932억 원으로 48.0% 늘어 누적 이익률이 약 6.7%(계산)다. CFO는 7개 분기 연속 한 자릿수 중반 이상의 수익성을 유지했다고 말했다. "
     "Aumovio 3분기 조정 EBIT 마진 3.5%, 보쉬 그룹 상반기 4.6%보다 높지만 정의가 달라 배수로 비교하지 않는다. 분기 매출은 1분기 3조 644억 원에서 3분기 2조 8,261억 원으로 두 분기 연속 줄었고, 수주잔고 금액은 공개되지 않았다.",
     ["L3-M-009", "L3-M-007", "L3-E-012", "L3-M-013", "L3-M-014", "L3-I-002", "L3-I-007"]),
    ("배터리 소프트웨어는 판매 채널 단계에 머물렀다. LG에너지솔루션은 4월 GM·Magna·Wipro가 세운 차량 SW 마켓 SDVerse에 배터리 SW 5종을 올렸지만, 고객과 수익 모델은 아직 공개되지 않았다.",
     ["L3-M-006", "L3-E-003", "L3-I-005"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 고객 공개 공급과 텔레매틱스 확장이 중심이다. 10월 르노 통합 콕핏과 제네시스 GV90 6종 발표, 12월 인도법인의 TCU 프로그램 확보와 전장 진출, LG유플러스 AI 에이전트의 KGM 렉스턴 PHEV 탑재 발표가 있었다. "
               "나머지는 CES 2027 혁신상·전시 예고와 조직 신설처럼 고객이 없는 발표다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 르노에 이은 통합 콕핏 수주와 ADAS·라이다 수주가 고객명과 함께 나오는지, 그리고 전기차 수요 정체 속에서 VS 이익률을 지키는지다. "
                 "세부 전망 F-001(VS 3분기)은 맞음으로 판정됐고, R2에서 VS 연간 이익률·SDA 텔레매틱스 양산·인도 TCU 양산 세부 전망 3건을 더했다. GV90 발표가 F-002의 '통합 콕핏'에 해당하는지는 검토자가 정한다.")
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

# 5. 제품군별 공급 단계 ---------------------------------------------
SG = ["콘셉트", "수주(고객 비공개)", "수주(고객·차종 공개)", "양산 적용"]
SG_DEF = {
    "콘셉트": "전시·개발 착수·협력 발표 단계다.",
    "수주(고객 비공개)": "수주가 공식 확인됐지만 고객이 비공개다.",
    "수주(고객·차종 공개)": "고객과 차종이 공개된 수주다.",
    "양산 적용": "양산 차량에 탑재돼 출하됐다.",
}
STAGE_LEAD = ("양산 단계는 텔레매틱스·차량용 OLED·LG이노텍 통신·조명·카메라 같은 기존 강점이다. 인포테인먼트·캐빈 시스템은 GV90에서 고객과 차종이 공개됐다. "
              "AI 신영역 여섯 가운데 고객·차종이 공개된 것은 르노 통합 콕핏과 LG유플러스 AI 에이전트 두 건이고, 라이다는 고객 비공개(잠정), AI 캐빈·ADAS·배터리 SW는 콘셉트다.")
CUST = {"기존 강점": "platform", "AI 신영역": "brand"}
CUST_DEF = {"기존 강점": "AI 이전부터 매출이 있던 제품군이다.", "AI 신영역": "SDV·AI 캐빈·AI 에이전트·센싱·배터리 SW처럼 AI로 새로 여는 제품군이다."}
# (제품군, 단계, 잠정, 구분, 근거, 기록)
STAGES = [
    ("텔레매틱스 (LG전자)", "양산 적용", False, "기존 강점", "2025년 4분기 점유율 23%(1위), 5G R16 텔레매틱스 유럽 프리미엄 완성차 양산(고객 비공개), 인도 승용차 TCU 프로그램 확보(2028년 양산 목표)", ["L3-M-003", "L3-E-016", "L3-E-017"]),
    ("인포테인먼트·캐빈 시스템 (LG전자)", "수주(고객·차종 공개)", False, "기존 강점", "제네시스 GV90 6종(CID·통합 인포테인먼트·ACP·후석 ccRC·콘솔 화면·CCU 2.0). 양산 출하 시점은 원문 미확인", ["L3-E-013", "L3-E-015"]),
    ("차량용 OLED (LG디스플레이)", "양산 적용", False, "기존 강점", "점유율 15.9%(2위, 집계 기관 확인 필요), 완성차 10여 곳 공급. GV90 패널은 삼성디스플레이 공급 보도", ["L3-M-005", "L3-E-014"]),
    ("통신 모듈·조명·카메라 (LG이노텍)", "양산 적용", False, "기존 강점", "모빌리티솔루션 3분기 매출 4,811억 원(+6.8%), 북미 고객 차량 카메라 증가, 고객명 비공개", ["L3-M-008"]),
    ("통합 콕핏·SDV (LG전자)", "수주(고객·차종 공개)", False, "AI 신영역", "르노 New Trafic E-Tech Electric 공급 발표, 양산 시점·규모 비공개", ["L3-E-006"]),
    ("차량용 AI 에이전트 (LG유플러스)", "수주(고객·차종 공개)", False, "AI 신영역", "익시 드라이빙, KGM 신형 렉스턴 PHEV(2027년 1월 출시 예정)에 첫 탑재, 공급 규모·수익 모델 비공개", ["L3-E-008"]),
    ("AI 캐빈·윈드실드 디스플레이 (LG전자)", "콘셉트", False, "AI 신영역", "AI 캐빈 플랫폼, Gemini 통합 발표(고객명 없음), 윈드실드 디스플레이 PoC·양산 프로그램 미확정", ["L3-E-001", "L3-E-009", "L3-E-020"]),
    ("ADAS·HPC (LG전자)", "콘셉트", False, "AI 신영역", "DRIVE Hyperion 기반 개발, 12월 HPC/ADAS개발담당 신설, 고객·수주 미공개", ["L3-E-004", "L3-E-019"]),
    ("라이다·센싱 (LG이노텍)", "수주(고객 비공개)", True, "AI 신영역", "Aeva 공동 라이다 2028년 '글로벌 완성차' 탑재 목표(언론 보도), 데이터 수집 차량·SAM 공개, 회사는 고객·수주 미공개", ["L3-M-004", "L3-E-024", "L3-E-011"]),
    ("배터리 SW (LG에너지솔루션)", "콘셉트", False, "AI 신영역", "SDVerse에 5종 등록, 3분기까지 고객·수익 모델 미공개", ["L3-M-006"]),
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
    ("판정 단계: 공급 단계", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시: 제품군 구분", ["구분", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
], extra_rules=[L_RULE, "포털 게이지는 AI 신영역만 센다. 기존 강점은 비교 기준으로 남긴다."])
LEDGER_LEAD = "수익을 판단할 수 있는 수치다. 이익률은 발표 수치로 계산했고, 경쟁사 수치는 정의(조정 EBIT·그룹 전체)가 달라 나란히만 둔다. 수주잔고 금액은 2·3분기 모두 공개되지 않아 4분기 실적에서 다시 확인한다."
LEDGER = [
    ("VS 3분기 매출·영업이익", "2조 8,261억 원 · 1,903억 원 (둘 다 3분기 최대)", "LG전자 실적 발표", "2026-Q3", "실적", ["L3-M-007"]),
    ("VS 3분기 영업이익률", "약 6.7% (계산)", "LG전자 실적 발표", "2026-Q3", "실적", ["L3-M-007"]),
    ("VS 1~3분기 누적", "매출 8조 9,164억 원(+6.9%) · 영업이익 5,932억 원(+48.0%) · 이익률 약 6.7%(계산)", "전자신문", "2026-Q1~Q3", "실적", ["L3-M-009"]),
    ("VS 2분기", "매출 3조 259억 원(+6.2%) · 영업이익률 6.3%", "LG전자 IR", "2026-Q2", "실적", ["L3-M-001"]),
    ("VS 수주잔고", "금액 비공개", "LG전자 실적 발표", "2026-Q3", "미공개", ["L3-M-007", "L3-M-001"]),
    ("Tier 1 비교 (2026)", "Aumovio 3.5%(조정 EBIT, 3분기) · 보쉬 그룹 4.6%(상반기) · 콘티넨탈 계속사업 14.9%(타이어 중심, 비교 불가)", "Reuters·Continental", "2026", "실적(정의 다름)", ["L3-M-013", "L3-M-014", "L3-M-012"]),
    ("VS 1분기 vs Tier 1 (R1 기준)", "6.9% vs 보쉬 모빌리티 1.8%·콘티넨탈 3.9% (경쟁사는 전년 연간)", "분기보고서·언론", "2026-Q1", "실적", ["L3-M-002"]),
    ("LG이노텍 모빌리티솔루션", "3분기 매출 4,811억 원(+6.8%, 전사의 약 7.6%), 부문 이익 비공개", "LG이노텍 실적 발표", "2026-Q3", "실적", ["L3-M-008"]),
    ("LG이노텍 센싱 매출", "2030년 약 2조 원 (모빌리티 전체 약 5조 원)", "LG이노텍", "2026-04", "목표", ["L3-M-004"]),
    ("LG전자 인도법인 B2B 비중", "10~11% → 3년 안 15% 이상", "CEO스코어데일리", "2026-12", "목표", ["L3-E-018"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: AI 신영역 6개 중 고객·차종 공개 수주 이상 2개(R1은 5개 중 1개). 기존 강점은 GV90으로 인포테인먼트 고객 공개가 더해졌다."
# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L3-T1": "VS 매출·이익", "L3-T2": "글로벌 Tier 1 대비 수익성", "L3-T3": "텔레매틱스·인포테인먼트 점유율",
                   "L3-T4": "통합 콕핏·SDV 수주", "L3-T5": "센싱 사업", "L3-T6": "차량용 디스플레이",
                   "L3-T7": "배터리 SW", "L3-T8": "AI 기능 양산"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문 또는 주요 언론 보도로 확인했다. "
                "T4 통합 콕핏·SDV 수주와 T8 AI 기능 양산은 수치 대신 사건으로 추적한다(고객·차종 공개 공급 3건, AI 기능 양산 0건이며 KGM 렉스턴 PHEV가 2027년 1월 출시 예정). "
                "T6 LG디스플레이 차량용 매출 비중 약 10%는 C 출처뿐이라 원문 미확인으로 두고, 경쟁사 이익률은 정의 차이를 표시했다.")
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

page = f"""<title>L3 LG AI 모빌리티 · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L3 · AI Mobility / SDV·AIDV</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 공급 범위가 넓어질까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>제품군별 공급 단계 <small>기존 강점과 AI 신영역 · 수익 수치</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">수익 수치</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>항목</th><th>값</th><th>출처</th><th>시점</th><th>종류</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L3-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L3-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "제품군별 공급 단계", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = 'AI 신영역 공개 수주 2건'
SIGNAL_GAUGE = 'AI 신영역 6개 중 고객 공개 수주 이상'
SIGNAL_FRONTIER = '통합 콕핏·AI 에이전트·라이다'
signal = {"question": 'L3', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if r[3] == "AI 신영역" and SG.index(r[1]) >= 2), "of": sum(1 for r in STAGES if r[3] == "AI 신영역")}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if r[3] == "AI 신영역"]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
