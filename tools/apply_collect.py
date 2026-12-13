"""하위 에이전트 조사 결과(JSON) 후보를 weekly.py로 반영. usage: python3 tools/apply_collect.py <결과.json> [--skip 1,2] [--dry]
형식은 tools/collect_brief.md. registry는 sources/registry.json에 합치고 queries는 질문 폴더 queries.json에 쓴다."""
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
        for f in c.get("flag", []): args += ["--flag", f]
        run(args)
    elif a == "judge":
        args = ["judge", q, c["id"], c["verdict"], c["result"]]
        for s in c.get("src", []): args += ["--src", json.dumps(s, ensure_ascii=False)]
        run(args)
    elif a == "check":
        args = ["revise", q, c["id"], "전망 점검", c["why"], "{}"]
        for s in c.get("src", []): args += ["--src", json.dumps(s, ensure_ascii=False)]
        run(args)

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
