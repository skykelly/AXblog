"""records.jsonl → 아티클 HTML (L6 R2 딥리서치 회차, 2026-12-26).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 파트너별 협력 단계 → 핵심 지표 → 미확인·경고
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

TITLE = "LG의 AI 동맹은 무엇을 바꾸고 있나"
QUESTION = "LG는 자체 AI 역량과 외부 파트너를 어떻게 결합하며, 협력이 기술·고객·공급망·시장 접근에 어떤 변화를 만드는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2026년 12월 현재 LG의 AI 동맹 가운데 상용 계약까지 간 것은 여전히 LG가 '고객'인 협력이다. Palantir·Anthropic에 Microsoft(LG유플러스 Copilot 전사 도입, LG전자 대상 5년 2,578억 원 Copilot 계약 보도)가 더해졌고, "
            "Anthropic은 LG CNS가 국내 첫 프리퍼드 등급과 국내 리셀러 자격을 얻어 유통으로 넓어졌다. LG가 '공급자'인 협력은 NVIDIA 파트너 인증(전력·냉각 프리퍼드 파트너, CDU 3종·BESS 승인)과 Microsoft의 LG 솔루션 검토 단계이고, 공개된 공급 계약은 없다. "
            "업무 AI·추론 칩은 여러 파트너를 섞어 쓰지만, 로봇 두뇌는 CES 2027 이족보행 로봇까지 NVIDIA 스택에 기댄다.")
ONE_LINE_BASIS = ["L6-I-001", "L6-I-009", "L6-I-002", "L6-I-003", "L6-I-008"]
ANSWER_ROWS = [
    ("상용 계약 (LG가 고객)", "Palantir: 계열사 PoC 뒤 본 계약. Anthropic: 그룹 통합 Claude Enterprise. Microsoft: LG유플러스 Copilot 전사 도입(6월), LG CNS–LG전자 Copilot 공급 계약 2,578억 원(5년, 보도·DART 미확인).", ["L6-E-002", "L6-E-006", "L6-E-015", "L6-M-008"]),
    ("유통·재판매 (LG CNS)", "Claude: 국내 첫 CPN 프리퍼드(구축 20여 건, 그룹 내외 구분 없음), 국내 리셀러 4곳 중 하나. ChatGPT Enterprise: 1분기 고객 약 10곳. 그룹 밖 Claude 고객 수는 미공개.", ["L6-M-009", "L6-E-030", "L6-M-007"]),
    ("공급망 입구 (LG가 공급자)", "NVIDIA: LG전자 전력·냉각 프리퍼드 파트너, CDU 3종 승인(4.0MW는 2026년 말 승인 계획), LG에너지솔루션 BESS DSX Ready. Microsoft: 냉각·에너지 솔루션 검토 중. 공급 계약은 미공개.", ["L6-E-020", "L6-M-002", "L6-E-016"]),
    ("공동개발·투자", "NVIDIA 이족보행 레퍼런스 로봇(CES 2027 공개 발표), Google 차량 SW(AAOS·Gemini 통합 시험), Skild AI·Dexmate·신약 파트너, KDDI(아태 MOU)·제너럴 애틀랜틱(공동투자 틀).", ["L6-E-012", "L6-E-028", "L6-E-031", "L6-E-001", "L6-E-007", "L6-E-014", "L6-E-021"]),
    ("종속 위험", "업무 AI·추론 칩은 다중화(EXAONE·Gemini·자체 모델, 퓨리오사AI·NVIDIA·AMD). 의사결정은 Palantir, 로봇 두뇌·컴퓨팅은 NVIDIA. LG가 쥔 축은 EXAONE, 액추에이터, 자체 학습·관제 플랫폼, 현장 데이터.", ["L6-I-008", "L6-I-004"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 LG의 AI 동맹 가운데 상용 계약까지 간 것은 LG가 '고객'인 협력이다. Palantir(그룹 PoC → 본 계약)와 Anthropic(그룹 통합 Claude 계약)이 그렇다. "
               "LG가 '공급자'가 되는 협력은 공급망 입구에 섰다. NVIDIA와는 세 분야·여섯 계열사가 공동개발 중이고 LG전자 CDU와 엔솔 ESS가 DSX Ready에 들어갔으며, Microsoft와는 9월 냉각·전력·IT 공급 기회를 함께 찾기로 했다. 다만 의사결정(Palantir)·로봇 두뇌(Skild·GR00T)·컴퓨팅(NVIDIA) 같은 핵심층은 외부에 기대고 있다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "Microsoft가 고객 쪽 상용 계약에 더해졌고, Anthropic은 프리퍼드 등급·리셀러 지정으로 유통이 넓어졌다. NVIDIA 공급망 입구는 파트너 등급과 CDU 3종 승인으로 구체화됐다. 종속 판단은 층별로 나눴다(업무 AI·칩 다중화, 로봇 두뇌 NVIDIA). '고객 쪽만 상용 계약' 판정은 그대로다.",
     ["L6-M-008", "L6-E-015", "L6-E-030", "L6-E-020", "L6-E-028", "L6-I-008"]),
    ("Microsoft 협력 단계", "발표·MOU", "상용 계약 (LG가 고객)",
     "LG유플러스가 Copilot을 표준 업무 도구로 전사 도입했고, LG CNS가 LG전자에 Copilot을 공급하는 5년 2,578억 원 계약이 보도됐다(DART 원문 미확인). 공급 쪽은 여전히 검토 단계다.",
     ["L6-E-015", "L6-M-008", "L6-E-016", "L6-I-003"]),
    ("판정 대상 파트너", "10곳", "13곳",
     "Google(차량 SW 공동개발·실증), KDDI(아태 MOU), 제너럴 애틀랜틱(공동투자 틀)을 더했다.",
     ["L6-E-031", "L6-E-014", "L6-E-021"]),
    ("포털 칩", "상용 계약 3곳, 모두 LG가 고객", "상용 계약 4곳, 모두 LG가 고객", "Microsoft 단계 상향의 결과다. LG가 공급자인 상용 계약은 여전히 없다.", ["L6-I-001"]),
    ("포털 게이지 · 상용 계약 이상", "10곳 중 3곳", "13곳 중 4곳", "Microsoft 상향(+1)과 파트너 3곳 추가.", ["L6-M-008", "L6-E-031"]),
    ("포털 경계값", "NVIDIA 공동개발 → 계약", "NVIDIA 파트너 인증 → 공급 계약",
     "LG전자가 NVIDIA 전력·냉각 프리퍼드 파트너가 되고 CDU 3종이 승인돼, 남은 관문이 고객 프로젝트 공급 계약으로 좁혀졌다.", ["L6-E-020", "L6-M-002"]),
    ("핵심층 종속 지도", "핵심층 5행", "핵심층 6행 (차량 SW 추가)",
     "로봇 두뇌 행에 NVIDIA 스택(Jetson Thor·GR00T·Cosmos)과 LG 자산(액추에이터·자체 학습·관제 플랫폼·서울대 공동연구)을, 업무 AI 행에 LG유플러스 멀티 모델을 넣었다. 층별 종속도 판정은 그대로다.",
     ["L6-E-028", "L6-E-029", "L6-E-024", "L6-E-026", "L6-E-031", "L6-I-008"]),
    ("추적 지표 값 확보", "7/8", "8/8", "T3 그룹이 고객인 플랫폼 계약에 첫 값(LG전자 대상 Copilot 계약 2,578억 원)이 생겼다.", ["L6-M-008"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">'상용 계약은 LG가 고객인 협력에서만' 판정과 NVIDIA·Palantir의 단계·종속도는 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2026-12-26)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("상용 계약까지 간 협력은 여전히 LG가 고객인 쪽이다. LG CNS는 3월 Palantir와 계열사 품질 관리 PoC를 거쳐 본 계약을 맺었고, 6월 Anthropic과 그룹 전 계열사에 적용할 수 있는 Claude Enterprise 통합 계약을 맺었다. "
     "Microsoft도 이 쪽으로 들어왔다. LG유플러스는 6월 Copilot을 표준 업무 도구로 전사 도입했고, LG CNS가 LG전자에 Copilot을 공급하는 5년 2,578억 원 계약(LG CNS 전년 매출의 4.21%)이 9월 보도됐다. 계약 기간은 11월 1일 시작됐다.",
     ["L6-E-002", "L6-E-006", "L6-E-015", "L6-M-008", "L6-I-001"]),
    ("Anthropic 협력은 그룹 도입에서 외부 유통으로 넓어졌다. LG CNS는 10월 Claude 파트너 네트워크의 프리퍼드 등급을 국내 처음 받았고(전문 인력 약 140명, 구축 20여 건), 12월 Anthropic이 한국에서 처음 연 리셀러 프로그램의 국내 4곳에 들어갔다. "
     "OpenAI ChatGPT Enterprise도 1분기 약 10곳에 재판매했다. 다만 Claude 구축 사례 중 그룹 밖 고객이 몇 곳인지는 공개되지 않았다.",
     ["L6-E-006", "L6-M-009", "L6-E-030", "L6-M-007", "L6-I-009", "L6-I-006"]),
    ("NVIDIA는 가장 넓은 축이고, 공급망 입구가 구체화됐다. 8월 MOU로 이족보행 레퍼런스 로봇(2027년 1분기)과 AI 팩토리 레퍼런스 사이트(2027년 상반기) 일정이 정해졌다. 9월 LG전자는 NVIDIA 파트너 네트워크의 전력·냉각 프리퍼드 파트너가 됐고, CDU는 600kW·1MW·대용량 모델이 승인됐다. "
     "대용량 모델 용량은 출처마다 2.5MW와 2.6MW로 다르다. LG에너지솔루션 BESS도 DSX Ready에 들어갔다. 11월에는 GR00T·Cosmos로 학습한 클로이드가 세탁기 공정 작업을 시연했다고 보도됐다. 고객 프로젝트 공급 발표는 아직 없다.",
     ["L6-E-012", "L6-E-020", "L6-M-002", "L6-E-023", "L6-I-002"]),
    ("LG가 공급자인 다른 협력도 계약 이전이다. Microsoft와는 9월 AI 데이터센터·AX·피지컬 AI 세 분야 파트너십을 맺었고, 12월 신년사 영상에서 Microsoft 임원은 LG 냉각·에너지 솔루션을 검토 중이라고 말했다. "
     "새 파트너는 공동개발과 MOU 단계다. LG전자는 Google과 차량 플랫폼에 AAOS·Gemini를 통합해 시험하고, LG CNS는 KDDI와 아시아·태평양 AX 사업 MOU를, 제너럴 애틀랜틱과 공동투자 틀을 맺었다. 세 협력 모두 금액은 공개되지 않았다.",
     ["L6-E-011", "L6-M-003", "L6-E-016", "L6-E-031", "L6-E-014", "L6-E-021", "L6-I-003", "L6-I-011"]),
    ("종속 위험은 층마다 방향이 다르다. 업무 AI와 추론 칩은 다중화가 진행된다. LG유플러스는 EXAONE·Gemini·자체 모델과 퓨리오사AI·NVIDIA·AMD 칩을 섞어 쓰고, LG AI연구원은 K-EXAONE API를 무료로 열고 SI·클라우드 파트너를 거쳐 EXAONE을 외부에 공급한다. "
     "로봇 두뇌는 반대다. CES 2027 이족보행 클로이드는 Jetson Thor·GR00T·Cosmos를 쓴다고 보도됐고, LG 보도자료도 이 로봇을 'NVIDIA 레퍼런스 로봇'이라 부른다. LG가 따로 쥔 로봇 자산은 액추에이터, 학습 데이터, LG CNS의 자체 학습·관제 플랫폼, 서울대 공동연구센터다.",
     ["L6-E-026", "L6-E-013", "L6-E-019", "L6-E-028", "L6-E-025", "L6-E-029", "L6-E-024", "L6-E-017", "L6-I-008", "L6-I-004"]),
    ("협력 창구는 오너 회동에서 상설 조직으로 옮겨가는 순서다. 구광모 대표는 6·8월 NVIDIA, 9월 Microsoft 경영진을 직접 만났고, 11월 LG전자가 CEO 직속 글로벌 파트너십 센터를 만들어 9월 회동 참석자에게 맡겼다. 12월 신년사는 외부 역량과의 협력을 다시 강조했다. "
     "투자 쪽에서는 LG테크놀로지벤처스가 8억 9천만 달러 펀드로 2026년 1분기에만 6개 라운드에 참여했고, 확인된 AI·로봇 지분 투자는 다섯 건이다.",
     ["L6-E-005", "L6-E-012", "L6-E-011", "L6-E-027", "L6-E-016", "L6-M-010", "L6-M-004", "L6-I-010", "L6-I-005"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("R1 이후 사건은 세 갈래다. NVIDIA 쪽은 9월 LG전자의 전력·냉각 프리퍼드 파트너 등재와 12월 CES 2027 이족보행 클로이드 공개 발표, Anthropic 쪽은 10월 프리퍼드 등급과 12월 국내 리셀러 지정, "
               "조직 쪽은 11월 LG전자 글로벌 파트너십 센터 신설과 12월 신년사다. Google(차량 SW)·KDDI·제너럴 애틀랜틱이 새 파트너로 더해졌다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 협력이 LG의 공급 계약(NVIDIA·Microsoft)과 현장 성과(외부 로봇 파운데이션 모델)로 이어지는지, "
                 "아니면 회동·MOU·프로그램 참여에 머물며 외부 의존만 깊어지는지다. R2에서는 4.0MW CDU 승인, Claude 그룹 밖 고객 공개, 제너럴 애틀랜틱 첫 투자 공개에 대한 세부 전망 3건을 더했다. "
                 "Copilot 도입 전망(2026년 말 마감)은 전망 작성 전 발표를 셀지 기준이 정해지지 않아 마감 뒤 판정한다.")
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

# 5. 파트너별 협력 단계와 종속 위험 ----------------------------------
SG = ["발표·MOU", "공동개발·실증", "상용 계약", "매출·시장 접근"]
SG_DEF = {
    "발표·MOU": "협력 발표, 업무협약.",
    "공동개발·실증": "공동개발·지분 투자, 또는 현장 실증이 진행 중이다.",
    "상용 계약": "유료 계약이 확인됐다 (LG가 고객이든 공급자든).",
    "매출·시장 접근": "협력으로 생긴 LG의 매출, 또는 파트너를 통한 새 시장 진입이 공개됐다.",
}
STAGE_LEAD = ("상용 계약까지 간 협력은 Palantir·Anthropic·OpenAI·Microsoft 네 곳이고, 모두 LG가 도구를 사거나 재판매하는 쪽이다. NVIDIA·Google·Skild·Dexmate·신약 파트너는 공동개발·실증, "
              "KDDI·제너럴 애틀랜틱·CuspAI·SDVerse는 발표·MOU 단계다. Anthropic은 리셀러 자격을 얻었지만 그룹 밖 고객·매출이 공개되지 않아 상용 계약에 둔다. 개별 제품·계약 성과는 L1~L5에 기록한다.")
CUST = {"종속 높음": "agent", "종속 중간": "platform", "종속 낮음": "brand"}
CUST_DEF = {
    "종속 높음": "LG 사업의 핵심층(의사결정·로봇 두뇌·컴퓨팅)이 그 파트너 기술에 의존하고, 병행하는 대안이 확인되지 않았다.",
    "종속 중간": "핵심층에 쓰지만, EXAONE이나 다른 파트너 같은 병행 대안이 있다.",
    "종속 낮음": "주변 기능에 쓰거나, LG가 지분·IP를 확보했다.",
}
# (파트너, 단계, 잠정, 종속도, 근거, 기록)
STAGES = [
    ("Palantir (LG CNS)", "상용 계약", False, "종속 높음", "계열사 품질 PoC → 본 계약, FDE 조직. 의사결정·온톨로지층에 병행 대안 미확인", ["L6-E-002"]),
    ("Anthropic (LG CNS·그룹)", "상용 계약", False, "종속 중간", "그룹 통합 계약(6월) → 국내 첫 CPN 프리퍼드(10월) → 국내 리셀러(12월). 그룹 밖 고객 수 미공개. OpenAI·EXAONE과 병행", ["L6-E-006", "L6-M-009", "L6-E-030"]),
    ("OpenAI (LG CNS 재판매)", "상용 계약", False, "종속 낮음", "ChatGPT Enterprise 외부 고객 약 10곳, 재판매 매출 규모 미공개", ["L6-M-007"]),
    ("Microsoft (그룹)", "상용 계약", False, "종속 중간", "LG가 고객: LG유플러스 Copilot 전사 도입, LG전자 대상 2,578억 원 계약(보도, DART 미확인). LG가 공급자: 냉각·에너지 솔루션 검토 단계", ["L6-E-015", "L6-M-008", "L6-E-016", "L6-M-003"]),
    ("NVIDIA (6개 계열사)", "공동개발·실증", False, "종속 높음", "MOU·레퍼런스 로봇 공동 개발, 전력·냉각 프리퍼드 파트너, CDU 3종·BESS 승인. 고객 프로젝트 공급 미발표. 로봇 두뇌·컴퓨팅층에 대안 없음", ["L6-E-012", "L6-E-020", "L6-M-002", "L6-E-023"]),
    ("Google (LG전자)", "공동개발·실증", False, "종속 중간", "차량 플랫폼에 AAOS·Gemini 통합 구현·시험, CES 2027 완성차 시연. 계약·고객 미공개", ["L6-E-031"]),
    ("Skild AI (LG CNS·LGTV)", "공동개발·실증", False, "종속 중간", "로봇 파운데이션 모델 협력·지분 투자, 현장 실증 결과 미공개. 로봇 두뇌층은 NVIDIA 레퍼런스 로봇과 병행", ["L6-E-001", "L6-E-003"]),
    ("Dexmate (LG CNS)", "공동개발·실증", False, "종속 낮음", "3월 투자 → LX판토스 물류 실증 투입", ["L6-E-007"]),
    ("D&D Pharmatech · LabGenius", "공동개발·실증", False, "종속 낮음", "AI 신약 공동개발, LabGenius 라이선스 옵션", ["L6-E-008"]),
    ("KDDI (LG CNS)", "발표·MOU", False, "종속 낮음", "아시아·태평양 AX·DX MOU, 우선 시장 5개국. 금액 미공개", ["L6-E-014"]),
    ("General Atlantic (LG CNS)", "발표·MOU", False, "종속 낮음", "엔터프라이즈 SW·AI 공동투자 틀, 투자 건 미공개", ["L6-E-021"]),
    ("CuspAI (LG CNS)", "발표·MOU", False, "종속 중간", "소재 AI 협력체 창립 멤버, 국내 공급 파트너", ["L6-E-010"]),
    ("SDVerse (LG에너지솔루션)", "발표·MOU", False, "종속 낮음", "배터리 SW 5종 등록, 고객 미공개", ["L6-M-006"]),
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
    ("판정 단계: 협력 단계", ["단계", "기준"], [[gauge(SG, k), E(v)] for k, v in SG_DEF.items()]),
    ("옆 표시: 핵심층 종속도", ["판정", "정의"], [[side(k), E(v)] for k, v in CUST_DEF.items()]),
], extra_rules=[L_RULE])
LEDGER_LEAD = ("LG 사업의 핵심층마다 외부 파트너와 LG가 직접 쥔 자산을 나란히 놓았다. R2에서는 업무 AI·추론 칩 쪽 오른쪽 칸이 두꺼워졌고(멀티 모델·멀티 칩, EXAONE 외부 공급), "
               "로봇 두뇌는 왼쪽 칸이 NVIDIA 스택으로 구체화됐다.")
LEDGER = [
    ("의사결정·온톨로지", "Palantir Foundry·AIP", "LG CNS FDE 조직, 그룹 업무 데이터", "높음", "PoC → 본 계약", ["L6-E-002"]),
    ("업무 AI 모델", "Anthropic Claude, OpenAI, Microsoft Copilot, Google Gemini", "EXAONE(API 무료 개방·SI·클라우드 경유 외부 공급), LG유플러스 멀티 모델 조합", "중간", "그룹 도입 계약, 재판매", ["L6-E-006", "L6-M-007", "L6-E-015", "L6-E-013", "L6-E-019", "L6-E-026"]),
    ("로봇 두뇌", "NVIDIA Jetson Thor·Isaac GR00T·Cosmos, Skild AI RFM", "액추에이터(AXIUM), 학습 데이터(목표 50만 시간), PhysicalWorks 포지·바통, 서울대 공동연구센터", "높음", "공동개발·시연", ["L6-E-028", "L6-E-029", "L6-E-025", "L6-E-001", "L6-E-023", "L6-E-024", "L6-E-017"]),
    ("컴퓨팅·AI 팩토리", "NVIDIA GPU·DSX", "LG 냉각(CDU 3종)·BESS가 승인 목록 진입, LG유플러스 추론은 퓨리오사AI NPU 병행", "높음", "파트너 인증", ["L6-E-020", "L6-M-002", "L6-E-026"]),
    ("클라우드·사무 AI", "Microsoft Azure·Copilot", "LG 냉각·에너지·전자기기·네트워크 공급 후보", "중간", "고객 계약 · 공급 검토", ["L6-M-008", "L6-E-016"]),
    ("차량 SW", "Google AAOS·Gemini", "LG전자 차량 플랫폼(시스템 개발·통합)", "중간", "공동개발·시험", ["L6-E-031"]),
]
ledger_rows = "".join(f"""<tr><td class="tgt">{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td><td>{E(d)}</td><td>{E(e)}</td><td>{tags(ids)}</td></tr>""" for a, b, c, d, e, ids in LEDGER)
STAGE_NOTE = "판정: 상용 계약은 LG가 고객인 협력(Palantir·Anthropic·OpenAI·Microsoft)에서만 확인되고, LG가 공급자인 협력(NVIDIA·Microsoft 공급 쪽)은 인증·검토 단계다. 핵심층 여섯 중 셋의 종속이 높다."

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"L6-T1": "NVIDIA 협력 범위", "L6-T2": "파트너 공급망 진입", "L6-T3": "그룹이 고객인 플랫폼 계약",
                   "L6-T4": "Microsoft 협력 범위", "L6-T5": "CVC·전략 투자", "L6-T6": "연구 협력체",
                   "L6-T7": "모빌리티 SW 채널", "L6-T8": "파트너 기술 재판매"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문 또는 주요 언론 보도로 확인했다. "
                "T3는 LG전자 대상 Copilot 계약(보도, DART 원문 미확인)으로 첫 값이 생겼다. T8 Claude 구축 사례는 그룹 내외 구분이 없어 외부 고객 수로 쓰지 않는다. 회동·MOU는 계약과 구분했고, 금액이 공개되지 않은 협력에는 주의 표시를 달았다.")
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

page = f"""<title>L6 LG 글로벌 AI 동맹 · R2 딥리서치 회차 · 2026-12-26</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>LG Group AI</span><span>L6 · Global AI Alliance / Open Innovation</span><span>R2 딥리서치 회차 · 2026-12-26</span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 동맹이 공급 계약이 될까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>파트너별 협력 단계 <small>단계 판정 · 핵심층 종속 지도</small></h2><p class="lead">{E(STAGE_LEAD)}</p>
    {criteria_html}
    <div class="ladder mapgrid auto">{stage_rows}</div><p class="gapnote">{E(STAGE_NOTE)}</p>
    <h3 class="subhead">핵심층 종속 지도</h3><p class="lead">{E(LEDGER_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>핵심층</th><th>외부 파트너</th><th>LG가 쥔 자산</th><th>종속</th><th>현재 단계</th><th>기록</th></tr></thead><tbody>{ledger_rows}</tbody></table></div></section>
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
anchors = set(re.findall(r'id="(L6-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(L6-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "파트너별 협력 단계", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '상용 계약 4곳, 모두 LG가 고객'
SIGNAL_GAUGE = '파트너 13곳 중 상용 계약 이상'
SIGNAL_FRONTIER = 'NVIDIA 파트너 인증 → 공급 계약'
signal = {"question": 'L6', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in STAGES if SG.index(r[1]) >= SG.index("상용 계약")), "of": len(STAGES)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(SG)
signal["items"] = [[r[0], SG.index(r[1]), bool(r[2])] for r in STAGES if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
