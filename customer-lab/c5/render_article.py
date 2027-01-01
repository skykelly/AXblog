"""records.jsonl → 아티클 HTML (C5 R2 딥리서치 회차, 2027-01-02).
순서: 한 줄 답(+R1 대비 바뀐 판정) → 해석 → 주요 사건 → 전망 → 수요를 만드는 변화 순위 → 핵심 지표 → 미확인·경고
출력: article_r2.html, signal_r2.json (R1 보관본 article_r1.html·signal_r1.json은 건드리지 않는다)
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

TITLE = "어떤 삶의 변화가 수요를 만드는가"
QUESTION = "어떤 가구 변화와 생활 사건이 새로운 수요를 만들고 있는가?"

# 1. 한 줄 답 ----------------------------------------------------------
ONE_LINE = ("2027년 1월 현재 수요를 가장 빠르게 만드는 변화는 출생 증가다(2026년 1~10월 출생아 24만 3천 명, +13.9%, 28개월 연속). 다만 월별 증가율은 11%대로 내려오고 있다. "
            "가장 큰 기반은 1인 가구(일반가구의 36.6%)와 고령 가구(가구주 65세 이상 28.8%, 고령자가 있는 가구 33.3%로 정의에 따라 다름)이고, 1인 가구 증가분의 약 84%가 60세 이상이다. "
            "혼인은 8~10월 석 달 연속 줄어 둔화했고, 이사·주택 거래·준공이 함께 줄면서 오프라인 가전·가구 매출도 줄었다.")
ONE_LINE_BASIS = ["C5-I-001", "C5-I-002", "C5-I-007", "C5-I-005", "C5-I-004"]
ANSWER_ROWS = [
    ("1위 출생·육아 · 지속", "2026년 10월 출생아 2만 4,417명(+11.0%), 1~10월 24만 3,312명(+13.9%), 10월 합계출산율 0.90명. 월별 증가율은 8월 13.0%, 9월 12.2%, 10월 11.0%로 내려오는 중. 유아차·기저귀 매출 증가 발표가 이어졌다(업체·기간 다름). 수요: 육아용품·육아 가전, 돌봄 서비스.", ["C5-M-025", "C5-M-030", "C5-M-014", "C5-M-021"]),
    ("2위 1인·소형 가구 · 지속", "1인 가구 824만(일반가구의 36.6%). 1년 새 늘어난 19만 9천 가구 중 약 84%가 60세 이상이고 70세 이상이 1인 가구의 20.7%. 4인 이상 가구는 4.6% 감소. 수요: 소형·개인화 제품, 구독·렌털, 혼자 사는 고령자 생활 지원.", ["C5-M-001", "C5-M-024", "C5-M-002"]),
    ("3위 고령 가구 · 지속", "가구주 65세 이상 가구 650만 7천(전체 가구의 28.8%, 2026년), 65세 이상 고령자가 있는 가구 749만 5천(일반가구의 33.3%, 2025년 11월). 정의·기준 시점이 달라 직접 비교하지 않는다. 고령자 1인 가구 245만 6천(+7.3%). 수요: 돌봄·안전·건강, 쉬운 조작.", ["C5-M-003", "C5-M-031"]),
    ("4위 혼인·신혼 · 둔화", "1~10월 혼인 19만 9,216건(+1.8%), 누계 증가율은 1~7월 6.1%에서 낮아졌고 10월은 -12.9%. 2025년 신혼부부 97만 2천 쌍으로 처음 증가. 2027년 1월 1일 이후 혼인신고 부부에 100만 원 지원. 수요: 신혼 가전·가구, 신혼 주거.", ["C5-M-026", "C5-M-030", "C5-M-023", "C5-E-007"]),
    ("5위 이사·입주 · 축소", "2026년 1~11월 이동자 551만 5천 명(-1.3%), 10·11월 증가는 기저효과. 11월 주택 매매 -14.5%, 주택 준공 -13.8%. 대형마트 가전·문화 매출 10월 -29.1%, 11월 -25.4%, 한샘 3분기 매출 -19%. 2027년 입주 예정은 직방 기준 +2.0%, 서울은 감소.", ["C5-M-027", "C5-M-032", "C5-M-033", "C5-M-029", "C5-M-034", "C5-E-008", "C5-M-028"]),
    ("수요 신호 · 가계 지출", "3분기 가구당 소비지출 303만 원, 명목 +2.9%, 실질 0.0%. 가정용품·가사서비스는 실질 -0.6%(보도 기준). 생활 사건이 가구·가전 지출로 번졌는지는 확인되지 않았다.", ["C5-M-018", "C5-M-012"]),
]
answer_rows = "".join(f'<div class="arow"><dt>{E(k)}</dt><dd>{E(v)} {tags(ids)}</dd></div>' for k, v, ids in ANSWER_ROWS)

# 1-1. R1 대비 바뀐 판정 -------------------------------------------------
R1_ONE_LINE = ("2026년 10월 현재 수요를 가장 빠르게 만드는 변화는 출생·혼인 반등이다(1~7월 출생아 14.7% 증가, 2025년 혼인 7년 만에 최다). 다만 증가율은 3~4월 정점을 지났다. "
               "가장 큰 기반은 1인 가구(일반가구의 36.6%)와 고령 가구(28.8%)다. 반대로 이사는 7·8월에 다시 줄었고 입주 물량도 줄어, 가전·가구 교체를 일으키던 계기가 약해지고 있다.")
CHANGES = [
    ("한 줄 답", R1_ONE_LINE, ONE_LINE,
     "혼인이 8~10월 석 달 연속 줄어 출생과 혼인을 한 묶음으로 볼 수 없게 됐다. 고령 가구는 정의별 값을 병기했고, 주택 매매·준공과 유통 매출 감소를 더했다.",
     ["C5-M-026", "C5-M-030", "C5-M-031", "C5-M-032", "C5-M-034"]),
    ("순위 1위", "출생·혼인 반등 (지속)", "출생·육아 (지속)", "출생은 28개월 연속 늘었고 월별 증가율은 11%대로 내려왔다. 혼인은 따로 떼어 4위로 둔다.", ["C5-M-025", "C5-M-030"]),
    ("순위 · 혼인", "1위에 포함", "4위 혼인·신혼 (둔화)", "월 혼인이 8월 -1.2%, 9월 -11.7%, 10월 -12.9%이고 누계 증가율이 1.8%로 낮아졌다.", ["C5-M-030", "C5-M-015", "C5-M-026"]),
    ("순위 · 고령 가구 규모", "650.7만 가구 · 28.8%", "28.8%(가구주 65세 이상)와 33.3%(고령자가 있는 가구) 병기", "인구주택총조사의 '고령자가 있는 가구'는 정의·기준 시점이 달라 값이 다르다(상충, 확인 필요).", ["C5-M-003", "C5-M-031"]),
    ("해석 C5-I-001", "신혼과 육아가 가장 빠르게 커진다", "육아가 가장 빠르게 커진다, 신혼은 빠짐", "혼인 감소로 '신혼' 부분이 맞지 않게 됐다(단정반증).", ["C5-I-001", "C5-M-026"]),
    ("해석 C5-I-006", "가계 소비는 회복 중", "가계 소비는 실질로 멈춤", "3분기 소비지출 실질 0.0%, 가정용품·가사서비스 실질 -0.6%(보도 기준).", ["C5-I-006", "C5-M-018"]),
    ("해석 신규", "없음", "C5-I-007 1인 가구의 고령화 · C5-I-008 2027년 정책 지원과 통계 시점", "1인 가구 증가분의 약 84%가 60세 이상이다. 혼인지원금 기준일(2027-01-01 이후 신고)로 월별 혼인에 신고 시점 변화가 섞일 수 있다.", ["C5-I-007", "C5-I-008"]),
    ("전망 C5-F-002 (2026년 혼인 24만 건 이상)", "진행 중, 달성 수순", "진행 중, 달성 불확실", "10월 -12.9%이고, 11~12월이 약 7.8% 넘게 줄면 빗나간다(역산). 판정은 2027-03.", ["C5-F-002", "C5-M-026"]),
    ("전망 C5-F-101 (낙관 시나리오)", "진행 중", "진행 중, 조건 (1) 충족 가능성 낮음", "2026년 1~11월 이동자가 1.3% 적어 12월에 약 14% 늘어야 2025년 수준이 된다(역산). 주택 매매는 10·11월 연속 감소.", ["C5-F-101", "C5-M-027", "C5-M-032"]),
    ("포털 칩 · 표시", "1위 출생·혼인 반등 · 늘리는 변화 3개, 줄이는 변화 1개", "1위 출생·육아 · 늘리는 변화 4개(둔화 1개), 줄이는 변화 1개", "혼인을 따로 떼어 순위가 5개가 됐다.", ["C5-M-026"]),
]
change_rows = "".join(f"""<tr><td class="tgt">{E(k)}</td><td class="muted">{E(a)}</td><td>{E(b)}</td><td>{E(w)} {tags(ids)}</td></tr>""" for k, a, b, w, ids in CHANGES)
changes_html = f"""<h3 class="subhead">R1 대비 바뀐 판정</h3><p class="lead muted">1인 가구·고령 가구의 '지속', 이사·입주의 '축소' 판정은 유지했다. 바뀐 항목만 적는다.</p>
  <div class="tablewrap"><table><thead><tr><th>항목</th><th>R1 (2026-10-09)</th><th>R2 (2027-01-02)</th><th>이유 · 근거</th></tr></thead><tbody>{change_rows}</tbody></table></div>"""

# 2. 해석 --------------------------------------------------------------
NARRATIVE = [
    ("가장 빠르게 움직이는 것은 출생이다. 2026년 10월 출생아는 2만 4,417명으로 11.0% 늘었고, 1~10월 누계는 24만 3,312명으로 13.9% 늘었다. 출생아는 2024년 7월부터 28개월 연속 늘었다. "
     "다만 월별 증가율은 8월 13.0%, 9월 12.2%, 10월 11.0%로 내려오고 있다. 장래인구추계(중위)는 출생아가 2028년 약 31만 5천 명에서 정점을 찍고 2029년부터 줄어든다고 본다. "
     "유통사 발표로는 SSG닷컴 유아차 매출이 1~11월 76%, 롯데마트 3분기 기저귀 매출이 87.6% 늘었다(업체·기간 다름).",
     ["C5-M-025", "C5-M-030", "C5-M-014", "C5-E-006", "C5-M-021", "C5-I-001"]),
    ("혼인은 둔화했다. 월 혼인은 8월 -1.2%, 9월 -11.7%, 10월 -12.9%로 감소 폭이 커졌고, 1~10월 누계 증가율은 1~9월 3.4%에서 1.8%로 낮아졌다. 2025년 11월 기준 신혼부부는 97만 2천 쌍으로 2015년 작성 이후 처음 늘었다. "
     "2027년부터 1월 1일 이후 혼인신고 부부에게 100만 원을 주는 혼인지원금이 시행돼, 연말 전후 월별 혼인에는 신고 시점 변화가 섞일 수 있다.",
     ["C5-M-030", "C5-M-015", "C5-M-026", "C5-M-023", "C5-E-007", "C5-I-008"]),
    ("규모로는 1인 가구와 고령 가구가 가장 큰 기반이다. 1인 가구는 824만 가구로 일반가구의 36.6%이고, 1년 새 늘어난 19만 9천 가구 중 약 84%가 60세 이상이다. "
     "고령 가구는 정의에 따라 값이 다르다. 가구주 65세 이상 가구는 650만 7천 가구(전체 가구의 28.8%, 2026년)이고, 65세 이상 고령자가 있는 가구는 749만 5천 가구(일반가구의 33.3%, 2025년 11월)다. "
     "고령자 1인 가구는 245만 6천 가구로 1년 새 7.3% 늘었다. 4인 이상 가구는 1년 새 4.6% 줄었다.",
     ["C5-M-001", "C5-M-024", "C5-M-003", "C5-M-031", "C5-M-002", "C5-I-002", "C5-I-003", "C5-I-007"]),
    ("이사와 입주는 줄고 있다. 2026년 1~11월 국내 이동자는 551만 5천 명으로 1.3% 적고, 10·11월 증가는 전년 감소의 기저효과로 설명된다. 11월 주택 매매는 5만 2,490건으로 14.5%, 주택 준공은 2만 618호로 13.8% 줄었다. "
     "2027년 아파트 입주 예정은 직방 기준 18만 6,942가구로 2.0% 많지만 서울은 줄고, 집계처마다 값이 다르다. "
     "같은 시기 대형마트 가전·문화 매출은 10월 29.1%, 11월 25.4% 줄었고, 한샘 3분기 매출은 19% 줄었다.",
     ["C5-M-027", "C5-M-017", "C5-M-032", "C5-M-033", "C5-M-028", "C5-M-029", "C5-M-034", "C5-E-008", "C5-I-004", "C5-I-005"]),
    ("가계 소비는 실질로 멈췄다. 3분기 가구당 소비지출은 303만 원으로 명목 2.9% 늘었지만 실질 0.0%였고, 가정용품·가사서비스는 실질 0.6% 줄었다(보도 기준). "
     "2분기 가정용품·가사서비스 +17.9%는 고유가 피해지원금과 삼성전자 환급 행사로 설명됐다. 생활 사건이 가구·가전 지출로 번졌는지는 확인되지 않았다.",
     ["C5-M-018", "C5-M-012", "C5-I-006"]),
]
narrative_html = "".join(para(t, ids) for t, ids in NARRATIVE)
DIR = {"강화": "up", "약화": "down", "중립": "flat"}
irows = "".join(f"""<tr id="{E(r['id'])}"><td><span class="dir {DIR[r['direction']]}">{E(r['direction'])}</span></td>
  <td class="tgt">{E(r['target'])}</td><td>{E(r['statement'])}</td><td>{tags(r['basis'])}</td><td class="idc"><code>{E(r['id'])}</code></td></tr>"""
  for r in recs if r["type"] == "해석")

# 3. 주요 사건 (최신순) ------------------------------------------------
EVENTS_LEAD = ("C5는 공식 통계가 중심이라 사건은 적다. R1 이후 사건은 정책과 실적이다. 12월 장래인구추계는 출생아가 2028년 정점 뒤 줄어든다고 봤고, "
               "인구전략위원회는 2027년 혼인지원금(1월 1일 이후 혼인신고 부부 100만 원)과 아이맞이지원금을 발표했다. 가구 업체 한샘은 3분기 매출이 19% 줄었다. 7·8월 이동 감소도 사건으로 남겼다.")
events = sorted([r for r in recs if r["type"] == "사건" and r.get("verified")], key=lambda r: r["date"], reverse=True)
erows = "".join(f"""<li id="{E(r['id'])}"><time>{E(r['date'])}</time><div><b>{E(r['actor'])}</b> {E(r['statement'])}
  <div class="src">{src_links(r)} <code>{E(r['id'])}</code></div></div></li>""" for r in events)

# 4. 전망 --------------------------------------------------------------
FORECAST_LEAD = ("2027년 말을 기준으로 두 시나리오를 세웠다. 갈림길은 출생 증가가 기저효과를 넘어 이어지는지, 그리고 이사·주택 거래가 살아나 교체 수요가 돌아오는지다. "
                 "R2 시점에 낙관 시나리오의 첫 조건(2026년 이동자 2025년 이상)은 1~11월 누계가 1.3% 적어 충족 가능성이 낮고, 2026년 혼인 24만 건 전망(C5-F-002)은 8~10월 감소로 달성이 불확실해졌다. "
                 "R2에서 2027년 상반기 혼인 증가, 2026년 1인 가구 비중 37% 이상, 2027년 이동자 감소 전망 3건을 더했다.")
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

# 5. 수요를 만드는 변화 순위 -----------------------------------------------
SPEED = {"가속": "brand", "지속": "platform", "둔화": "contest", "축소": "agent"}
RANK_LEAD = ("속도와 규모를 함께 보고 순위를 매겼다. 속도는 가속·지속·둔화·축소로 적는다. 1위는 가장 빠르게 늘고 있는 변화, 2·3위는 규모가 크고 꾸준한 변화, 4위는 늘었지만 둔화한 변화다. "
             "5위는 수요를 줄이는 방향의 변화로, 다른 변화가 만든 수요를 일부 상쇄한다. 1인 가구와 고령 가구는 일부 겹친다.")
RANK = [
    (1, "출생·육아", "1~10월 출생아 24만 3천 명(+13.9%), 월 증가율 11%대로 내려옴", "지속", "육아용품·육아 가전, 돌봄 서비스", ["C5-M-025", "C5-M-030", "C5-M-021"]),
    (2, "1인·소형 가구", "1인 824만 가구(일반가구의 36.6%), 증가분의 약 84%가 60세 이상 · 4인 이상 −4.6%", "지속", "소형·개인화 제품, 구독·렌털, 혼자 사는 고령자 생활 지원", ["C5-M-001", "C5-M-024", "C5-M-002"]),
    (3, "고령 가구 확대", "가구주 65세 이상 650.7만(28.8%) · 고령자가 있는 가구 749.5만(33.3%), 정의 다름", "지속", "돌봄·안전·건강, 쉬운 조작, 방문 서비스", ["C5-M-003", "C5-M-031"]),
    (4, "혼인·신혼", "1~10월 19만 9천 건(+1.8%), 8~10월 석 달 연속 감소", "둔화", "신혼 가전·가구, 신혼 주거", ["C5-M-026", "C5-M-030", "C5-M-023"]),
    (5, "이사·입주 감소", "1~11월 이동 551.5만 명(−1.3%) · 11월 주택 매매 −14.5%, 준공 −13.8%", "축소", "이사·입주 계기의 교체 수요 감소", ["C5-M-027", "C5-M-032", "C5-M-033"]),
]
rank_rows = "".join(f"""<tr><td class="num">{n}</td><td class="tgt">{E(ch)}</td><td class="num" style="text-align:left">{E(sz)}</td>
  <td><span class="own {SPEED[sp]}">{E(sp)}</span></td><td>{E(dm)}</td><td>{tags(ids)}</td></tr>""" for n, ch, sz, sp, dm, ids in RANK)

# 6. 핵심 지표 ---------------------------------------------------------
INDICATOR_NAMES = {"C5-T1": "1인 가구 비중", "C5-T2": "고령 가구 비중", "C5-T3": "출생아 수·합계출산율",
                   "C5-T4": "혼인 건수", "C5-T5": "인구이동(이사)", "C5-T6": "아파트 입주 물량",
                   "C5-T7": "가계 내구재 지출", "C5-T8": "생활 사건 연계 소비"}
metrics = sorted([r for r in recs if r["type"] == "지표"], key=lambda r: (r["indicator"], -r["importance"]))
filled = {r["indicator"] for r in metrics if r.get("verified")}
empty_ind = [f"{k} {v}" for k, v in INDICATOR_NAMES.items() if k not in filled]
METRICS_LEAD = (f"추적 지표 8개 중 {len(filled)}개의 값을 확인했다{'' if not empty_ind else '. ' + ', '.join(empty_ind) + '은 수치를 찾지 못했다'}. "
                "출생·혼인·이동·가계동향 월 값 일부는 국가데이터처 게재본(A)에서, 누계·유통·주택 통계는 공식 통계를 인용한 보도(B)에서 가져왔다. "
                "가계동향의 가정용품·가사서비스 비목과 산업통상부 온라인 아동·유아 상품군 값은 원 통계표로 확인하지 못했다.")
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

page = f"""<title>C5 가구 변화와 생활 사건 · R2 딥리서치 회차 · 2027-01-02</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&family=Noto+Serif+KR:wght@600;800&display=swap">
<style>{CSS}</style>
<main>
  <header class="narrow">
    <div class="eyebrow"><span>AI Future Customer Lab</span><span>C5 · Household &amp; Life Events</span><span>R2 딥리서치 회차 · 2027-01-02</span><span><a href="../../changes.html#C5">변경 이력</a></span></div>
    <h1>{E(TITLE)}</h1>
    <p class="question">고정 질문 v1.0 — {E(QUESTION)}</p>
  </header>
  <section class="answer-box"><h2>한 줄 답</h2>
    <p class="answer narrow">{E(ONE_LINE)} {tags(ONE_LINE_BASIS)}</p><dl class="arows">{answer_rows}</dl>
    {changes_html}</section>
  <section><h2>해석</h2><div class="narrative">{narrative_html}</div>
    <div class="tablewrap"><table><thead><tr><th>방향</th><th>대상</th><th>해석</th><th>근거</th><th>기록</th></tr></thead><tbody>{irows}</tbody></table></div></section>
  <section><h2>주요 사건 <small>최신순 · 원문 확인된 것만</small></h2><p class="lead">{E(EVENTS_LEAD)}</p><ul class="timeline">{erows}</ul></section>
  <section><h2>전망 <small>2027년 말까지, 삶의 변화는 수요를 늘릴까 줄일까</small></h2><p class="lead">{E(FORECAST_LEAD)}</p>
    <div class="scens">{scen_html}</div>
    <h3 class="subhead">세부 판정 근거</h3>
    <p class="lead muted">각 세부 전망이 적중하거나 빗나갔을 때 어느 시나리오 쪽 신호인지 표시했다. 확인 시점이 오면 확인 방법대로 판정한다.</p>
    <div class="tablewrap"><table><thead><tr><th>세부 전망</th><th>확인 시점</th><th>적중 시</th><th>빗나갈 시</th><th>상태</th><th>근거</th></tr></thead><tbody>{frows}</tbody></table></div></section>
  <section><h2>수요를 만드는 변화 순위 <small>규모 · 속도 · 수요 영역</small></h2><p class="lead">{E(RANK_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>순위</th><th>변화</th><th>규모</th><th>속도</th><th>만드는 수요</th><th>근거</th></tr></thead><tbody>{rank_rows}</tbody></table></div></section>
  <section><h2>핵심 지표 <small>추적 지표 {len(filled)}/8개 값 확보</small></h2><p class="lead">{E(METRICS_LEAD)}</p>
    <div class="tablewrap"><table><thead><tr><th>추적 지표</th><th>내용 · 출처</th><th style="text-align:right">현재값</th><th>기준 시점</th><th>기록</th></tr></thead><tbody>{mrows}</tbody></table></div></section>
  <section><h2>미확인·경고 <small>본문 판단에서 빼거나 주의해서 쓴 기록</small></h2>
    <div class="tablewrap"><table><thead><tr><th>기록</th><th>구분</th><th>진술</th><th>사유</th></tr></thead><tbody>{wrows}</tbody></table></div></section>
  <footer>
    <span>이 글은 4유형 기록 {len(recs)}건(지표 {counts['지표']} · 사건 {counts['사건']} · 해석 {counts['해석']} · 전망 {counts['전망']})에서 생성했습니다. 문장 옆 번호를 누르면 해당 기록으로 이동합니다.</span>
        <span>출처 등급 A = 1차 조사·공식 발표, B = 주요 언론·2차 보도, C = 블로그·출처 불명(원문 확인 전까지 판단에 쓰지 않음).</span>
        <span>다음 회차: 2027년 2월 첫 토요일 순환.</span>
  </footer>
</main>
"""
(ROOT / "article_r2.html").write_text(page, encoding="utf-8")
anchors = set(re.findall(r'id="(C5-[A-Z]-\d{3})"', page))
bad = sorted({i for i in re.findall(r'href="#(C5-[A-Z]-\d{3})"', page) if i not in anchors})
order = [page.index(f"<h2>{h}") for h in ("한 줄 답", "해석", "주요 사건", "전망", "수요를 만드는 변화 순위", "핵심 지표")]
print("article_r2.html 생성,", len(page), "bytes; 앵커 없는 근거 링크:", bad or "없음", "; 섹션 순서 정상:", order == sorted(order))
# ---------- 포털 신호: 판정 칩과 게이지를 판정 데이터에서 계산해 내보낸다
SIGNAL_CHIP = '1위 출생·육아'
SIGNAL_GAUGE = '가구 변화 5개 중 수요를 늘리는 변화'
SIGNAL_FRONTIER = '출생·육아'
signal = {"question": 'C5', "round": 2, "chip": SIGNAL_CHIP, "gauge": SIGNAL_GAUGE, "frontier": SIGNAL_FRONTIER,
          "on": sum(1 for r in RANK if r[3] != "축소"), "of": len(RANK)}
# 포털 띠 대신 글자
signal["kind"] = "text"
signal["text"] = f"수요를 늘리는 변화 {sum(1 for r in RANK if r[3] != '축소')}개(둔화 {sum(1 for r in RANK if r[3] == '둔화')}개) · 줄이는 변화 {sum(1 for r in RANK if r[3] == '축소')}개"
(ROOT / "signal_r2.json").write_text(json.dumps(signal, ensure_ascii=False, indent=1), encoding="utf-8")
print("signal_r2.json:", signal["chip"], f'{signal["on"]}/{signal["of"]}')
sys.exit(1 if bad or order != sorted(order) else 0)
