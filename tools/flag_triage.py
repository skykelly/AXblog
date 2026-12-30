"""'확인 필요'(check_flags)를 유형별로 나눠 해소 작업 목록을 만든다.

  python3 tools/flag_triage.py C1 [--json /tmp/collect/C1_triage.json]
  python3 tools/flag_triage.py C --summary

유형
  미해결   이미 '미해결: ... (날짜 확인)'으로 정리된 것. 다시 찾지 않는다(사유가 '날짜 지나면' 류면 예외 없이 사람 승인 단계에서 본다).
  미래 일정 원문 확인이 아니라 날짜가 와야 확인되는 것(예정·발표 예정·검토 예정 + 오늘 이후 날짜). 그 날짜 전에는 건너뛴다.
  원문 미확인 기록에 이미 출처 URL이 있고 원문만 열면 되는 것. 제목으로 1회 검색해 나오면 열고, 아니면 pending.py 큐로.
  정의 차이 값의 정의·기준이 달라 다른 자료가 필요한 것. 검색 1~2회.
  규모 미확인 증가율만 있고 규모·비중이 없는 것. 검색 1~2회.
  교차 확인 단일·C등급 출처라 다른 A/B 출처가 필요한 것. 검색 1~2회.
  주의 메모 인과 아님·비교 금지·대표성 같은 영구 주의 문구. 해소 대상이 아니라 그대로 둔다(작업 목록에서 뺀다).
  기타      위에 들지 않는 메모성 문구. 기록 문장과 함께 읽고 해소 여부만 판단한다.
"""
import argparse, json, re, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import weekly  # noqa: E402

TODAY = weekly.TODAY
RULES = [
    ("미해결", r"^미해결"),
    ("원문 미확인", r"원문|미열람|열지 못|직접 (확인|열람)|접근|차단|보도 기준|경유|2차 (보도|인용|정리)|미확인.*출처"),
    ("정의 차이", r"정의|기준이 다|기준 차이|엇갈|상충|다른 (값|수치)|비교하지|출처마다"),
    ("규모 미확인", r"규모"),
    ("교차 확인", r"단일 출처|단독 보도|C등급|등급 C|에만 있|한 곳|확인 필요"),
    ("주의 메모", r"인과|비교 금지|혼용|계산하지|대표성|자사 집계|자체 (측정|발표|집계)|회사 (측|발언|주장)|주장|표본|추정치|하한|참고|의향|예측치|실적이 아님|이 아님|과 다름|와 다름|분모|구분해 인용|기준선 용도"),
]
FUTURE_WORD = r"예정|발표 예상|검토 예정|이후 확인|결과 확인|지켜|나오면"


def dates_in(t):
    out = []
    for y, m, d in re.findall(r"(20\d\d)-(\d\d)-(\d\d)", t):
        out.append(f"{y}-{m}-{d}")
    for m, d in re.findall(r"(?<![\d-])(\d{1,2})-(\d{1,2})(?![\d-])", t):
        if 1 <= int(m) <= 12 and 1 <= int(d) <= 31:
            out.append(f"{TODAY[:4]}-{int(m):02d}-{int(d):02d}")
    for m, d in re.findall(r"(?<!\d)(\d{1,2})월 (\d{1,2})일", t):
        out.append(f"{TODAY[:4]}-{int(m):02d}-{int(d):02d}")
    return out


def kind(flag):
    if re.search(FUTURE_WORD, flag):
        fut = [d for d in dates_in(flag) if d > TODAY]
        if fut:
            return "미래 일정", min(fut)
    for k, pat in RULES:
        if re.search(pat, flag):
            return k, None
    return "기타", None


def triage(q):
    rows = []
    for r in weekly.recs(q):
        for f in r.get("check_flags") or []:
            k, until = kind(f)
            rows.append({"id": r["id"], "importance": r.get("importance"), "type": r.get("type"), "flag": f, "kind": k,
                         "until": until, "statement": r.get("statement", "")[:160],
                         "urls": [s.get("url") for s in r.get("sources") or [] if s.get("url")][:4]})
    rows.sort(key=lambda x: (-(x["importance"] or 0), x["id"]))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("q"); ap.add_argument("--json"); ap.add_argument("--summary", action="store_true")
    a = ap.parse_args()
    qs = [x for x in weekly.QDIR if x.startswith(a.q.upper())] if len(a.q) == 1 else [a.q.upper()]
    allrows = {q: triage(q) for q in qs}
    for q, rows in allrows.items():
        c = {}
        for x in rows:
            c[x["kind"]] = c.get(x["kind"], 0) + 1
        print(q, len(rows), c)
        if not a.summary:
            for x in rows:
                print(f"  {x['id']} [{x['kind']}{' ~'+x['until'] if x['until'] else ''}] {x['flag'][:90]}")
    if a.json:
        out = allrows if len(qs) > 1 else allrows[qs[0]]
        Path(a.json).write_text(json.dumps(out, ensure_ascii=False, indent=1))
        print("저장:", a.json)


if __name__ == "__main__":
    main()
