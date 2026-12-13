"""주간 조사(캐치업 포함) 반영 도구. 기록은 질문별 patches.jsonl에 한 줄씩 쌓고 build_records.py로 바로 검증한다.
검증이 실패하면 방금 쓴 줄을 되돌린다. records_base·build 스크립트 본문은 고치지 않는다.

  python3 tools/weekly.py due [--days 30]                 # 마감이 지났거나 N일 안인 진행 중 전망
  python3 tools/weekly.py flags [질문] [--min 2]           # check_flags가 남은 기록(중요도순)
  python3 tools/weekly.py last [질문]                      # 질문별 최신 사건 날짜(중복 확인용)
  python3 tools/weekly.py add <질문> '<기록 JSON>'          # ID 자동(질문-E/M/I/F-다음 번호)
  python3 tools/weekly.py revise <질문> <ID> <종류> '<이유>' '<set JSON>' [--src '<출처 JSON>'] [--flag '<문구>']
  python3 tools/weekly.py judge <질문> <전망 ID> <맞음|틀림|판정 불가> '<결과 문장>' [--src '<출처 JSON>']
  python3 tools/weekly.py render <질문>...                 # build_records.py → render_article.py
  python3 tools/weekly.py calendar [--cat C | --q C1] [--days 7]   # 레지스트리에서 이번에 확인할 출처
  python3 tools/weekly.py source-done <출처 id> [--next YYYY-MM-DD] [--record <기록 ID>]... [--note '..']
  python3 tools/weekly.py queries <질문>                   # 질문별 고정 검색어(queries.json)
  python3 tools/weekly.py health [--cat C]                 # 질문별 마지막 신규 지표·사건, 카테고리별 마지막 실행
  python3 tools/weekly.py run-log --cat C --checked N --searches N --opened N --added N --skipped N --flags N [--note '..']

출처 레지스트리: sources/registry.json(목록). 항목 {id, questions, indicators, name, publisher, url, grade, lang,
  cadence(weekly|monthly|quarterly|annual|event), next_release(YYYY-MM-DD|null), last_checked, last_record[], how(fetch|search), query, note}
next_release는 발표 기관의 예고를 열어 확인한 날짜만 넣는다. 모르면 null로 두고 cadence 기준으로 다시 확인한다.

기록 JSON 필수: 사건 {type:"사건", date, actor, statement, importance, sources:[{url,publisher,date,grade}], verified}
               지표 {type:"지표", indicator, statement, value, unit, as_of, region, importance, sources, verified}
원문을 직접 열지 못했으면 verified false와 check_flags에 사유를 단다. C등급 단독은 verified true로 쓰지 않는다.
"""
import argparse, datetime, json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "lib"))
from records import KIND_ORDER  # noqa: E402

CAT = json.loads((ROOT / "site" / "catalog.json").read_text(encoding="utf-8"))
QDIR = {q["no"]: ROOT / c["id"] / q["id"] for c in CAT["categories"] for q in c.get("questions", [])}
KST = datetime.timezone(datetime.timedelta(hours=9))


def kst_today():
    return datetime.datetime.now(KST).date()


TODAY = kst_today().isoformat()  # 변경 이력(diff_day.py)과 같은 서울 날짜
LETTER = {"사건": "E", "지표": "M", "해석": "I", "전망": "F"}
REG = ROOT / "sources" / "registry.json"
RUNS = ROOT / "state" / "runs.jsonl"
RECHECK = {"weekly": 7, "monthly": 14, "quarterly": 30, "annual": 60, "event": 7}  # next_release 없을 때 재확인 간격(일)
BASELINE = "2026-10-09"  # R1 기준일
STALE_DAYS, RUN_GAP = 21, 8
VERDICTS = ("맞음", "틀림", "판정 불가")


def recs(q):
    p = QDIR[q] / "records.jsonl"
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def all_recs():
    for q in QDIR:
        for r in recs(q):
            yield q, r


def build(q):
    r = subprocess.run([sys.executable, "build_records.py"], cwd=QDIR[q], capture_output=True, text=True)
    return r.returncode == 0, (r.stdout + r.stderr).strip().splitlines()[-3:]


def write_patch(q, patch):
    path = QDIR[q] / "patches.jsonl"
    old = path.read_text(encoding="utf-8") if path.exists() else ""
    path.write_text(old + ("" if not old or old.endswith("\n") else "\n") + json.dumps(patch, ensure_ascii=False) + "\n", encoding="utf-8")
    ok, tail = build(q)
    if not ok:
        path.write_text(old, encoding="utf-8")
        build(q)
        sys.exit("검증 실패, 되돌림:\n  " + "\n  ".join(tail))
    print("반영:", q, patch.get("id") or patch["record"]["id"], "|", tail[-1] if tail else "")


def load_reg():
    return json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else []


def save_reg(reg):
    REG.parent.mkdir(exist_ok=True)
    REG.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def days_since(d):
    return (kst_today() - datetime.date.fromisoformat(d[:10])).days


def next_id(q, typ):
    pre = f"{q}-{LETTER[typ]}-"
    nums = [int(r["id"][len(pre):]) for r in recs(q) if r["id"].startswith(pre) and r["id"][len(pre):].isdigit()]
    nums = [n for n in nums if n < 100] or [0]  # 시나리오(F-101 등)는 제외
    return f"{pre}{max(nums) + 1:03d}"


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("due"); d.add_argument("--days", type=int, default=30)
    f = sub.add_parser("flags"); f.add_argument("q", nargs="?"); f.add_argument("--min", type=int, default=2)
    l = sub.add_parser("last"); l.add_argument("q", nargs="?")
    a = sub.add_parser("add"); a.add_argument("q"); a.add_argument("record"); a.add_argument("--on", default=TODAY); a.add_argument("--why", default="")
    v = sub.add_parser("revise"); v.add_argument("q"); v.add_argument("id"); v.add_argument("kind"); v.add_argument("why"); v.add_argument("set")
    v.add_argument("--src", action="append", default=[]); v.add_argument("--flag", action="append", default=[]); v.add_argument("--on", default=TODAY)
    j = sub.add_parser("judge"); j.add_argument("q"); j.add_argument("id"); j.add_argument("verdict"); j.add_argument("result")
    j.add_argument("--src", action="append", default=[]); j.add_argument("--on", default=TODAY)
    r = sub.add_parser("render"); r.add_argument("qs", nargs="+")
    c = sub.add_parser("calendar"); c.add_argument("--cat"); c.add_argument("--q"); c.add_argument("--days", type=int, default=7)
    sd = sub.add_parser("source-done"); sd.add_argument("sid"); sd.add_argument("--next"); sd.add_argument("--record", action="append", default=[]); sd.add_argument("--note")
    qq = sub.add_parser("queries"); qq.add_argument("q")
    h = sub.add_parser("health"); h.add_argument("--cat")
    rl = sub.add_parser("run-log"); rl.add_argument("--cat", required=True); rl.add_argument("--note", default="")
    for k in ("checked", "searches", "opened", "added", "skipped", "flags"):
        rl.add_argument("--" + k, type=int, default=0)
    x = ap.parse_args()

    if x.cmd == "due":
        lim = (kst_today() + datetime.timedelta(days=x.days)).isoformat()
        for q, r in all_recs():
            if r["type"] == "전망" and r.get("forecast_status", "진행 중") == "진행 중" and r.get("due") and r["due"] <= lim:
                tag = "마감 지남" if r["due"] < TODAY else "임박"
                print(f"{r['id']}\t{r['due']}\t{tag}\t{r.get('scenario', '')}\t{r['statement']}\n\t확인 방법: {r.get('method', '')}")
    elif x.cmd == "flags":
        rows = [(r.get("importance", 0), q, r) for q, r in all_recs()
                if (not x.q or q == x.q) and r.get("check_flags") and r.get("importance", 0) >= x.min and r.get("status", "유효") == "유효"]
        for imp, q, r in sorted(rows, key=lambda t: -t[0]):
            print(f"{r['id']}\t중요도 {imp}\t{'; '.join(r['check_flags'])}\n\t{r['statement'][:140]}")
    elif x.cmd == "last":
        for q in QDIR:
            if x.q and q != x.q: continue
            ds = sorted(r["date"] for r in recs(q) if r["type"] == "사건" and r.get("date"))
            print(q, ds[-1] if ds else "-", f"사건 {len(ds)}건")
    elif x.cmd == "add":
        rec = json.loads(x.record)
        rec.setdefault("id", next_id(x.q, rec["type"]))
        rec.setdefault("importance", 2)
        rec.setdefault("first_seen", "W" + x.on); rec.setdefault("last_seen", "W" + x.on)
        patch = {"op": "add", "on": x.on, "intake": "weekly", "origin": "weekly", "record": rec}
        if x.why: patch["record"]["added_why"] = x.why
        write_patch(x.q, patch)
    elif x.cmd == "revise":
        if x.kind not in KIND_ORDER: sys.exit(f"변경 종류는 {KIND_ORDER} 중 하나")
        patch = {"op": "revise", "id": x.id, "kind": x.kind, "why": x.why, "on": x.on, "intake": "weekly", "origin": "weekly", "set": json.loads(x.set)}
        if x.src: patch["add_sources"] = [json.loads(s) for s in x.src]
        if x.flag: patch["add_flags"] = x.flag
        write_patch(x.q, patch)
    elif x.cmd == "judge":
        if x.verdict not in VERDICTS: sys.exit(f"판정은 {VERDICTS} 중 하나")
        patch = {"op": "revise", "id": x.id, "kind": "판정", "why": x.result, "on": x.on, "intake": "weekly", "origin": "weekly",
                 "set": {"forecast_status": x.verdict, "result": x.result, "judged_on": x.on}}
        if x.src: patch["add_sources"] = [json.loads(s) for s in x.src]
        write_patch(x.q, patch)
    elif x.cmd == "render":
        for q in x.qs:
            ok, tail = build(q)
            if not ok: sys.exit(f"{q} 검증 실패: {tail}")
            rr = subprocess.run([sys.executable, "render_article.py"], cwd=QDIR[q], capture_output=True, text=True)
            print(q, "render", "OK" if rr.returncode == 0 else "실패", (rr.stdout + rr.stderr).strip().splitlines()[-1:])
            if rr.returncode: sys.exit(1)

    elif x.cmd == "calendar":
        lim = (kst_today() + datetime.timedelta(days=x.days)).isoformat()
        for e in load_reg():
            qs = e.get("questions", [])
            if x.q and x.q not in qs: continue
            if x.cat and not any(q.startswith(x.cat.upper()) for q in qs): continue
            nr, lc = e.get("next_release"), e.get("last_checked")
            if nr and lc and lc >= nr:
                nr = None  # 이미 확인한 발표: 다음 발표일이 비었으면 cadence로
            if nr:
                due, why = nr <= lim, ("발표일 지남 " if nr < TODAY else "발표 예정 ") + nr
            else:
                gap = days_since(lc) if lc else 999
                due, why = gap >= RECHECK.get(e.get("cadence"), 7), f"마지막 확인 {lc or '없음'}"
            if due:
                print(f"{e['id']}\t{'/'.join(qs)}\t{e.get('grade', '?')}\t{e.get('cadence', '?')}\t{why}\n\t{e.get('name')} | {e.get('url', '')}\n\t{e.get('query') or ''} {e.get('note') or ''}".rstrip())
    elif x.cmd == "source-done":
        reg = load_reg()
        e = next((e for e in reg if e["id"] == x.sid), None)
        if not e: sys.exit(f"레지스트리에 없는 출처: {x.sid}")
        e["last_checked"] = TODAY
        if x.next: e["next_release"] = x.next
        if x.record: e["last_record"] = list(dict.fromkeys(list(e.get("last_record", [])) + x.record))[-5:]
        if x.note: e["note"] = x.note
        save_reg(reg); print("확인 기록:", x.sid, e.get("next_release"))
    elif x.cmd == "queries":
        p = QDIR[x.q] / "queries.json"
        print(p.read_text(encoding="utf-8") if p.exists() else f"{x.q}: queries.json 없음")
    elif x.cmd == "health":
        runs = [json.loads(l) for l in RUNS.read_text(encoding="utf-8").splitlines() if l.strip()] if RUNS.exists() else []
        cats = sorted({q[0] for q in QDIR})
        for cat in cats:
            if x.cat and cat != x.cat.upper(): continue
            last_run = max((r["date"] for r in runs if r["cat"] == cat), default=None)
            tag = "실행 누락" if not last_run or days_since(last_run) > RUN_GAP else "정상"
            print(f"[{cat}] 마지막 실행 {last_run or '없음'} ({tag})")
            for q in QDIR:
                if q[0] != cat: continue
                ds = [r.get("added_on") or BASELINE for r in recs(q) if r["type"] in ("지표", "사건")]
                last = max(ds) if ds else BASELINE
                n = days_since(last)
                print(f"  {q}\t마지막 신규 {last}\t{n}일\t{'노후' if n > STALE_DAYS else ''}")
    elif x.cmd == "run-log":
        RUNS.parent.mkdir(exist_ok=True)
        row = {"date": TODAY, "cat": x.cat.upper(), **{k: getattr(x, k) for k in ("checked", "searches", "opened", "added", "skipped", "flags")}, "note": x.note}
        with RUNS.open("a", encoding="utf-8") as fh: fh.write(json.dumps(row, ensure_ascii=False) + "\n")
        print("실행 기록:", row)


if __name__ == "__main__":
    main()
