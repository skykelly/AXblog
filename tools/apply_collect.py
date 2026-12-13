"""하위 에이전트 조사 결과(JSON) 후보를 weekly.py로 반영. usage: python3 tools/apply_collect.py <결과.json> [--skip 1,2] [--dry] [--dedup]
형식은 tools/collect_brief.md. registry는 sources/registry.json에 합치고 queries는 질문 폴더 queries.json에 쓴다.
--dedup: 반영 전에 add 후보를 모든 질문의 기존 기록과 대조해 겹침(같은 날짜·수치·고유명사) 의심을 출력하고 멈춘다(반영 안 함).
pending_urls: 승인 대기로 열지 못한 원문은 state/pending_urls.jsonl에 쌓는다(주 1회 사람 승인 단계에서 처리)."""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
src_path = Path(sys.argv[1])
skip = set()
if "--skip" in sys.argv:
    skip = {int(i) for i in sys.argv[sys.argv.index("--skip") + 1].split(",") if i}
dry = "--dry" in sys.argv
d = json.loads(src_path.read_text())
q = d["question"].upper()
import weekly  # noqa: E402
QDIR = weekly.QDIR


def toks(t):
    import re
    nums = {x.replace(",", "") for x in re.findall(r"\d[\d,.]*\d|\d", t) if len(x) >= 2}
    words = {w for w in re.findall(r"[A-Za-z][A-Za-z0-9.-]{2,}|[가-힣]{2,}", t)}
    return nums, words


if "--dedup" in sys.argv:
    existing = list(weekly.all_recs())
    hits = 0
    for i, c in enumerate(d.get("candidates", []), 1):
        if c["action"] != "add":
            continue
        r = c["record"]; n1, w1 = toks(r["statement"])
        for qq, e in existing:
            n2, w2 = toks(e.get("statement", ""))
            num = len(n1 & n2); jac = len(w1 & w2) / max(1, len(w1 | w2))
            same_day = r.get("date") and r.get("date") == e.get("date")
            if (num >= 2 and jac >= 0.15) or jac >= 0.35 or (same_day and jac >= 0.2):
                hits += 1
                print(f"[{i}] {r['statement'][:60]}\n    ~ {qq} {e['id']} {e.get('statement','')[:60]} (수치 {num}, 단어 {jac:.2f})")
    print(f"겹침 의심 {hits}건. 확인 후 --skip으로 빼고 다시 실행한다.")
    sys.exit(0)
W = [sys.executable, str(ROOT / "tools/weekly.py")]
WHY = d.get("why") or "보완 조사에서 확인한 기록"


def run(args):
    if dry:
        print("DRY", args[2:5]); return
    r = subprocess.run(W + args, cwd=ROOT, capture_output=True, text=True)
    print((r.stdout + r.stderr).strip()[-300:])
    if r.returncode:
        print("!! 실패", args[:3])


for i, c in enumerate(d.get("candidates", []), 1):
    if i in skip:
        print("skip", i); continue
    a = c["action"]
    if a == "add":
        run(["add", q, json.dumps(c["record"], ensure_ascii=False), "--why", WHY])
    elif a == "revise":
        args = ["revise", q, c["id"], c["kind"], c["why"], json.dumps(c.get("set", {}), ensure_ascii=False)]
        for s in c.get("src", []): args += ["--src", json.dumps(s, ensure_ascii=False)]
        keep = set(c.get("set", {}).get("check_flags") or [])
        for f in c.get("flag", []):
            if f not in keep:  # set.check_flags에 이미 있는 문구는 다시 붙이지 않는다
                args += ["--flag", f]
        run(args)
    elif a == "judge":
        args = ["judge", q, c["id"], c["verdict"], c["result"]]
        for s in c.get("src", []): args += ["--src", json.dumps(s, ensure_ascii=False)]
        run(args)
    elif a == "check":
        args = ["revise", q, c["id"], "전망 점검", c["why"], "{}"]
        for s in c.get("src", []): args += ["--src", json.dumps(s, ensure_ascii=False)]
        run(args)

if not dry and d.get("pending_urls"):
    pp = ROOT / "state/pending_urls.jsonl"
    seen = {json.loads(l)["url"] for l in pp.read_text().splitlines() if l.strip()} if pp.exists() else set()
    with pp.open("a") as f:
        for u in d["pending_urls"]:
            if u.get("url") and u["url"] not in seen:
                f.write(json.dumps({"q": q, "added": weekly.TODAY, "status": "대기", **u}, ensure_ascii=False) + "\n"); seen.add(u["url"])
    print("pending_urls", len(d["pending_urls"]))

if not dry:
    reg_p = ROOT / "sources/registry.json"
    reg = json.loads(reg_p.read_text()) if reg_p.exists() else []
    by = {e["id"]: e for e in reg}
    for e in d.get("registry", []):
        if e["id"] in by:
            old = by[e["id"]]
            old["questions"] = sorted(set(old.get("questions", [])) | set(e.get("questions", [])))
            old["indicators"] = sorted(set(old.get("indicators", [])) | set(e.get("indicators", [])))
        else:
            reg.append(e); by[e["id"]] = e
    reg_p.parent.mkdir(exist_ok=True)
    reg_p.write_text(json.dumps(reg, ensure_ascii=False, indent=1) + "\n")
    if d.get("queries"): (QDIR[q] / "queries.json").write_text(json.dumps(d["queries"], ensure_ascii=False, indent=1) + "\n")
    print("registry", len(reg), "queries ok")
