#!/usr/bin/env python3
"""subagent_gate.py — D-31.5/D-31.7 机检

读 <repo>/docs/交付/PROGRESS.json 的 subagent 项，判：
  NO_PATH      派单缺 artifact_path
  NO_ARTIFACT  status=done 但产物不存在或 size=0
  TOO_MANY     同时在场（status in running/pending）超过 3

退出码：0 全绿 / 1 有红 / 2 输入不可用
"""
import argparse
import json
import os
import sys

LIMIT = 3


def load(repo):
    p = os.path.join(repo, "docs", "交付", "PROGRESS.json")
    if not os.path.exists(p):
        return None, p
    with open(p, encoding="utf-8") as f:
        return json.load(f), p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    data, path = load(a.repo)
    if data is None:
        print("NO_PROGRESS %s" % path)
        return 2

    subs = data.get("subagent") or []
    if isinstance(subs, dict):
        subs = [dict(v, id=k) for k, v in subs.items()]

    reds = []
    active = 0
    for s in subs:
        sid = s.get("id", "?")
        status = str(s.get("status", "")).lower()
        if status in ("running", "pending", "in_progress"):
            active += 1
        ap_ = s.get("artifact_path", "")
        if not ap_:
            reds.append(("NO_PATH", sid))
            continue
        if status == "done":
            if not os.path.exists(ap_) or os.path.getsize(ap_) == 0:
                reds.append(("NO_ARTIFACT", sid))

    if active > LIMIT:
        reds.append(("TOO_MANY", "active=%d>%d" % (active, LIMIT)))

    if a.json:
        print(json.dumps({"subagents": len(subs), "active": active,
                          "reds": [{"label": l, "id": i} for l, i in reds]},
                         ensure_ascii=False))
    else:
        print("GATE subagents=%d active=%d red=%d" % (len(subs), active, len(reds)))
        for l, i in reds:
            print("  %-12s %s" % (l, i))
        print("D-31 %s" % ("PASS" if not reds else "FAIL"))
    return 0 if not reds else 1


if __name__ == "__main__":
    sys.exit(main())
