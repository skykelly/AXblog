"""records.jsonl → 아티클 HTML (C3 R2 딥리서치 회차, 2027-01-02).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 정보 유형별 지도 → 핵심 지표 → 미확인·경고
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

TITLE = "AI가 만든 정보, 소비자는 믿는가"
QUESTION = "소비자가 구매 판단에 쓰는 정보의 원천은 사람이 만든 것에서 AI가 만든 것으로 어디까지 옮겨갔고, 소비자는 그것을 믿는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2027년 1월 현재 소비자가 정보를 받는 길목에서 AI는 기존 검색과 함께 쓰이는 단계로 올라섰다. 미국 성인 59%가 검색 결과의 AI 요약을 자주 보고, 6개국 응답자 38%가 매주 생성형 AI로 정보를 찾는다. "
            "신뢰는 갈린다. AI 요약을 본 사람의 신뢰는 58%로 올랐지만 AI 챗봇 뉴스를 믿는 사람은 전체의 20%이고, AI가 전부 만든 뉴스(편하다 12%)와 AI 광고(부정 49%)에는 거부감이 크다. "
            "새 웹 글의 절반 안팎은 AI가 쓰지만, AI 답변이 가장 많이 인용하는 곳은 여전히 YouTube·Reddit 같은 사람의 경험담이다.")
ONE_LINE_BASIS = ["C3-M-015", "C3-M-012", "C3-I-003", "C3-I-007", "C3-I-001", "C3-I-004"]
ANSWER_ROWS = [
    ("정보 글", "신규 영문 웹 글의 AI 비중은 49.9%(2026년 1분기)로 절반 안팎에서 멈춰 있다. 영문 웹페이지 무작위 표본 기준으로는 10%다(정의가 다름). 신뢰를 잰 조사는 없다.", ["C3-M-001", "C3-M-019", "C3-I-001"]),
    ("상품 리뷰", "Amazon 베스트셀러 첫 페이지 리뷰의 3%가 AI 생성으로 판정됐다(전체 리뷰를 대표하지 않음). 플랫폼 대응은 금지(무신사)와 허용(쿠팡)으로 갈리고, 리뷰 신뢰를 반복 측정한 조사는 없다.", ["C3-M-011", "C3-E-003", "C3-I-005"]),
    ("광고", "광고 임원 83%가 제작에 AI를 쓴다. 미국 성인 49%는 광고의 AI 사용을 부정적으로 보고, 젊은 층의 AI 광고 부정 비율은 1년 새 12%p 올랐다.", ["C3-M-009", "C3-M-018", "C3-M-008", "C3-I-007"]),
    ("정보 받는 경로", "검색 AI 요약을 자주 보는 미국 성인은 59%(전년 45%), 생성형 AI로 매주 정보를 찾는 6개국 응답자는 38%(전년 24%)다. AI 요약을 본 사람의 신뢰는 58%(전년 53%)로 올랐고, AI 챗봇 뉴스를 믿는 사람은 전체의 20%다.", ["C3-M-015", "C3-M-012", "C3-M-004", "C3-I-003"]),
    ("원천 매체 유입", "챗봇 뉴스 이용자의 42%는 출처를 자주 누르지만 전체 응답자 기준으로는 4%(검색 19%)다. 퍼블리셔 Google 검색 유입 40.2% 감소는 Chartbeat 보고서를 인용한 보도 기준이며 감소의 정의는 확인되지 않았다.", ["C3-M-005", "C3-M-006", "C3-I-002"]),
    ("AI 답변의 인용 원천", "2026년 11월 미국 Google AI 개요의 인용 점유 상위는 YouTube 24.5%, Reddit 18.1%, Facebook 12.4%다. 업종 질문 답변에서 YouTube를 인용한 비율은 1년 새 9%에서 30%로 늘었다.", ["C3-M-016", "C3-M-020", "C3-I-004"]),
    ("한국", "소비자 74.5%가 AI 가상인물 추천에 표시가 필요하다고 답했다. 가상인물 광고 표시는 시행됐지만 게시자·이용자 표시 의무는 입법 전 단계이고, AI 기본법 과태료 계도기간의 종료일은 정해지지 않았다.", ["C3-M-017", "C3-E-005", "C3-E-009", "C3-E-006", "C3-E-001", "C3-I-006"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 웹에 새로 올라오는 글의 절반 안팎은 AI가 쓰고, 원문 대신 AI 요약으로 정보를 받는 소비자도 늘고 있다. 그러나 믿음은 따라오지 않았다. "
               "AI가 전해준 뉴스를 믿는 사람은 5명 중 1명이고, 정작 AI는 브랜드 사이트보다 Reddit·YouTube 같은 사람의 경험담을 가장 많이 인용한다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "'믿음은 따라오지 않았다'는 단정을 고쳤다. 같은 기관 반복 측정에서 AI 요약 신뢰가 53%에서 58%로 올랐다. 거부감은 AI가 직접 만든 뉴스·광고에 있다. 브랜드 사이트와의 비교는 도메인 순위 기준에 한해 쓴다.",
     ["C3-M-015", "C3-M-012", "C3-I-003", "C3-I-007", "C3-I-004"]),
    ("정보 받는 경로 · AI 경유 정도", "얼리어답터 (잠정)", "확산 (잠정)",
     "6개국 생성형 AI 정보 탐색 주간 이용 38%, 미국 AI 요약 자주 노출 59%로 기준(25~50%, 실제 이용 설문)에 들었다. 주 경로로 쓰는 비율이 아니라 함께 쓰는 비율이고 AI 요약 노출은 검색 안에서 일어나 잠정으로 둔다.",
     ["C3-M-012", "C3-M-015"]),
    ("정보 받는 경로 · 소비자 신뢰", "낮음", "상승",
     "같은 기관(Pew) 반복 측정에서 AI 요약을 본 사람의 신뢰가 5%p 올랐다(기준 3%p 이상). 전체 인구 기준 AI 챗봇 뉴스 신뢰 20%는 반복 값이 없어 그대로 둔다.",
     ["C3-M-015", "C3-M-004"]),
    ("포털 칩 · 게이지", "정보 글·광고가 확산, 신뢰는 낮음 · 5개 중 2개", "정보 글·광고·정보 경로가 확산, 신뢰는 갈림 · 5개 중 3개", "정보 받는 경로의 단계와 신뢰 판정을 바꾼 결과다.", ["C3-M-012", "C3-M-015"]),
    ("해석 C3-I-003 (AI를 거친 정보의 신뢰)", "약화 · 이용은 늘지만 신뢰는 따라오지 않음", "중립 · 분모에 따라 갈림",
     "노출자·이용자 기준 신뢰는 오르거나 높고 전체 인구 기준은 낮다(단정반증). 광고 근거는 새 해석으로 옮겼다.", ["C3-M-015", "C3-M-013", "C3-M-004", "C3-I-003"]),
    ("해석 C3-I-007 (AI가 만든 콘텐츠의 수용)", "없음", "약화 (신규)",
     "전부 AI로 만든 뉴스가 편하다는 응답 12%, 광고 AI 사용 부정 49%, 젊은 층 AI 광고 부정 비율 12%p 상승.", ["C3-M-013", "C3-M-018", "C3-M-008", "C3-I-007"]),
    ("해석 C3-I-004 (AI가 기대는 원천)", "Reddit·YouTube 인용 1·2위, 브랜드 비교는 다음 회차 검토", "사용자 생성 플랫폼 우위 유지, 판단은 단일 도메인 순위 기준에 한함",
     "2026년 11월 Ahrefs 도메인 점유와 Scrunch 인용 비율이 같은 방향이다. 브랜드 사이트를 묶어 센 분석과는 분모가 다르다.", ["C3-M-016", "C3-M-020", "C3-I-004"]),
    ("해석 C3-I-006 (한국 신뢰 장치)", "이용자 표시 의무를 12월까지 추진", "2026년 말 기준 게시자·이용자 표시 모두 입법 전",
     "방미통위 개정의 시행일·적용 대상이 확정되지 않았고, 과기정통부 연구반 안과 방송 AI 윤리원칙이 더해졌다.", ["C3-E-006", "C3-E-009", "C3-E-010", "C3-I-006"]),
    ("세부 전망", "6건 진행 중", "9건 진행 중 (판정 0건)",
     "마감이 지난 전망은 없다. 챗봇 뉴스 이용(Pew·DNR)과 AI 기본법 게시자 표시 개정안 발의에 대한 전망 3건을 더했다.", ["C3-F-007", "C3-F-008", "C3-F-009"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">정보 글·광고(확산)와 상품 리뷰·AI 답변의 인용 원천(실험)의 단계, 정보 글·광고·리뷰의 신뢰 판정은 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2027-01-02)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("정보를 만드는 일은 절반 안팎까지 AI로 넘어갔고 그 수준에서 멈춰 있다. Graphite가 신규 영문 글을 탐지기 3종 평균으로 판정한 AI 비중은 2026년 1분기 49.9%이고, 50%를 넘은 분기는 2025년 4분기(50.9%) 하나뿐이다. "
     "Pew가 2026년 7월 영문 웹페이지 무작위 표본을 본 결과로는 10%가 뚜렷한 AI 작성 신호를 보였다. 두 값은 대상과 정의가 달라 비교하지 않는다.",
     ["C3-M-001", "C3-M-019", "C3-I-001"]),
    ("정보를 받는 길목은 빠르게 AI로 옮겨 가고 있다. 검색 결과의 AI 요약을 자주 보는 미국 성인은 1년 새 45%에서 59%로 늘었다. 6개국에서 생성형 AI로 매주 정보를 찾는 비율은 2024년 11%, 2025년 24%, 2026년 38%다. "
     "뉴스로 좁히면 아직 작다. AI 챗봇으로 매주 뉴스를 보는 비율은 DNR 기준 10%(한국 14%), 미국 성인 중 챗봇에서 뉴스를 적어도 가끔 얻는 비율은 15%다.",
     ["C3-M-015", "C3-M-012", "C3-M-003", "C3-M-014"]),
    ("원천 매체로 가는 길은 좁아졌다. 챗봇 뉴스 이용자의 42%는 출처를 자주 누르지만 전체 응답자 기준으로는 4%로 검색(19%)보다 낮다. "
     "Chartbeat 보고서를 인용한 보도에 따르면 퍼블리셔로 가는 Google 검색 유입은 2025년 7월~2026년 7월 40.2% 줄었다. 이 값은 원보고서가 아닌 인용 보도 기준이고, 페이지뷰 수 감소인지 비중 감소인지 밝혀지지 않았다. 감소의 원인이 AI 요약인지도 확인되지 않았다.",
     ["C3-M-005", "C3-M-006", "C3-I-002"]),
    ("신뢰는 분모에 따라 갈린다. AI 요약을 본 미국 성인 중 믿는 비율은 53%에서 58%로 올랐고, 생성형 AI 이용자의 72%는 AI의 뉴스 답변을 믿는다. "
     "전체 인구로 넓히면 AI 챗봇 뉴스를 믿는 사람은 20%로 검색엔진(32%)·소셜(22%)보다 낮다. 챗봇으로 뉴스를 보는 미국 성인의 57%는 부정확하다고 보는 정보를 적어도 가끔 접한다.",
     ["C3-M-015", "C3-M-013", "C3-M-004", "C3-M-014", "C3-I-003"]),
    ("AI가 직접 만든 콘텐츠에는 거부감이 크다. 전부 AI로 만든 뉴스가 편하다는 응답은 12%로 2024년 이후 12~14%에 머문다. 광고 임원의 83%가 제작에 AI를 쓰지만 미국 성인 49%는 광고의 AI 사용을 부정적으로 보고, "
     "AI로 만든 사람·목소리는 공개하더라도 받아들일 수 없다는 응답이 62%다. 젊은 층의 AI 광고 호감은 45%로 광고주 기대(82%)와 37%p 벌어졌다.",
     ["C3-M-013", "C3-M-009", "C3-M-018", "C3-M-008", "C3-I-007"]),
    ("AI 답변의 재료는 여전히 사람의 경험담이다. 2026년 11월 미국 Google AI 개요의 인용 점유 상위는 YouTube(24.5%)·Reddit(18.1%)·Facebook(12.4%)이고, 업종 질문 답변에서 이들을 인용한 비율도 1년 새 늘었다. "
     "브랜드 사이트를 묶어 세면 인용이 더 많다는 업체 분석도 있어 이 판단은 단일 도메인 순위 기준이다. 리뷰에서는 Amazon 베스트셀러 첫 페이지 리뷰 3만 건 중 3%가 AI 생성으로 판정됐다.",
     ["C3-M-016", "C3-M-020", "C3-M-007", "C3-I-004", "C3-M-011", "C3-I-005"]),
    ("한국은 표시 규제를 광고 쪽부터 좁게 만들었다. AI 가상인물 추천·보증 광고 표시가 6월 시행됐고, AI 기본법 표시 의무는 AI 사업자 대상이며 과태료 계도기간의 종료일은 2026년 말까지 발표되지 않았다. "
     "게시자 딥페이크 표시는 과기정통부 연구반 안, 이용자 표시 의무는 방미통위의 정보통신망법 개정 추진 단계다. 방송은 12월 구속력 없는 AI 활용 윤리원칙으로 표시를 권했다. "
     "AI 상품을 써 본 한국 성인의 74.5%는 가상인물 추천에 표시가 필요하다고 답했다.",
     ["C3-E-005", "C3-E-001", "C3-E-009", "C3-E-006", "C3-E-010", "C3-M-017", "C3-I-006"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("10~12월 사건은 AI 생성물 표시 규칙의 세부 설계에 몰렸다. EU는 12월 2일 기존 생성형 AI의 기계 판독 표시 경과기간이 끝났다. "
               "한국은 과기정통부 연구반 안(게시자 딥페이크 표시)과 방송 AI 윤리원칙이 나왔고, 시민단체가 AI 기본법과 정보통신망법의 역할 분담을 제안했다. "
               "방미통위의 이용자 표시 의무와 AI 기본법 과태료 계도기간 종료일은 2026년 말까지 확정되지 않았다.")
EVENTS_LEAD_IDS = ["C3-E-007", "C3-E-009", "C3-E-010", "C3-E-011", "C3-E-006", "C3-E-001"]
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("소비자 정보 생태계 관점에서 2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 신뢰 장치(표시 의무 집행, 플랫폼의 AI 리뷰 정책, 출처 표시)가 AI 정보의 확산 속도를 따라잡느냐다. "
                 "2027-01-02 현재 낙관 시나리오의 세 조건(AI 뉴스 신뢰 전체 26% 이상, 쿠팡·네이버의 이용자 리뷰 AI 표시·제한, AI 기본법 과태료 집행)은 아직 하나도 충족되지 않았다. "
                 "R2에서는 챗봇 뉴스 이용과 AI 기본법 게시자 표시 개정안 발의에 대한 세부 전망 3건을 더했다.")
FORECAST_LEAD_IDS = ["C3-M-004", "C3-F-004", "C3-E-001", "C3-F-007", "C3-F-008", "C3-F-009"]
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

# 5. 정보 유형별 지도 -----------------------------------------------
LEVELS = ADOPTION
TRUST = {"상승": "brand", "유지": "neutral", "약화": "agent", "높음": "brand", "보통": "neutral", "낮음": "agent", "측정 없음": "contest", "해당 없음": "contest"}
MAP_LEAD = ("AI가 만드는 쪽에서는 정보 글과 광고가 확산 단계다. AI를 거쳐 정보를 받는 쪽은 R2에서 확산(잠정)으로 올렸고, 리뷰와 AI 답변의 인용 원천은 실험 단계다. "
            "신뢰는 AI 요약을 본 사람 사이에서 올랐고, 광고는 반복 측정에서 부정 반응이 늘었다. AI 답변이 기대는 원천은 여전히 사람의 경험담이다.")
MAP_LEAD_IDS = ["C3-M-001", "C3-M-009", "C3-M-012", "C3-M-015", "C3-M-008", "C3-M-016"]
# (유형, 영문, 종류, AI 생성·경유 정도, 잠정, 신뢰, 근거 설명, 기록)
MAP = [
    ("정보 글", "Articles", "생성", "확산", False, "측정 없음",
     "신규 영문 웹 글의 AI 비중 49.9%(2026년 1분기, 탐지기 3종 평균). 2025년 4분기 50.9%가 유일하게 50%를 넘었고 최신 분기는 다시 50% 아래. 영문 웹페이지 무작위 표본 기준 10%(정의가 다름).", ["C3-M-001", "C3-M-019"]),
    ("광고", "Ads", "생성", "확산", True, "약화",
     "광고 임원 83%가 제작에 AI를 쓴다(사용 여부라 한 단계 낮춰 적용). 젊은 층의 AI 광고 부정 비율 1년 새 12%p 증가, 미국 성인 49%가 광고의 AI 사용에 부정적.", ["C3-M-009", "C3-M-008", "C3-M-018"]),
    ("상품 리뷰", "Reviews", "생성", "실험", True, "측정 없음",
     "AI 생성 의심 리뷰 지표가 2022년 대비 약 400% 증가했고, 베스트셀러 첫 페이지 리뷰의 3%가 AI 생성으로 판정됨(전체 리뷰 대표성 없음). 플랫폼 대응은 금지·허용·판매자 콘텐츠만 표시로 갈림.", ["C3-M-002", "C3-M-011", "C3-E-003"]),
    ("정보 받는 경로", "Delivery", "경유", "확산", True, "상승",
     "6개국 생성형 AI 정보 탐색 주간 이용 38%, 미국 AI 요약 자주 노출 59%. 주 경로 비율이 아니라 함께 쓰는 비율이라 잠정. AI 요약을 본 사람의 신뢰 53%→58%(Pew 반복 측정), 전체 인구 기준 AI 챗봇 뉴스 신뢰는 20%.", ["C3-M-012", "C3-M-015", "C3-M-004"]),
    ("AI 답변의 인용 원천", "Citations", "순환", "실험", True, "해당 없음",
     "미국 Google AI 개요 인용 점유 1~3위는 YouTube·Reddit·Facebook(2026년 11월). 인용 글 중 AI 생성 비율은 Graphite가 ChatGPT·Perplexity 인용 영문 글의 약 18%로 측정했으나 2025년 값이고 탐지기 1종이라 확인 필요. 원천은 아직 대체로 사람.", ["C3-M-016", "C3-M-007"]),
]
TYPE_DEF = {
    "정보 글": ("생성", "새로 올라오는 웹 글 중 AI가 쓴 비율"),
    "광고": ("생성", "집행되는 광고 소재 중 AI로 만든 비율"),
    "상품 리뷰": ("생성", "올라오는 리뷰 중 AI가 쓴 비율"),
    "정보 받는 경로": ("경유", "소비자가 구매 정보·뉴스를 주로 AI를 거쳐 받는 비율"),
    "AI 답변의 인용 원천": ("순환", "AI 답변이 인용한 출처 중 AI가 만든 콘텐츠의 비율"),
}
TRUST_DEF = [
    ("상승 / 약화", "같은 기관의 반복 측정에서 3%p 이상 오르거나 내림"),
    ("유지", "반복 측정에서 변화가 3%p 안"),
    ("높음 / 보통 / 낮음", "반복 측정이 없을 때 수준만 표시 (신뢰 응답 66% 초과 / 33~66% / 33% 미만)"),
    ("측정 없음", "신뢰를 잰 조사가 없음"),
    ("해당 없음", "신뢰를 물을 대상이 아닌 항목"),
]
def tip_type(t):
    k, m = TYPE_DEF[t]
    return f"{t} ({k}) — 측정: {m}."
def tip_trust(t):
    for k, v in TRUST_DEF:
        if t in k.split(" / "):
            return f"{t} — {v}."
    return t
criteria_html = criteria_panel([
    ("판정 항목: 다섯 정보 유형", ["유형", "종류", "측정하는 것"], [[f"<b>{E(k)}</b>", E(v[0]), E(v[1])] for k, v in TYPE_DEF.items()]),
    adoption_block("축 1. AI 생성·경유 정도"),
    ("축 2. 소비자 신뢰", ["판정", "기준"], [[E(k), E(v)] for k, v in TRUST_DEF]),
], extra_rules=["생성 항목의 주류는 50% 이상이면서 사람이 만든 콘텐츠의 비중이 줄어든 것이 확인돼야 한다.",
                "'제작에 AI를 쓴다'처럼 사용 여부만 있는 수치는 '해 본 적 있다'와 같게 보고 한 단계 낮춰 적용한다."])
map_rows = "".join(f"""<div class="rung"><div class="stage"><b tabindex="0" data-tip="{E(tip_type(ko))}">{E(ko)}</b><span>{E(en)}</span></div>
  <div class="lvcell"><span class="region">AI 생성·경유 정도</span>{gauge(LEVELS, l, adoption_tip(l), lp)}</div>
  <div class="lvcell"><span class="region">소비자 신뢰</span>{chip(t, TRUST[t], tip_trust(t))}</div>
  <p class="why">{E(w)} {tags(ids)}</p></div>""" for ko, en, kind, l, lp, t, w, ids in MAP)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"C3-T1": "신규 웹 글 AI 생성 비중", "C3-T2": "상품 리뷰의 AI 생성 추세", "C3-T3": "AI 경유 정보 신뢰도",
                   "C3-T4": "원천 매체로의 유입", "C3-T5": "AI 답변의 인용 원천", "C3-T6": "AI 광고에 대한 소비자 태도",
                   "C3-T7": "AI 콘텐츠 표시 규제", "C3-T8": "한국 소비자의 AI 정보 신뢰"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 원문으로 확인했다. {', '.join(empty_ind)} 항목은 수치 대신 주요 사건(AI 기본법, 공정위 지침, EU AI Act)으로 추적한다. "
                "정보 글(C3-T1)과 상품 리뷰(C3-T2)는 2026년 10~12월에 같은 방법의 새 측정값이 없다. 측정치 상당수가 탐지 업체·업계 단체 조사라 방법론 주의 표시를 달았고, 원문을 열지 못한 조사는 미확인으로 따로 표시했다.")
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

page = f"""<title>C3 정보 원천과 신뢰 · R2 딥리서치 회차 · 2027-01-02</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Future Customer Lab</span><span>C3 · Content, Information &amp; Trust</span><span>R2 딥리서치 회차 · 2027-01-02</span><span><a href="../../changes.html#C3">변경 이력</a></span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)} {tags(EVENTS_LEAD_IDS)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 소비자는 AI가 만든 정보를 믿게 될까</small></h2><p class="lead">{E(FORECAST_LEAD)} {tags(FORECAST_LEAD_IDS)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>정보 유형별 지도 <small>AI 생성·경유 정도 · 소비자 신뢰</small></h2><p class="lead">{E(MAP_LEAD)} {tags(MAP_LEAD_IDS)}</p>
    {criteria_html}
    <div class="ladder mapgrid two">{map_rows}</div>
    <p class="frontier-note">유형 이름과 판정에 마우스를 올리거나 누르면 기준이 보입니다</p></section>
  <section><h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2><p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th>기준 시점</th><th>기록</th></tr></thead><tbody>{mrows}</tbody></table></div></section>
  <section><h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table><thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead><tbody>{wrows}</tbody></table></div></section>
  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
        <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
    <span>다음 회차: 딥리서치 R3는 2027년 2월 첫 토요일 순환, 그 사이 매주 월요일 정기 수집으로 지표·사건만 갱신합니다.</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(C3-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(C3-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "정보 유형별 지도", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '정보 글·광고·정보 경로가 확산, 신뢰는 갈림'
SIGNAL_GAUGE = '정보 유형 5개 중 AI 생성·경유가 확산 이상'
SIGNAL_FRONTIER = '상품 리뷰'
signal = {"question": 'C3', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in MAP if r[3] in ("확산", "주류")), "of": len(MAP)}
# 포털 띠: 항목마다 단계(0~3)와 잠정 여부
signal["kind"] = "band"
signal["levels"] = list(LEVELS)
signal["items"] = [[r[0], LEVELS.index(r[3]), bool(r[4])] for r in MAP if True]
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
