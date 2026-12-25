"""records.jsonl → 아티클 HTML (L4 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 계열사별 AX 단계 → 핵심 지표 → 미확인·경고
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
"""
import json, html, re, sys
from pathlib import Path

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT.parent.parent / "lib"))
from judge import gauge, chip, criteria_panel
L_RULE = "단계를 올리려면 회사 공식 발표, 공시, 고객사 발표 중 하나가 필요하다. 출처를 밝히지 않은 언론 보도나 번역본만 있으면 잠정으로 둔다."
recs = [json.loads(l) for l in (ROOT / "records.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
by = {r["id"]: r for r in recs}
E = html.escape
CSS = (ROOT.parent.parent / "lib" / "article.css").read_text(encoding="utf-8")

def tags(ids):
    return "".join(f'<a class="rid" href="#{E(i)}" title="{E(by[i]["statement"])}">{E(i)}</a>' for i in ids)
def para(text, ids): return f"<p>{E(text)} {tags(ids)}</p>"
def src_links(r):
    return " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["publisher"])}</a><span class="grade g{E(s["grade"])}">{E(s["grade"])}</span>' for s in r.get("sources", []))

TITLE = "LG의 AX는 목표에서 결과로 얼마나 넘어왔나"
QUESTION = "LG는 내부 업무와 외부 고객 사업에서 AI를 어떻게 실행 체계로 전환하며, 사용·품질·생산성·매출 성과는 무엇인가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 추적하는 LG 계열사 8곳 중 6곳이 업무 단위 결과치를 공개했다. LG유플러스(상담 대기 47초→5초), LG에너지솔루션(RFx 분석 2주→약 1시간), HSAD(리서치 비용 약 70% 절감), LG CNS(AI 코딩 생산성 +26.1%)가 대표적이다. "
            "그러나 전사 목표(엔솔 2028년 생산성 50% 등)에 대응하는 전사 결과치를 낸 곳은 아직 없다. 외부 사업화는 LG CNS가 앞서지만(3분기 AI·클라우드 매출 9,615억 원, 약 58%), 1~3분기 AI·클라우드 증가율(6.6%)은 전체 매출(7.3%)보다 낮고 LG전자 Copilot(5년 2,578억 원) 같은 계열사 대상 계약이 섞여 있다.")
ONE_LINE_BASIS = ["L4-I-001", "L4-I-002", "L4-I-004", "L4-I-008"]
ANSWER_ROWS = [
    ("업무 단위 성과", "6곳. LG에너지솔루션(RFx 분석 2주→약 1시간, 셀 설계 약 90% 단축), LG유플러스(상담 대기 47초→5초, 로밍 에이전트 가입 전환율 약 2배), HSAD(리서치 비용 약 70% 절감), LG CNS(AI 코딩 개발 생산성 +26.1%), LG이노텍(모델 업데이트 시간 약 85% 단축), LG디스플레이(설계 30일→8시간, 2025년 발표).",
     ["L4-M-019", "L4-M-017", "L4-M-018", "L4-M-016", "L4-M-025", "L4-M-022", "L4-M-004"]),
    ("업무 적용", "LG전자. LGenie 월 3만 명, 에이전트 96개 중 46개 생존, 해커톤 2,100여 명. 9월 LG CNS와 Copilot 5년 공급 계약(2,578억 원)을 맺었고 11월 사용을 시작했지만 사용자 수는 공개하지 않았다.",
     ["L4-M-001", "L4-M-002", "L4-M-021", "L4-E-018"]),
    ("교육·도구 배포", "LG화학. AX 교육 3,000명(사무직 절반, 5월). 이후 A/B 출처의 새 수치는 없다.", ["L4-M-006"]),
    ("외부 사업화", "LG CNS. 3분기 AI·클라우드 9,615억 원(약 58%), 1~3분기 누적 +6.6%로 전체(+7.3%)보다 낮다. Claude 프리퍼드 등급과 한국 리셀러 지정, KDDI 아태 협약, 금융권 에이전트 사업이 이어졌다. 계열사 대상 계약(Copilot 2,578억 원, 데이터 팩토리 약 1,900억 원)이 섞여 있다. LG유플러스 솔루션 매출 1,244억 원(+3.4%), HSAD 20여 개 기업 수주(금액 미공개).",
     ["L4-M-009", "L4-E-015", "L4-E-012", "L4-E-014", "L4-E-010", "L4-E-018", "L4-E-011", "L4-M-013", "L4-M-016"]),
    ("목표 vs 결과", "목표는 엔솔 2028년 생산성 50%, LGD 3년 내 30%, LG유플러스 2030년 AICC 매출 연평균 50% 이상. 이에 대응하는 전사 결과치는 아직 공개되지 않았다.",
     ["L4-M-003", "L4-E-013", "L4-I-002"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 LG의 AX는 계열사마다 단계가 다르다. LG디스플레이·LG에너지솔루션은 업무 단위 성과(설계 한 달→8시간, 리튬 가격 예측 정확도 90%+)를 공개했고, LG전자는 업무 적용(LGenie 월 3만 명), LG화학은 교육 단계(3,000명)다. LG CNS는 사내 성과보다 외부 사업화(상반기 AI·클라우드 매출 1조 6,714억 원)가 먼저 드러나 있다. "
               "목표는 전사 단위(엔솔 2028년 생산성 50%, LGD 30%)인데 공개된 결과는 업무 단위에 머물고, LG전자가 만든 업무 에이전트는 절반 이상(96개 중 50개)이 사라졌다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "업무 단위 결과를 공개한 계열사가 2곳에서 6곳으로 늘었다(LG유플러스·HSAD·LG이노텍 추가, LG CNS 재분류). LG CNS 외부 사업화에 성장 둔화와 계열사 대상 계약을 병기했다. '목표는 전사, 결과는 업무 단위'라는 판정은 유지한다.",
     ["L4-I-001", "L4-I-002", "L4-I-004", "L4-I-008"]),
    ("LG CNS 사내 단계", "교육·도구 배포 (공개 수치 없음)", "업무 단위 성과 (결과치)",
     "3월 LG CNS 뉴스룸(A)이 AI 코딩 도구 적용 26개 프로젝트의 개발 생산성 +26.1%를 공개했는데 R1에서 빠졌다. 계열사 해외 사업장 생산성 20~40%(회사 추산)도 있다.",
     ["L4-M-025", "L4-M-010", "L4-I-001"]),
    ("비교 대상 계열사", "5곳", "8곳 (LG유플러스·HSAD·LG이노텍 추가)",
     "세 곳 모두 업무 단위 결과치를 공개했다. LG유플러스·HSAD는 LG 보도자료(A), LG이노텍은 언론 보도(B)라 잠정이다.",
     ["L4-M-017", "L4-M-015", "L4-M-016", "L4-M-022"]),
    ("에이전트 생존 해석", "업무 에이전트의 절반은 살아남지 못한다", "공개된 생존 수치는 LG전자 1건, HSAD의 '공유' 수와는 정의가 달라 비교하지 않는다",
     "1건으로 일반화한 문장에 조건을 넣었다.", ["L4-I-003", "L4-M-015"]),
    ("LG CNS 외부 사업화 해석", "그룹 경로로 AI·클라우드 매출을 59%까지 키웠다", "인과 단정 삭제, 계열사 대상 계약 병기, 누적 증가율 14.7%→6.6%",
     "AI·클라우드 매출에 클라우드·데이터센터와 계열사 매출이 섞여 있고, 계열사 대상 대형 계약이 확인됐다.",
     ["L4-I-004", "L4-I-008", "L4-E-018", "L4-E-011", "L4-M-024"]),
    ("옆 표시 2(외부 사업화) 정의", "외부 매출을 공개", "외부 판매 사실(매출 또는 수주)을 공개",
     "LG유플러스 AICC·HSAD 수주처럼 판매 사실은 있으나 금액이 없는 경우를 담기 위해 바꿨다. 금액 공개 여부는 근거 칸에 적는다.",
     ["L4-M-013", "L4-M-016"]),
    ("포털 칩", "업무 성과 2곳, 전사 성과 0", "업무 성과 6곳, 전사 성과 0", "위 단계 판정의 결과다.", ["L4-I-001"]),
    ("포털 게이지", "계열사 5곳 중 업무 단위 성과 이상 2곳", "계열사 8곳 중 6곳", "비교 대상 확대와 LG CNS 재분류의 결과다.", ["L4-I-001"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">'전사 결과치를 공개한 계열사 없음'과 시나리오 두 개는 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("추적하는 8곳 중 6곳이 업무 단위 결과치를 공개했다. LG에너지솔루션은 12월 배터리 수주 요청서(RFx) 분석이 2주에서 약 1시간으로, 셀 최적 설계가 약 90% 줄었다고 밝혔다. LG유플러스는 상담사 연결 대기가 2024년 47초에서 5초로, 상담 시간이 16% 줄었다. "
     "HSAD는 리서치 비용을 약 70%, LG이노텍은 공정 모델 업데이트 시간을 약 85% 줄였고, LG CNS는 AI 코딩 도구로 26개 프로젝트의 개발 생산성이 평균 26.1% 올랐다고 밝혔다. LG전자는 LGenie 월 3만 명과 해커톤 2,100여 명 같은 사용 지표, LG화학은 교육 3,000명에 머문다.",
     ["L4-M-019", "L4-M-017", "L4-M-016", "L4-M-022", "L4-M-025", "L4-M-001", "L4-M-021", "L4-M-006", "L4-I-001"]),
    ("목표는 전사 단위인데 결과는 업무 단위다. LG에너지솔루션 2028년 생산성 50%, LG디스플레이 3년 내 30%, LG유플러스 2030년 AICC 매출 연평균 50% 이상이 목표다. 결과로 나온 수치는 모두 개별 업무의 시간·비용 값이고 회사 자체 집계다. "
     "LG CNS가 LG 계열사 해외 사업장에서 추산한 생산성 20~40%도 계산 방식과 적용 인원이 공개되지 않았다. 전사 결과치를 공개한 계열사는 아직 없다.",
     ["L4-M-003", "L4-E-013", "L4-M-010", "L4-I-002"]),
    ("운영 결과와 외부 매출 사이에 간격이 있다. LG유플러스는 상담 대기 47초→5초, 로밍 에이전트 가입 전환율 약 2배, 익시오 장애 대응 시간 85% 단축, AI 개발·배포 시간 60% 이상 단축을 밝혔다. "
     "같은 역량을 파는 솔루션 매출은 3분기 1,244억 원(+3.4%, 연결의 약 3%)이고 AICC 단독 매출은 공개되지 않았다. 2030년 AICC 매출 연평균 50% 성장 목표와는 거리가 있다.",
     ["L4-M-017", "L4-M-018", "L4-M-011", "L4-M-012", "L4-M-013", "L4-E-013", "L4-I-009"]),
    ("LG CNS의 외부 판매 경로는 넓어졌지만 AI·클라우드 매출 성장은 둔화했다. 10월 Claude 파트너 네트워크 프리퍼드 등급(국내 처음), 12월 한국 공식 리셀러 지정, 10월 KDDI와의 아태 협약이 이어졌고, 실적 발표 통화에서는 은행이 AI 에이전트를 따로 발주한다고 밝혔다. "
     "반면 AI·클라우드 매출의 1~3분기 누적 증가율은 2025년 14.7%에서 2026년 6.6%로 내려가 전체 매출(7.3%)보다 낮다. 9월 LG전자 Copilot 공급 5년 2,578억 원, 12월 LG 데이터 팩토리 GPU 인프라 약 1,900억 원처럼 계열사 대상 계약도 커서, AI·클라우드 매출(3분기 약 58%) 중 대외 몫은 따로 확인되지 않는다. "
     "Claude 전문 인력(약 140명)과 구축 사례(20여 건)는 10월과 12월 발표가 같았다.",
     ["L4-E-015", "L4-E-012", "L4-E-014", "L4-E-010", "L4-M-024", "L4-M-009", "L4-M-023", "L4-E-018", "L4-E-011", "L4-I-004", "L4-I-008"]),
    ("공개된 에이전트 생존 수치는 LG전자 1건이다. LG전자는 지난해 만든 업무 에이전트 96개 중 46개만 쓰이고, OCR·비전 AI 같은 기술에서 출발한 에이전트가 사라졌다고 밝혔다. "
     "HSAD는 제작 500개 이상 중 부서 단위로 공유되는 것이 150개 이상이라고 했지만, '공유'는 '계속 쓰임'과 정의가 달라 같은 비율로 보지 않는다.",
     ["L4-M-002", "L4-E-005", "L4-M-015", "L4-I-003"]),
    ("LG의 AX는 여러 외부 플랫폼을 조합한다. 데이터 통합·의사결정은 Palantir, LG CNS의 그룹 통합 업무 AI와 외부 재판매는 Claude, LG전자·LG유플러스의 사무 업무 도구는 Microsoft Copilot(LG유플러스는 도입 한 달 만에 임직원 80% 이상 사용), 외부 재판매에는 ChatGPT Enterprise도 쓴다. "
     "자체 모델 EXAONE은 11월 K-엑사원 2.5 API를 무료로 열었지만 사내 도구와의 역할 분담은 공개되지 않았다. 조직 쪽에서는 LG에너지솔루션 CEO가 매월 AI 거버넌스 위원회를 주재하고, LG CNS는 2027년 신규 상무 9명 중 5명을 AX 분야에서 뽑았다.",
     ["L4-E-002", "L4-E-007", "L4-E-012", "L4-E-018", "L4-M-020", "L4-M-008", "L4-E-016", "L4-E-003", "L4-E-017", "L4-I-005", "L4-I-007"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R2 기간(9-26~12-26)의 사건은 LG CNS의 판매 경로에 몰렸다. 9월 LG전자 Copilot 5년 공급 계약, 10월 Claude 프리퍼드 등급과 KDDI 아태 협약, 12월 Claude 한국 리셀러 지정과 가트너 피지컬 AI 등재가 이어졌다. "
               "계열사 쪽에서는 LG유플러스가 AICC 매출 목표와 AI 사업 조직 개편을, LG AI연구원이 K-엑사원 2.5 API 무료 개방을 밝혔다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말 기준 두 시나리오는 유지한다. 갈림길은 계열사가 전사 생산성 결과치를 공개하는지, 그리고 LG CNS가 그룹에서 검증한 AX를 외부 고객에 파는지다. "
                 "R2에서는 LG CNS AI·클라우드 증가율, LG유플러스 솔루션 매출, 에이전트 생존 공개에 대한 세부 전망 3건을 더했다. 12월 31일 마감인 2건(Claude 계열사 도입, LG화학 교육)은 12월 26일까지 발표가 없다.")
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
def fextra(r):
    out = ""
    if r.get("reasoning"): out += f"<small>근거: {E(r['reasoning'])}</small>"
    if r.get("counter"): out += f"<small>반론: {E(r['counter'])}</small>"
    if r.get("result"): out += f"<small>결과: {E(r['result'])}</small>"
    return out
details = sorted([r for r in recs if r["type"] == "전망" and not r.get("scenario")], key=lambda r: r["due"])
frows = "".join(f"""<tr id="{E(r['id'])}"><td class="stmt">{E(r['statement'])}<small>확인 방법: {E(r['method'])}</small>{fextra(r)}</td>
  <td class="asof">{E(r['due'])}</td><td>{side(sign.get(r['id'],{}).get('hit',set()))}</td><td>{side(sign.get(r['id'],{}).get('miss',set()))}</td>
  <td><span class="fstat">{E(r['forecast_status'])}</span></td><td>{tags(r['basis'])}</td></tr>""" for r in details)

# 5. 계열사별 AX 단계와 목표·결과 ---------------------------------
SG = ["교육·도구 배포", "업무 적용", "업무 단위 성과", "전사 성과"]
SG_DEF = {
    "교육·도구 배포": "AI 교육, 사내 도구 배포. 사용 수치가 공개되지 않았다.",
    "업무 적용": "특정 업무에 적용했고, 이용자 수·에이전트 수 같은 사용 지표가 공개됐다.",
    "업무 단위 성과": "업무 단위의 결과치(시간·비용·품질)가 공개됐다.",
    "전사 성과": "전사 목표에 대응하는 전사 단위 결과치(생산성·비용)가 공개됐다.",
}
STAGE_LEAD = ("추적 8곳 중 6곳이 업무 단위 성과를 공개했다. LG에너지솔루션과 LG이노텍은 회사 보도자료를 열지 못해 잠정이다. LG전자는 사용 지표를 공개한 업무 적용, LG화학은 교육·도구 배포 단계다. "
              "전사 목표에 대응하는 전사 결과치를 공개한 계열사는 아직 없다. 외부 판매 사실을 공개한 곳은 LG CNS·LG유플러스·HSAD이고, 금액을 부문 단위로라도 밝힌 곳은 LG CNS와 LG유플러스다.")
CUST = {"결과치": "brand", "목표치만": "agent", "사용 지표만": "platform", "수치 없음": "contest"}
CUST_DEF = {"결과치": "업무·전사 단위의 실제 결과 수치가 공개됐다.", "목표치만": "목표만 공개되고 결과는 없다.",
            "사용 지표만": "이용자 수·교육 인원 같은 사용 수치만 공개됐다.", "수치 없음": "공개된 수치가 없다."}
EXT = {"외부 사업화 있음": "brand", "외부 사업화 없음": "contest"}
EXT_DEF = {"외부 사업화 있음": "AX 역량을 외부 고객에게 판 사실(매출 또는 수주)이 공개됐다. 금액 공개 여부는 근거 칸에 적는다.",
           "외부 사업화 없음": "외부 판매 사실이 공개되지 않았다."}
# (계열사, 단계, 잠정, 공개 수치 종류, 외부 사업화, 근거, 기록)
STAGES = [
    ("LG디스플레이", "업무 단위 성과", False, "결과치", "외부 사업화 없음", "설계 30일→8시간, 품질 3주→2일, 연 2,000억 원 원가 효과, Hi-D 도입 후 일일 생산성 약 +10% (2025년 발표, R2 기간 새 수치 없음). 3년 내 생산성 30% 목표", ["L4-M-004", "L4-M-003"]),
    ("LG에너지솔루션", "업무 단위 성과", True, "결과치", "외부 사업화 없음", "RFx 분석 2주→약 1시간, 셀 설계 약 90% 단축, 시뮬레이터 개발 30일→1일(12월, 영문 번역 보도). 리튬 가격 예측 정확도 90%+(보도). 2028년 전사 생산성 50%는 목표", ["L4-M-019", "L4-M-005", "L4-M-003"]),
    ("LG유플러스", "업무 단위 성과", False, "결과치", "외부 사업화 있음", "상담 대기 47초→5초, 상담 시간 -16%, 로밍 에이전트 전환율 약 2배, 익시오 장애 대응 -85%, Copilot 사용 80%+ / 솔루션 매출 1,244억 원(+3.4%), AICC 단독 매출 미공개", ["L4-M-017", "L4-M-018", "L4-M-011", "L4-M-020", "L4-M-013"]),
    ("HSAD", "업무 단위 성과", False, "결과치", "외부 사업화 있음", "에이전트 500개 이상(부서 공유 150개 이상), 리서치 비용 약 70% 절감 / 20여 개 기업 수주(금액 미공개)", ["L4-M-015", "L4-M-016"]),
    ("LG CNS", "업무 단위 성과", False, "결과치", "외부 사업화 있음", "AI 코딩 도구 개발 생산성 +26.1%(26개 프로젝트), 계열사 해외 사업장 생산성 20~40%(회사 추산) / AI·클라우드 3분기 9,615억 원(약 58%), Claude 리셀러, 금융권 에이전트", ["L4-M-025", "L4-M-010", "L4-M-009", "L4-E-012"]),
    ("LG이노텍", "업무 단위 성과", True, "결과치", "외부 사업화 없음", "엑사원 태뷸러로 모델 업데이트 300시간 이상→약 50시간(약 85%, 9월 언론 보도)", ["L4-M-022"]),
    ("LG전자", "업무 적용", False, "사용 지표만", "외부 사업화 없음", "LGenie 월 3만 명, 에이전트 96개 중 46개 생존, 해커톤 2,100여 명(절감은 예상치). Copilot 5년 공급 계약(11월 사용 시작, 사용자 수 미공개)", ["L4-M-001", "L4-M-002", "L4-M-021", "L4-E-018"]),
    ("LG화학", "교육·도구 배포", False, "사용 지표만", "외부 사업화 없음", "AX 교육 3,000명(사무직 절반, 5월), 1인 1에이전트. 이후 A/B 출처의 새 수치·결과치 없음", ["L4-M-006"]),
]
def tip_sg(v):
    return f"{v} — {SG_DEF[v]}"
def side(c, pv=False):
    return chip(c, CUST[c], f"{c} — {CUST_DEF[c]}", pv)
def ext(c):
    return chip(c, EXT[c], f"{c} — {EXT_DEF[c]}")
stage_rows = "".join(f"""<div class="rung"><div class="stage"><b>{E(d)}</b></div>
  <div class="lvcell">{gauge(SG, st, tip_sg(st), pv)}</div>
  <div class="lvcell">{side(c)}<br>{ext(x)}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for d, st, pv, c, x, w, ids in STAGES)
criteria_html = criteria_panel([
    ("판정 단계: AX가 목표에서 결과로 넘어온 정도", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시 1: 공개 수치의 종류", ["판정", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
    ("옆 표시 2: 외부 사업화", ["판정", "정의"], [[ext(k), E(v)] for k, v in EXT_DEF.items()]),
], extra_rules=[L_RULE])
LEDGER_LEAD = "계열사가 밝힌 목표와 공개된 결과를 나란히 놓았다. 전사 목표에 대응하는 전사 결과가 나오는지가 다음 회차의 판정 기준이다."
LEDGER = [
    ("LG에너지솔루션", "2028년까지 전사 생산성 50% 개선", "RFx 분석 2주→약 1시간, 셀 설계 약 90% 단축, 리튬 가격 예측 90%+", "업무 단위", "2026-12", ["L4-M-003", "L4-M-019", "L4-M-005"]),
    ("LG디스플레이", "3년 내 업무 생산성 30% 이상", "설계 30일→8시간, 품질 3주→2일, 연 2,000억 원, Hi-D +10%", "업무 단위", "2025-08", ["L4-M-003", "L4-M-004"]),
    ("LG유플러스", "2030년 AICC 매출 연평균 50% 이상, 상담 대기 0", "대기 47초→5초, 상담 시간 -16%, 솔루션 매출 +3.4%(AICC 단독 미공개)", "업무 단위·매출", "2026-Q3", ["L4-E-013", "L4-M-017", "L4-M-013"]),
    ("LG CNS", "2026년 매출 한 자릿수 후반 증가(회사 전망)", "AI 코딩 +26.1%, AI·클라우드 1~3분기 +6.6%(전체 +7.3%)", "업무 단위·매출", "2026-Q3", ["L4-E-010", "L4-M-025", "L4-M-009"]),
    ("HSAD", "공개 목표 확인 안 됨", "리서치 비용 약 70% 절감, 20여 개 기업 수주(금액 미공개)", "업무 단위", "2026-09", ["L4-M-016"]),
    ("LG전자", "공개 목표 확인 안 됨", "LGenie 월 3만 명, 에이전트 생존 46/96, 해커톤 절감은 예상치", "사용 지표", "2026-07", ["L4-M-001", "L4-M-002", "L4-M-021"]),
    ("LG화학", "1인 1에이전트", "교육 3,000명 (사무직 절반)", "사용 지표", "2026-05", ["L4-M-006"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: 업무 단위 성과는 LGD·엔솔(잠정)·LG유플러스·HSAD·LG CNS·LG이노텍(잠정), 업무 적용은 LG전자, 교육·도구 배포는 LG화학. 전사 결과치를 공개한 계열사는 아직 없다."

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L4-T1": "사내 AI 플랫폼 사용", "L4-T2": "에이전트 생존율", "L4-T3": "생산성 목표",
                   "L4-T4": "생산성 결과", "L4-T5": "품질·의사결정 결과", "L4-T6": "교육·확산",
                   "L4-T7": "외부 AX 매출", "L4-T8": "외부 플랫폼 계약"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. 수치는 대부분 회사 자체 집계이고 외부 검증치는 없다. "
                "목표치는 결과치와 구분했고, 조사 기간(9-26~12-26) 이전 발표는 기준선으로 표시했다. 외부 플랫폼 계약(T8)은 주요 사건에 적었다.")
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

page = f"""<title>L4 LG 엔터프라이즈 AX · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L4 · Enterprise AX / Agentic Operating Model</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 목표가 결과가 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>계열사별 AX 단계 <small>단계 판정 · 목표와 결과</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">목표치와 결과치</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>계열사</th><th>목표</th><th>공개된 결과</th><th>결과의 단위</th><th>시점</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L4-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L4-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "계열사별 AX 단계", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
on = sum(1 for r in STAGES if SG.index(r[1]) >= SG.index("업무 단위 성과"))
top = sum(1 for r in STAGES if r[1] == "전사 성과")
SIGNAL_CHIP = f'업무 성과 {on}곳, 전사 성과 {top}'
SIGNAL_GAUGE = f'계열사 {len(STAGES)}곳 중 업무 단위 성과 이상'
SIGNAL_FRONTIER = '전사 결과치'
signal = {"question": 'L4', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": on, "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
