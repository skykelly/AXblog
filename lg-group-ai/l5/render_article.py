"""records.jsonl → 아티클 HTML (L5 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 분야별 연구 단계 → 핵심 지표 → 미확인·경고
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

TITLE = "AI가 찾은 소재·신약은 어디까지 제품이 됐나"
QUESTION = "AI가 소재·배터리·신약의 탐색과 개발을 얼마나 개선하며, 연구 결과는 실험·제품·사업화로 어디까지 이어지는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 AI는 LG의 탐색·설계 단계를 크게 줄였다. 화장품 소재 탐색이 약 22개월에서 하루로, 탈모 소재 후보 42만 개 선별이 하루로, LG에너지솔루션의 셀 최적 설계가 2주 이상에서 하루 안으로 줄었다(모두 회사 발표, '22개월'은 보도마다 정의가 다름). "
            "그러나 AI로 찾은 물질 가운데 제품·임상까지 간 것은 아직 없다. 가장 앞선 탈모 소재 '람시딜'은 학회에서 효과를 발표하고 제품화를 준비 중이고, 신약은 발견 단계(가장 이른 일정은 mRNA 항암백신의 2029년 임상 진입 목표)다. "
            "실험 자동화는 배터리의 코인셀 자동 제조만 가동 중이며, 연내 가동 목표였던 LG AI연구원 자율실험실은 가동 발표가 없다.")
ONE_LINE_BASIS = ["L5-I-001", "L5-I-002", "L5-I-004", "L5-I-008"]
ANSWER_ROWS = [
    ("개선 폭 (결과)", "탐색: 화장품 소재 약 22개월 → 1일, 42만 후보 → 1일. 설계: LG에너지솔루션 셀 최적 설계 2주 이상 → 하루 안(약 90%), 소재 조성 시뮬레이터 개발 30일 → 1일. 모두 회사 발표이고 외부 검증은 없다.", ["L5-M-001", "L5-M-002", "L5-M-009"]),
    ("개선 폭 (목표)", "개발 기간: LG화학 항체 발굴 5년 이상 → 절반, LG에너지솔루션 배터리 개발 → 절반. 전체 기간 결과치는 미공개.", ["L5-M-003", "L5-M-004"]),
    ("가장 앞선 것", "화장품 원료 람시딜: 실험 검증(세계모발학회 발표), 제품화 준비. 12월까지 적용 제품 출시 발표 없음.", ["L5-M-002", "L5-F-001"]),
    ("발견 단계", "신약: D&D Pharmatech 경구 펩타이드, LabGenius 다중항체(옵션 계약), LG화학 MediX 에이전트(후보명 미공개), mRNA 항암백신(2027년 전임상·2029년 임상 목표).", ["L5-E-002", "L5-E-003", "L5-E-014", "L5-E-007"]),
    ("실험 자동화", "LG에너지솔루션 코인셀 자동 제조 가동. LG AI연구원 자율실험실은 2026년 안 가동 목표였으나 12월 26일 기준 가동 발표 없음.", ["L5-E-011", "L5-E-009", "L5-I-008"]),
    ("외부 사업", "LG CNS 동아쏘시오 AI 신약 플랫폼 구축, Elsevier Reaxys 적용, 한국화학연구원 협약. 계약 규모·매출은 미공개.", ["L5-E-012", "L5-E-010", "L5-E-008"]),
    ("연구 역량", "특허 출원 1,131건(2026년 11월), 논문 368편(9월). 벤치마크 종합 2위(7월 회사 발표)는 12월 리더보드에서 확인되지 않음.", ["L5-M-010", "L5-M-008", "L5-M-006", "L5-M-011"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 AI는 LG의 탐색 단계를 크게 줄였다. 화장품 소재 4,000만 건 검토가 22개월에서 하루로, 탈모 소재 후보 42만 개 선별이 하루로 줄었다(회사 발표). "
               "그러나 AI로 찾은 물질 가운데 제품·임상까지 간 것은 아직 없다. 가장 앞선 탈모 소재 '람시딜'은 학회에서 효과를 발표하고 제품화를 준비 중이고, 신약(펩타이드·항체)은 발견 단계, 배터리는 자동 실험 루프를 만든 단계다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "제품·임상 진입 0건이라는 결론은 그대로다. LG에너지솔루션의 셀 설계 단축 결과치(회사 발표)를 더했고, '22개월'의 정의가 보도마다 달라 병기했다. 신약에 mRNA 항암백신 일정(목표)을, 실험 자동화에 자율실험실 연내 가동 목표의 미이행 상태를 더했다.",
     ["L5-M-009", "L5-M-001", "L5-E-007", "L5-E-009", "L5-I-008"]),
    ("신약 행 · 범위와 연구 주도", "신약 — 항체 (LG화학) · 외부 협력", "신약 — 항체·mRNA 백신 (LG화학) · 자체+외부",
     "LG화학이 자체 플랫폼 MediX를 AI 에이전트로 넓혀 후보 사례를 밝혔고, AI 신항원 예측 기반 mRNA 항암백신을 자체 개발 중이다. 단계는 가상 탐색 그대로다.",
     ["L5-E-003", "L5-E-014", "L5-E-007"]),
    ("기간 단축 원장 · 결과 줄", "탐색 2건(화장품)", "탐색 2건 + 설계 2건(배터리)",
     "LG에너지솔루션이 셀 최적 설계와 소재 조성 시뮬레이터 개발 기간의 단축 결과를 처음 공개했다. 전체 개발 기간은 여전히 목표다.",
     ["L5-M-009", "L5-M-004", "L5-I-004"]),
    ("연구 역량 · 벤치마크", "LeMat-GenBench 종합 2위", "2위(7월 회사 발표), 12월 리더보드 미확인",
     "12월 공개 리더보드 상위 10위에 LG 이름의 모델이 없고 소속이 표시되지 않는다. 순위 하락으로 단정하지 않고 확인 필요로 둔다.",
     ["L5-M-006", "L5-M-011", "L5-I-006"]),
    ("분석 전망", "세부 전망 6건", "세부 전망 8건",
     "mRNA 항암백신 전임상 발표(2027년 말)와 자율실험실 가동 공개(2027년 6월 말) 전망을 더했다.",
     ["L5-F-007", "L5-F-008"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">포털 칩(제품·임상 진입 0건)과 게이지(연구 분야 5개 중 실험 검증 이상 2개)는 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("AI는 후보를 찾고 설계하는 시간을 크게 줄였다. LG AI연구원은 EXAONE Discovery로 화장품 소재 탐색을 약 22개월에서 하루로 줄였다고 밝혔고, LG생활건강과 함께 42만 개 넘는 후보에서 탈모 관리 소재 '람시딜'을 하루 만에 골라냈다. "
     "'22개월'은 2월 보도에서는 4,000만 건 검토 기간, 9월 보도에서는 소재 하나를 개발하는 기간으로 설명돼 정의가 다르다. "
     "LG에너지솔루션은 2026년 12월 셀 최적 설계가 2주 이상에서 하루 안으로, 소재 조성 시뮬레이터 개발이 30일에서 하루로 줄었다고 밝혔다. 모두 회사 발표이며 독립 검증은 없다.",
     ["L5-M-001", "L5-M-002", "L5-M-009", "L5-I-001"]),
    ("탐색에서 제품까지의 거리는 아직 멀다. AI로 찾은 물질 가운데 제품이 되거나 임상에 들어간 것은 없다. 가장 앞선 람시딜은 학회에서 효과를 발표하고 제품화를 준비 중이지만, 12월까지 적용 제품 출시 발표는 없다. "
     "신약은 D&D Pharmatech 경구 펩타이드와 LabGenius 다중항체 모두 발견 단계다. LG화학은 11월 자체 플랫폼 MediX를 AI 에이전트로 넓혀 후보 활성 개선 사례를 밝혔지만 후보명과 개선 폭은 공개하지 않았다. "
     "가장 이른 임상 일정은 AI 신항원 예측 기반 mRNA 항암백신의 2029년 임상 진입 목표다. 외부에서는 AI 신약의 임상 영향이 아직 제한적이라는 평가가 나왔다.",
     ["L5-M-002", "L5-E-002", "L5-E-003", "L5-E-014", "L5-E-007", "L5-E-016", "L5-I-002"]),
    ("AI 제안을 실험으로 확인하는 자동화는 배터리에서 먼저 가동됐다. LG에너지솔루션은 AI가 좁힌 전해질 후보를 자동 설비로 시험하고, 과천 R&D 캠퍼스에서 코인셀 자동 제조를 운영한다. "
     "다만 시험 장비마다 데이터 형식이 달라 수작업 전처리가 병목이고, 시료 제작·검증 자동화의 일정은 공개되지 않았다. "
     "LG AI연구원은 2026년 9월 24시간 자율실험실을 연내 가동하겠다고 밝혔으나 12월 26일 기준 가동 발표는 없다. LG화학 MediX의 자동화 실험실 연결도 계획 단계다.",
     ["L5-E-005", "L5-E-011", "L5-M-009", "L5-E-009", "L5-E-014", "L5-I-003", "L5-I-008"]),
    ("개발 기간 단축은 단계별 결과치가 처음 나왔지만 전체 기간은 목표 단계다. LG화학은 통상 5년 넘게 걸리는 항체 후보 발굴을 절반으로, LG에너지솔루션은 배터리 개발 기간 또는 자원을 절반으로 줄이는 것이 목표이며 전체 기간의 측정 결과는 공개되지 않았다. "
     "LG화학은 2030년 핵심 성장사업 매출 비중 30% 이상과 AI 중심 신규 투자를 공시했지만, AI로 발굴한 제품의 매출 목표는 아니다.",
     ["L5-M-003", "L5-M-004", "L5-M-009", "L5-E-015", "L5-I-004"]),
    ("LG의 과학 AI가 외부 조직의 연구 기반에 들어간 사례는 늘었다. LG CNS는 동아쏘시오그룹 AI 신약개발 플랫폼을 약 6개월에 걸쳐 구축했고, LG AI연구원의 화학 비전 AI는 Elsevier Reaxys 데이터 구축에 쓰이며, 한국화학연구원은 EXAONE Discovery를 연구 업무에 쓰고 실험으로 검증하기로 했다. "
     "계약 규모와 매출은 모두 공개되지 않았고, CuspAI 협력체(48개 기관)를 통한 국내 고객 계약 발표도 없다.",
     ["L5-E-012", "L5-E-010", "L5-E-008", "L5-M-007", "L5-E-006", "L5-I-005", "L5-I-009"]),
    ("연구 역량 지표는 늘고 있다. LG AI연구원 특허 출원은 7월 838건, 9월 1,080건, 11월 1,131건이고, 주요 학회 논문은 9월 368편이다. 소재·바이오 특허만 따로 집계한 값은 없다. "
     "신소재 생성 벤치마크 LeMat-GenBench 종합 2위는 7월 회사 발표이며, 12월 공개 리더보드 상위 10위에서는 LG 이름의 모델이 보이지 않고 소속도 표시되지 않아 현재 순위를 확인할 수 없다. "
     "GS칼텍스와 만든 AI 데이터센터용 액침 냉각유 소재처럼, AI for Science가 다른 테마의 소재가 되는 연결도 있다.",
     ["L5-M-005", "L5-M-008", "L5-M-010", "L5-M-006", "L5-M-011", "L5-E-004", "L5-I-006", "L5-I-007"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 협력과 계획 발표가 중심이다. 9월에는 LG AI연구원의 자율실험실 연내 가동 목표, Elsevier Reaxys 적용, LG에너지솔루션의 코인셀 자동 제조 운영이 나왔다. "
               "10월에는 LG화학이 첫 AI 바이오 컨퍼런스에서 mRNA 항암백신 일정을, 11월에는 한국화학연구원 협약과 MediX 에이전트 확장을 밝혔다. 같은 기간 AI 발굴 물질의 제품 출시나 임상 진입 발표는 없다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 AI가 찾은 물질이 제품(람시딜)·전임상(신약)·양산 계획(배터리 소재)으로 넘어가는지, "
                 "아니면 탐색 속도 발표와 협력 계약에 머무는지다. R2에서는 mRNA 항암백신 전임상 발표와 자율실험실 가동 공개에 대한 세부 전망 2건을 더했다. 12월까지 마감된 전망은 없다.")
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
details = sorted([r for r in recs if r["type"] == "전망" and not r.get("scenario")], key=lambda r: (r["due"], r["id"]))
def fextra(r):
    if not r.get("reasoning"): return ""
    return f'<small>판정 조건: {E(r["condition"])}</small><small>예측 근거: {E(r["reasoning"])}</small><small>틀릴 수 있는 이유: {E(r["counter"])}</small>'
frows = "".join(f"""<tr id="{E(r['id'])}"><td class="stmt">{E(r['statement'])}<small>확인 방법: {E(r['method'])}</small>{fextra(r)}</td>
  <td class="asof">{E(r['due'])}</td><td>{side(sign.get(r['id'],{}).get('hit',set()))}</td><td>{side(sign.get(r['id'],{}).get('miss',set()))}</td>
  <td><span class="fstat">{E(r['forecast_status'])}</span></td><td>{tags(r['basis'])}</td></tr>""" for r in details)

# 5. 분야별 연구 단계 --------------------------------------------------
SG = ["가상 탐색", "실험 검증", "제품·임상 진입", "사업화"]
SG_DEF = {
    "가상 탐색": "AI로 후보를 발굴했고, 실험 결과는 공개되지 않았다.",
    "실험 검증": "실험실·동물·소비자 테스트로 효과를 확인한 결과가 공개됐다.",
    "제품·임상 진입": "임상시험이 등록됐거나, 제품명·출시 일정이 공식화됐다.",
    "사업화": "AI가 발굴한 물질로 만든 제품의 판매나 라이선스 수익이 공개됐다.",
}
STAGE_LEAD = ("가장 앞선 분야는 화장품 원료와 기타 소재로, 실험으로 효과를 확인한 단계다. 신약과 배터리 소재는 가상 탐색 단계이고, 제품·임상에 들어간 AI 발굴 물질은 아직 없다. "
              "R2에서 단계가 바뀐 분야는 없다. 배터리는 코인셀 자동 제조가 가동 중이지만 AI로 찾은 소재의 효과를 확인한 결과는 공개되지 않았다.")
CUST = {"자체 플랫폼": "brand", "외부 협력": "platform", "자체+외부": "contest"}
CUST_DEF = {"자체 플랫폼": "LG의 자체 AI 플랫폼으로 연구한다.", "외부 협력": "외부 기업의 AI·실험 역량에 기대어 연구한다.", "자체+외부": "자체 플랫폼과 외부 협력을 함께 쓴다."}
# (분야, 단계, 잠정, 연구 주도, 근거, 기록)
STAGES = [
    ("화장품 원료 (LG생활건강)", "실험 검증", False, "자체 플랫폼", "람시딜: 42만 후보 → 하루, 세계모발학회 효과 발표. 제품명·출시 일정은 미공개이고, 12월 두피 브랜드 보도자료에도 람시딜 언급이 없다", ["L5-M-002", "L5-F-001"]),
    ("기타 소재 (액침 냉각유 등)", "실험 검증", False, "자체+외부", "GS칼텍스와 공동 개발한 AI 데이터센터용 액침 냉각유 실물 공개. 한국화학연구원과 AI 예측·실험 검증 협약", ["L5-E-004", "L5-E-008"]),
    ("배터리 소재 (LG에너지솔루션)", "가상 탐색", False, "자체 플랫폼", "코팅 소재 탐색 AI, 자동 실험 루프, 코인셀 자동 제조 가동. 셀 설계 기간 단축은 공개됐지만 AI 발굴 소재의 효과 결과는 미공개", ["L5-E-005", "L5-E-011", "L5-M-009"]),
    ("신약 — 펩타이드 (LG AI연구원)", "가상 탐색", False, "외부 협력", "D&D Pharmatech과 경구 펩타이드, 발견 단계. 12월까지 후보 진척 발표 없음", ["L5-E-002"]),
    ("신약 — 항체·mRNA 백신 (LG화학)", "가상 탐색", False, "자체+외부", "LabGenius 다중항체 옵션 계약, 자체 MediX 에이전트(후보명 미공개), mRNA 항암백신 2027년 전임상·2029년 임상 목표", ["L5-E-003", "L5-E-014", "L5-E-007"]),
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
    ("판정 단계: 연구 단계", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시: 연구를 누가 주도하는가", ["판정", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
], extra_rules=[L_RULE, "기간 단축은 회사가 밝힌 결과와 목표를 나눠 적는다."])
LEDGER_LEAD = ("AI가 줄였다고 밝힌 기간과, 줄이겠다는 목표를 나눠 적었다. R2에서 배터리 설계 단계의 결과 줄 2개가 더해졌다. 결과 줄은 모두 회사 발표이고, 전체 개발 기간의 결과는 아직 없다.")
LEDGER = [
    ("화장품 소재 탐색 (4,000만 건 검토)", "약 22개월 (정의 차이)", "1일", "결과 (회사 발표)", "2026-02", ["L5-M-001"]),
    ("탈모 소재 후보 42만 개 선별", "—", "1일", "결과 (회사 발표)", "2026-07", ["L5-M-002"]),
    ("배터리 셀 최적 설계", "2주 이상", "하루 안 (약 90%)", "결과 (회사 발표)", "2026-12", ["L5-M-009"]),
    ("배터리 소재 조성 시뮬레이터 개발", "30일", "1일", "결과 (회사 발표)", "2026-12", ["L5-M-009"]),
    ("항체 신약 후보 발굴", "5년 이상", "절반 목표", "목표", "2026-06", ["L5-M-003"]),
    ("배터리 개발 기간·자원", "—", "절반 목표", "목표", "2026-07", ["L5-M-004"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: 가장 앞선 분야는 화장품 원료·기타 소재(실험 검증), 신약·배터리 소재는 가상 탐색 단계(R1 판정 유지). 제품·임상에 들어간 AI 발굴 물질은 아직 없다."

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L5-T1": "탐색 속도", "L5-T2": "실험 검증 결과", "L5-T3": "제품·임상 진입",
                   "L5-T4": "외부 연구 협력", "L5-T5": "개발 기간 단축", "L5-T6": "특허·논문",
                   "L5-T7": "소재 생성 AI 성능", "L5-T8": "외부 플랫폼 사업"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"], r["id"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. "
                "T3 제품·임상 진입(현재 0건)과 T4 외부 연구 협력은 사건으로 추적한다. 탐색 속도와 설계 기간 단축은 회사 발표 수치이고, 전체 개발 기간 단축은 목표치다. "
                "T7 벤치마크 순위는 7월 회사 발표(2위)와 12월 공개 리더보드가 맞지 않아 확인 필요로 표시했다.")
def fmt_val(r):
    v, u = r.get("value"), r.get("unit", "")
    if v is None: return "—"
    s = f"{v:,}" if isinstance(v, int) else (f"{v:g}" if isinstance(v, float) else str(v))
    return f"{s}{'' if u.startswith('%') else ' '}{u}"
mrows = "".join(f"""<tr id="{E(r['id'])}"><td class="ind">{E(r['indicator'])}<small>{E(INDICATOR_NAMES[r['indicator']])}</small></td>
  <td class="stmt">{E(r['statement'])} {'<span class="warn">충돌·주의</span>' if r.get('check_flags') else ''}<div class="src">{src_links(r)}</div></td>
  <td class="num">{E(fmt_val(r))}</td><td class="asof">{E(r['as_of'])}<small>{E(r['region'])}</small></td><td class="idc"><code>{E(r['id'])}</code></td></tr>""" for r in metrics)

# 7. 미확인·경고 -------------------------------------------------------
warns = [(r, "원문 미확인" if r["type"] in ("지표", "사건") and not r.get("verified") else "주의") for r in recs
         if (r["type"] in ("지표", "사건") and not r.get("verified")) or r.get("check_flags")]
wrows = "".join(f"""<tr><td><code>{E(r['id'])}</code></td><td><span class="wk">{E(k)}</span></td><td>{E(r['statement'])}</td><td class="muted">{E('; '.join(r.get('check_flags', [])))}</td></tr>""" for r, k in warns)
counts = {t: sum(1 for r in recs if r["type"] == t) for t in ("지표", "사건", "해석", "전망")}

page = f"""<title>L5 LG AI for Science · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L5 · AI for Science / Bio / Materials / Battery</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 탐색이 제품이 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>분야별 연구 단계 <small>단계 판정 · 기간 단축 원장</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">기간 단축 원장</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>작업</th><th>기존</th><th>AI 적용</th><th>종류</th><th>시점</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L5-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L5-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "분야별 연구 단계", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '제품·임상 진입 0건'
SIGNAL_GAUGE = '연구 분야 5개 중 실험 검증 이상'
SIGNAL_FRONTIER = '화장품 원료 제품화'
signal = {"question": 'L5', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if SG.index(r[1]) >= SG.index("실험 검증")), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
