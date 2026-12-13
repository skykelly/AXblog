"""주간 조사(캐치업 포함) 반영 도구. 기록은 질문별 patches.jsonl에 한 줄씩 쌓고 build_records.py로 바로 검증한다.
검증이 실패하면 방금 쓴 줄을 되돌린다. records_base·build 스크립트 본문은 고치지 않는다.

  python3 tools/weekly.py due [--days 30]                 # 마감이 지났거나 N일 안인 진행 중 전망
  python3 tools/weekly.py flags [질문] [--min 2]           # check_flags가 남은 기록(중요도순)
  python3 tools/weekly.py last [질문]                      # 질문별 최신 사건 날짜(중복 확인용)
  python3 tools/weekly.py add <질문> '<기록 JSON>'          # ID 자동(질문-E/M/I/F-다음 번호)
  python3 tools/weekly.py revise <질문> <ID> <종류> '<이유>' '<set JSON>' [--src '<출처 JSON>'] [--flag '<문구>']
  python3 tools/weekly.py judge <질문> <전망 ID> <맞음|틀림|판정 불가> '<결과 문장>' [--src '<출처 JSON>']
  python3 tools/weekly.py render <질문>...                 # build_records.py → render_article.py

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
TODAY = datetime.date.today().isoformat()
LETTER = {"사건": "E", "지표": "M", "해석": "I", "전망": "F"}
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
    x = ap.parse_args()

    if x.cmd == "due":
        lim = (datetime.date.today() + datetime.timedelta(days=x.days)).isoformat()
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


if __name__ == "__main__":
    main()
