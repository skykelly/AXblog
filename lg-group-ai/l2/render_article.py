"""records.jsonl → 아티클 HTML (L2 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 적용 영역별 증거 수준 → 핵심 지표 → 미확인·경고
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

TITLE = "LG의 피지컬 AI는 현장에서 어디까지 성과를 냈나"
QUESTION = "LG는 AI를 공장·물류·로봇·가전의 물리적 작동에 어떻게 적용하며, 실제 성능과 사업 성과는 어디까지 확인되는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 LG의 피지컬 AI가 사업 성과로 확인된 곳은 여전히 공장이다. LG전자 스마트팩토리 수주는 언론 보도 기준 출범 2년 만에 누적 1조 원을 넘었고(회사 공식 자료 미확인), LG CNS 공장 운영 AI는 설비 10만 개 이상에 적용돼 고객 공장 실측 수치를 냈다. "
            "로봇은 준비가 빨라졌지만 성과 수치는 없다. 클로이드는 자사 테네시 공장에서 PoC를 마치고 UL 3115 안전 인증을 받았고, LG CNS 물류 휴머노이드는 20곳 넘는 PoC에서 본사업 전환을 말하지만 건수·금액이 없다. 공개된 성능 수치의 대부분은 자사 공장 측정이거나 회사 기대치다.")
ONE_LINE_BASIS = ["L2-I-001", "L2-I-002", "L2-I-003", "L2-I-008", "L2-I-009", "L2-I-004", "L2-I-005"]
ANSWER_ROWS = [
    ("상용 계약·성과", "공장. LG전자 스마트팩토리 수주 2024년 약 3,000억 원·2025년 약 5,000억 원·2026년 상반기 4,000억 원, 누적 1조 원 이상(언론 보도). Factova Control 설비 10만 개+, 고객 배터리 공장 합격품 90%+·전자 공장 생산성 +20%. 12월 스마트팩토리사업센터 출범, 지멘스 출신 영업 책임자 영입.", ["L2-M-001", "L2-M-003", "L2-E-012", "L2-E-025"]),
    ("외부 실증", "물류 휴머노이드. 컬리 PoC·LX판토스 청라 협약 2건 유지, PhysicalWorks PoC 고객 20곳+(5월·12월 같음). 본사업 전환은 회사 서술뿐, 건수·금액 미공개. 금액이 공개된 계약은 LG전자 데이터팩토리 인프라 1,897억 원(그룹 내부).", ["L2-E-005", "L2-E-007", "L2-M-004", "L2-E-013", "L2-E-015"]),
    ("내부 실증", "로봇. 클로이드 테네시 공장 PoC 1건 완료(결과 수치 미공개), UL 3115 안전 인증. 이족보행형 2027년 1월 CES 공개, 하반기 연구·교육기관 초기 상용화 계획. 액추에이터는 창원 파일럿 라인, 외부 수주 미공개.", ["L2-E-011", "L2-E-026", "L2-E-010", "L2-E-023", "L2-E-021"]),
    ("상용 출시", "가전. 홈 허브 씽큐 온 출시, 애플 공동 개발 IoT 기기 7종 출시 예고. 가정용 로봇 상용화는 2030년 전후로 보도.", ["L2-E-001", "L2-E-019", "L2-E-021"]),
    ("증거의 질", "자사 공장(테네시 자동화율 약 70%, 창원 생산성 +17%)과 회사 기대치·내부 측정(로봇 생산성 +15%, 베어로보틱스 추론 시간 500ms → 60ms)이 대부분. 외부 고객 실측은 고객명 비공개 Factova 사례뿐. 학습 데이터 확보량은 보도마다 17만·50만 시간으로 다름.", ["L2-M-010", "L2-M-002", "L2-M-004", "L2-E-014", "L2-M-009", "L2-I-005"]),
    ("매출 공개", "LG전자·LG CNS 모두 로봇 매출을 따로 공개하지 않는다. LG CNS 스마트엔지니어링 3분기 매출 2,945억 원(전년 동기 -3.9%), LG전자 B2B 3분기 매출 6조 1,000억 원(+3.4%).", ["L2-M-006", "L2-M-008", "L2-I-009"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 LG의 피지컬 AI가 사업 성과로 확인된 곳은 공장이다. LG전자 스마트팩토리 외부 수주가 2년 새 약 5,000억 원이 됐고, LG CNS 공장 운영 AI는 설비 10만 개 이상에 적용돼 한 배터리 공장에서 한 달 만에 합격품 비중 90% 이상을 냈다. "
               "물류 휴머노이드는 컬리·LX판토스와의 외부 실증 단계이고, 가전에서는 홈 허브(씽큐 온)가 출시됐지만 홈 로봇 CLOiD는 아직 실험실 안이다. 공개된 성능 수치의 대부분은 자사 공장 측정이거나 회사가 기대하는 값이다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "스마트팩토리 수주 보도가 연도별 값과 누적 1조 원으로 바뀌어 '2년 새 약 5,000억 원'을 고쳤다(정의는 여전히 확인 필요). 클로이드가 자사 공장 PoC와 UL 3115 인증을 거쳐 '실험실 안'에서 자사 공장 실증으로 옮겼고, LG CNS의 본사업 전환 서술을 넣었다. '공장만 사업 성과' 판정은 그대로다.",
     ["L2-M-001", "L2-E-011", "L2-E-026", "L2-E-013"]),
    ("해석 · 물류 로봇·휴머노이드", "상용 계약과 실측 성과는 아직 없다.", "본사업 전환 서술은 있으나 건수·금액·고객명은 없고, 외부 고객 실측 성과도 없다.",
     "LG CNS 3분기 보도자료가 PoC를 본사업으로 전환해 수주를 확대하고 있다고 밝혀 단정을 고쳤다(단정반증).", ["L2-I-003", "L2-E-013"]),
    ("영역 · 가전 — 홈 로봇 (CLOiD)", "내부 실증 (CES 공개, '내년 현장 투입' 계획)", "내부 실증 유지 (테네시 공장 PoC 1건 완료, UL 3115 안전 인증)",
     "계획이 자사 공장 실증으로 바뀌었다. 결과 수치와 외부 현장이 없어 단계는 그대로 둔다.", ["L2-E-011", "L2-E-026", "L2-I-008"]),
    ("영역 · 물류 로봇·휴머노이드", "외부 실증", "외부 실증 유지",
     "본사업 전환은 회사 서술뿐이고 고객명·금액이 있는 상용 계약 발표가 없어 상용 계약으로 올리지 않았다.", ["L2-E-013", "L2-M-004", "L2-I-009"]),
    ("성능 수치 원장", "5줄 (외부 고객 실측 2줄)", "9줄 (외부 고객 실측 2줄 그대로)",
     "테네시 공장 자동화율, 클로이드 PoC(수치 없음), 베어로보틱스 내부 측정 추론 시간, 학습 데이터 확보량(상충)을 더했다. 새 외부 고객 실측 수치는 없다.", ["L2-M-010", "L2-E-011", "L2-E-014", "L2-M-009"]),
    ("포털 칩 · 게이지", "공장만 사업 성과 · 5개 중 1개", "공장만 사업 성과 · 5개 중 1개 (유지)",
     "단계를 올릴 근거(고객명·금액이 있는 상용 계약, 외부 고객 실측)가 새로 확정되지 않았다.", ["L2-I-001", "L2-I-003"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">'공장만 사업 성과' 판정과 영역별 단계는 유지했다. 바뀐 문장과 근거만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("공장은 LG 피지컬 AI 가운데 사업 성과가 가장 분명한 영역이다. 언론 보도(회사 관계자 인용)로는 LG전자 스마트팩토리 수주가 2024년 약 3,000억 원, 2025년 약 5,000억 원, 2026년 상반기 4,000억 원으로 출범 2년 만에 누적 1조 원을 넘었다. "
     "같은 5,000억 원을 수주잔고로 쓴 보도도 있어 정의와 계열사 물량 포함 여부는 확인되지 않았다. LG전자는 12월 스마트팩토리 조직을 영업·마케팅 조직을 갖춘 사업센터로 바꾸고 지멘스 출신 영업 책임자를 영입했다. 외부 고객명이 알려진 곳은 로지스밸리 1곳이다.",
     ["L2-M-001", "L2-E-012", "L2-E-025", "L2-E-008", "L2-I-001"]),
    ("LG CNS 공장 운영 AI Factova Control은 설비 10만 개 이상에 적용됐고, 고객 배터리 공장에서 한 달 만에 합격품 비중 90% 이상, 전자 공장에서 생산성 약 20% 향상을 냈다. R1 이후 새 고객 수치는 없다. "
     "스마트엔지니어링 부문 3분기 매출은 2,945억 원으로 계열사 발주 감소 탓에 전년 동기보다 3.9% 줄었다. 회사는 스마트팩토리 대외 사업이 올해 전년의 약 2배가 될 것으로 예상했지만 대외 사업 규모는 밝히지 않았다.",
     ["L2-M-003", "L2-M-006", "L2-I-002"]),
    ("물류 로봇과 휴머노이드는 외부 실증 단계에 머물러 있다. PhysicalWorks PoC 고객은 5월과 12월 모두 '20곳 이상'이고, 물류 휴머노이드 협약은 컬리·LX판토스 2건 그대로다. LG CNS는 PoC를 본사업으로 전환해 수주를 늘리고 있다고 밝혔지만 건수·금액·고객명은 없다. "
     "금액이 공개된 로봇 관련 계약은 LG전자 데이터팩토리 인프라 1,897억 원(3년)으로 그룹 내부 거래다. 12월 가트너 피지컬 AI 서비스 보고서에 Specialist로 등재됐지만 성과 지표는 아니다.",
     ["L2-M-004", "L2-E-005", "L2-E-007", "L2-E-013", "L2-E-015", "L2-E-016", "L2-I-003", "L2-I-009"]),
    ("R1 이후 가장 많이 움직인 곳은 LG전자 로봇이다. 클로이드는 가정보다 먼저 테네시 세탁기 공장 실제 공정에서 PoC를 마쳤고, 이 데이터로 산업용 로봇 VLA에 대한 UL 3115 안전 인증을 받았다. 이족보행형은 2027년 1월 CES에서 공개되고 하반기 연구·교육기관 초기 상용화가 계획돼 있다. "
     "액추에이터 악시움은 창원 파일럿 라인에서 양산을 준비하며 2027년 외부 판매를 계획한다. PoC 결과 수치, 액추에이터 수주, 로봇 매출은 공개되지 않았다. CEO는 같은 작업을 1,000번째에도 실패 없이 해내야 실험실을 떠날 수 있다고 썼다.",
     ["L2-E-011", "L2-E-026", "L2-E-010", "L2-E-023", "L2-E-021", "L2-M-008", "L2-E-027", "L2-I-008", "L2-I-010"]),
    ("가전에서는 홈 허브가 출시 단계, 홈 로봇은 내부 실증 단계다. 씽큐 온에 이어 애플과 공동 개발한 IoT 기기 7종의 연내 북미·영국 출시가 예고됐고, LG전자는 AI홈 목표를 '제로 레이버 홈'으로 내세웠다. 가정용 로봇 상용화는 2030년 전후로 보도됐다.",
     ["L2-E-001", "L2-E-019", "L2-E-024", "L2-E-021", "L2-I-004"]),
    ("성능 증거는 여전히 자사 측정 중심이다. 테네시 공장 자동화율 약 70%·로봇 약 300대와 창원 등대공장 생산성 17%는 자사 공장 수치다. 베어로보틱스 추론 시간 단축은 내부 측정이고, PhysicalWorks 효과는 기대치다. 학습 데이터 확보량은 보도마다 17만 시간과 50만 시간으로 엇갈린다. "
     "LG는 로봇 밸류체인을 계열사로 나눠 맡고(LG전자 하드웨어·액추에이터, LG CNS 플랫폼·통합), 클로이드는 공장 → 외부 사업장 → 물류 → 상업 공간 → 가정 순으로 넓힐 계획이다. 로봇 파운데이션 모델은 NVIDIA·스킬드AI 같은 외부 협력에 기댄다.",
     ["L2-M-010", "L2-M-002", "L2-E-014", "L2-M-004", "L2-M-009", "L2-M-007", "L2-I-005", "L2-E-018", "L2-E-017", "L2-I-006"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 LG전자 로봇에 몰렸다. 9월 클로이드 확대 순서 제시, 11월 테네시 공장 PoC 완료와 국내 휴머노이드 안전 평가 협약, 12월 CES 2027 이족보행 공개 예고와 UL 3115 인증이다. "
               "스마트팩토리는 사업센터 출범과 영업 책임자 영입으로 외부 영업 조직을 갖췄다. LG CNS는 본사업 전환을 말했지만 새 물류 휴머노이드 협약은 없었다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 로봇·휴머노이드가 실증을 넘어 상용 계약과 외부 고객 실측 성과로 이어지는지, "
                 "아니면 성과가 계속 자사 공장 수치와 기대 효과에 머무는지다. R2에서는 액추에이터 외부 수주, 이족보행 클로이드 연구용 판매, LG CNS 스마트엔지니어링 연간 매출에 대한 세부 전망 3건을 더했다. "
                 "청라 실증 공간 구축 전망(12-31 마감)은 12-26까지 완공 발표가 없다.")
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

# 5. 적용 영역별 증거 수준과 성능 수치 원장 -------------------------
SG = ["내부 실증", "외부 실증", "상용 계약", "사업 성과"]
SG_DEF = {
    "내부 실증": "자사 공장·시설에 적용했다.",
    "외부 실증": "외부 고객 현장에서 PoC·실증을 한다 (고객이나 현장 공개).",
    "상용 계약": "외부 고객과의 유료 계약이나 정식 판매가 확인됐다.",
    "사업 성과": "외부 수주·매출 금액이 공개됐다.",
}
STAGE_LEAD = ("공장 쪽이 가장 앞서 있다. LG전자 외부 스마트팩토리는 수주 금액이 보도돼 사업 성과 단계지만 회사 공식 자료가 아니어서 잠정이고, 성능 수치는 자사 공장 기준이다. "
              "LG CNS 공장 운영 AI는 외부 고객 실측 수치가 있다. 물류 로봇·휴머노이드는 외부 실증, 홈 로봇 클로이드는 자사 공장 PoC를 마친 내부 실증 단계다. R1 대비 단계 변화는 없다.")
CUST = {"외부 고객 실측": "brand", "자사 공장": "platform", "회사 기대치": "agent", "수치 없음": "contest"}
CUST_DEF = {"외부 고객 실측": "외부 고객 현장에서 잰 수치다.", "자사 공장": "LG 자체 공장에서 잰 수치다.",
            "회사 기대치": "실측이 아닌 목표·예상치다.", "수치 없음": "공개된 성능 수치가 없다."}
# (영역, 단계, 잠정, 성능 수치 출처, 근거, 기록)
STAGES = [
    ("공장 — 외부 스마트팩토리 (LG전자)", "사업 성과", True, "자사 공장", "수주 2025년 약 5,000억 원·누적 1조 원 이상(언론 보도, 회사 공식 자료 미확인), 12월 스마트팩토리사업센터 출범. 성과 수치는 창원·테네시 자사 공장 기준", ["L2-M-001", "L2-E-012", "L2-M-002", "L2-M-010"]),
    ("공장 — 운영 AI (LG CNS Factova)", "상용 계약", False, "외부 고객 실측", "설비 10만 개+, 배터리 공장 합격품 90%+·전자 공장 생산성 +20%(고객명 비공개). R1 이후 새 고객 수치 없음, 스마트엔지니어링 3분기 매출 2,945억 원(-3.9%)", ["L2-M-003", "L2-M-006"]),
    ("물류 로봇·휴머노이드 (LG CNS)", "외부 실증", False, "회사 기대치", "컬리 PoC, LX판토스 청라 협약, PoC 고객 20곳+(5월·12월 같음). 본사업 전환은 회사 서술뿐, 건수·금액 미공개", ["L2-E-005", "L2-E-007", "L2-M-004", "L2-E-013"]),
    ("가전 — 홈 허브 (씽큐 온)", "상용 계약", False, "수치 없음", "씽큐 온 출시, 애플 공동 개발 IoT 기기 7종 출시 예고. 이용·성과 수치 미공개", ["L2-E-001", "L2-E-019"]),
    ("가전 — 홈 로봇 (CLOiD)", "내부 실증", False, "수치 없음", "테네시 공장 PoC 1건 완료(결과 수치 미공개), UL 3115 안전 인증, 이족보행형 2027년 1월 공개 예정", ["L2-E-011", "L2-E-026", "L2-E-010"]),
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
    ("판정 단계: 증거 수준", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시: 성능 수치의 출처 (강한 순)", ["판정", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
], extra_rules=[L_RULE])
LEDGER_LEAD = "공개된 성능 수치를 한 줄씩 기록하고, 측정 주체와 근거 종류를 표시했다. R2에서 4줄을 더했지만 '외부 고객 실측' 줄은 R1과 같은 2줄이다."
LEDGER = [
    ("생산성 +17%, 품질 비용 -70%, 에너지 효율 +30%", "LG전자 창원 등대공장", "LG전자", "2024 발표", "자사 공장", ["L2-M-002"]),
    ("공정 자동화율 약 70%, 산업용 로봇 약 300대", "LG전자 테네시 세탁기 공장", "LG전자", "2026-11", "자사 공장", ["L2-M-010"]),
    ("클로이드 PoC 1건 완료, 처리량·성공률 미공개", "테네시 세탁기 라인", "LG전자", "2026-11", "자사 공장 (수치 없음)", ["L2-E-011"]),
    ("합격품 비중 90%+ (1개월), 불량 반품 비용 -70%", "배터리 공장 (고객명 비공개)", "LG CNS", "2026-05", "외부 고객 실측", ["L2-M-003"]),
    ("작업 생산성 +20%, 공정 데이터 90%+ 자동 수집", "전자 공장 (고객명 비공개)", "LG CNS", "2026-05", "외부 고객 실측", ["L2-M-003"]),
    ("로봇 투입 기간 수개월 → 1~2개월", "PhysicalWorks Forge", "LG CNS", "2026-05, 12월 같은 표현", "회사 기대치", ["L2-M-004"]),
    ("생산성 +15% 이상, 운영비 최대 -18%", "로봇 100대 운영 (Baton)", "LG CNS", "2026-05", "회사 기대치", ["L2-M-004"]),
    ("GR00T 추론 시간 약 500ms → 약 60ms", "베어로보틱스 휴머노이드 KR1", "베어로보틱스", "2026-10", "회사 내부 측정", ["L2-E-014"]),
    ("학습 데이터 10만 시간(연말 목표) / 17만 시간 / 50만 시간(확보 보도)", "LG 데이터팩토리·현장", "LG전자", "2026-08 ~ 11", "회사 목표·자사 집계 (상충)", ["L2-M-007", "L2-M-009"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: 공장은 사업 성과까지 왔지만 성능 증거는 자사 공장 중심이고, 로봇·휴머노이드는 외부 실증, 홈 로봇은 자사 공장 실증 단계다 (R1 판정 유지, R2에서 로봇 준비 근거 보강)."

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L2-T1": "스마트팩토리 외부 수주", "L2-T2": "자사 공장 성과", "L2-T3": "공장 운영 AI 적용·성과",
                   "L2-T4": "로봇 운영 플랫폼", "L2-T5": "물류 휴머노이드 실증", "L2-T6": "로봇 사업 체계",
                   "L2-T7": "가전 피지컬 AI", "L2-T8": "조직·투자"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문 또는 주요 언론 보도로 확인했다. "
                "T5 물류 휴머노이드 실증, T7 가전 피지컬 AI는 수치 대신 사건으로 추적한다. 로봇·스마트팩토리 매출은 LG전자·LG CNS 모두 따로 공개하지 않아 규모 미확인으로 둔다. 자사 공장 수치와 회사 기대치는 외부 고객 성과와 구분해 표시했다. 같은 지표라도 출처마다 다른 값은 합치지 않고 나란히 둔다.")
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

page = f"""<title>L2 LG 피지컬 AI · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L2 · Physical AI / Smart Manufacturing</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 실증이 성과가 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>적용 영역별 증거 수준 <small>영역별 · 성능 수치 원장</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">성능 수치 원장</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>수치</th><th>대상</th><th>측정 주체</th><th>시점</th><th>근거 종류</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L2-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L2-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "적용 영역별 증거 수준", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '공장만 사업 성과'
SIGNAL_GAUGE = '적용 영역 5개 중 사업 성과'
SIGNAL_FRONTIER = '물류 로봇 외부 실증'
signal = {"question": 'L2', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if r[1] == "사업 성과"), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
