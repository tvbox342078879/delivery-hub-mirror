#!/usr/bin/env python3
"""board.py — 施工看板机检生成

用法：
  python3 protocol/bin/board.py --hub <delivery-hub 仓> --520 <520pro 仓> \
      --ian <zhiyuan-app 仓> --out audit/BOARD.md [--push]

数据全部从仓里取（D-27：记忆不构成证据）。不看聊天。
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess

NOW = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
STALL_MIN = 600 / 60.0
FROZEN_HOURS = 2  # 有暂停令未解的视为冻结


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def ref_sha(repo, ref):
    rc, out, _ = git(repo, "rev-parse", "--short", ref)
    return out if rc == 0 else "?"


def ref_time(repo, ref):
    rc, out, _ = git(repo, "log", "-1", "--format=%ct", ref)
    if rc != 0 or not out:
        return None
    return dt.datetime.fromtimestamp(int(out), tz=dt.timezone(dt.timedelta(hours=8)))


def files(repo, ref, path):
    rc, out, _ = git(repo, "-c", "core.quotepath=false", "ls-tree", "--name-only", ref, path)
    return [l for l in out.splitlines() if l.strip()] if rc == 0 else []


def show(repo, ref, path):
    rc, out, _ = git(repo, "show", "%s:%s" % (ref, path))
    return out if rc == 0 else ""


def frontmatter(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    d = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            d[k.strip()] = v.strip()
    return d


def age(ts_iso=None, ts_ct=None):
    t = None
    if ts_ct:
        t = ts_ct
    elif ts_iso:
        try:
            t = dt.datetime.fromisoformat(ts_iso)
        except ValueError:
            return "?"
    if not t:
        return "?"
    if t.tzinfo is None:
        t = t.replace(tzinfo=dt.timezone(dt.timedelta(hours=8)))
    mins = int((NOW - t).total_seconds() // 60)
    if mins < 60:
        return "%d分前" % mins
    if mins < 1440:
        return "%d时%d分前" % (mins // 60, mins % 60)
    return "%d天前" % (mins // 1440)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hub", required=True)
    ap.add_argument("--520", dest="p520", required=True)
    ap.add_argument("--ian", required=True)
    ap.add_argument("--out", default="audit/BOARD.md")
    a = ap.parse_args()

    L = []
    w = L.append

    audit_files = files(a.hub, "origin/audit", "audit/")
    dec = [f for f in audit_files if os.path.basename(f).startswith("DEC-")]
    rvs = [f for f in audit_files if os.path.basename(f).startswith("RV-")]
    issues = show(a.hub, "origin/audit", "audit/ISSUES.md")
    rvmap = {}
    for f in rvs:
        body = show(a.hub, "origin/audit", f)
        dv = re.search(r"DLV-(?:520|iAn)-\d{8}-\d{3}", body)
        vd = re.search(r"判定：\*\*(.+?)\*\*", body)
        if dv and vd and dv.group(0) not in rvmap:
            rvmap[dv.group(0)] = re.sub(r"[（(].*?[）)].*", "", vd.group(1))

    rules_head = show(a.hub, "origin/main", "protocol/DELIVERY-RULES.md")[:200]
    rv_version = ""
    m = re.search(r"rules_version: (v[0-9.]+)", rules_head)
    if m:
        rv_version = m.group(1)

    w("# 施工看板")
    w("")
    w("生成时间：%s ｜ 数据源：仓库 ref（不含聊天） ｜ 规则：%s" %
      (NOW.strftime("%Y-%m-%d %H:%M"), rv_version or "?"))
    w("")

    # 一 全局灯
    w("## 一 全局灯")
    w("")
    w("| 角色 | 项目 | 分支@sha | 最后一笔 | 心跳 | 状态 | 在做/在做啥 |")
    w("|---|---|---|---|---|---|---|")

    def prog_heartbeat(repo, ref):
        t = show(repo, ref, "docs/交付/PROGRESS.json")
        if not t:
            return None, None
        try:
            j = json.loads(t)
        except json.JSONDecodeError:
            return None, None
        return j.get("updated_at"), j.get("next")

    # 520
    s520 = ref_sha(a.p520, "origin/main")
    t520 = ref_time(a.p520, "origin/main")
    h520, n520 = prog_heartbeat(a.p520, "origin/main")
    w("| 520 | 520pro | `%s` | %s | %s | FROZEN | %s |" %
      (s520, age(ts_ct=t520), age(ts_iso=h520) if h520 else "无", (n520 or "—")[:40]))

    # iAn
    ian_ref = "origin/feat/iAn-lyrics-multisrc"
    sian = ref_sha(a.ian, ian_ref)
    tian = ref_time(a.ian, ian_ref)
    hian, nian = prog_heartbeat(a.ian, ian_ref)
    st = "ACTIVE" if tian and (NOW - tian).total_seconds() < 7200 else "IDLE"
    w("| iAn | zhiyuan-app | `%s` | %s | %s | %s | %s |" %
      (sian, age(ts_ct=tian), age(ts_iso=hian) if hian else "无", st, (nian or "—")[:40]))

    # 审计方
    sa = ref_sha(a.hub, "origin/audit")
    ta = ref_time(a.hub, "origin/audit")
    w("| 审计方 | delivery-hub | `%s` | %s | — | ACTIVE | 取证与判定 |" % (sa, age(ts_ct=ta)))
    w("")

    # 二 在办派活
    w("## 二 在办派活（DEC）")
    w("")
    w("| 令 | 对象 | 内容 | 时间 |")
    w("|---|---|---|---|")
    decs = sorted(dec, key=lambda f: os.path.basename(f))
    for f in decs[-8:]:
        base = os.path.basename(f).replace(".md", "")
        parts = base.split("-", 3)
        proj = parts[1] if len(parts) > 1 else "?"
        title = parts[3] if len(parts) > 3 else base
        rc, ct, _ = git(a.hub, "log", "-1", "--format=%ct", "origin/audit", "--", f)
        tt = dt.datetime.fromtimestamp(int(ct), tz=dt.timezone(dt.timedelta(hours=8))).strftime("%m-%d %H:%M") if ct else "?"
        w("| `%s` | %s | %s | %s |" % (base[:44], proj, title.replace(parts[2] + "-", ""), tt))
    w("")

    # 三 交付判定
    w("## 三 最近交付与判定")
    w("")
    w("| 单 | 提交 | 自报 | 审计判定 |")
    w("|---|---|---|---|")
    for proj, repo, ref in (("520", a.hub, "origin/inbox/520"), ("iAn", a.hub, "origin/inbox/iAn")):
        dl = sorted([f for f in files(repo, ref, "inbox/%s/" % proj)
                     if os.path.basename(f).startswith("DLV-")])[-4:]
        for f in dl:
            fm = frontmatter(show(repo, ref, f))
            if not fm:
                continue
            name = fm.get("dlv_id", os.path.basename(f).replace(".md", ""))
            verdict = fm.get("verdict", "?")
            sha = fm.get("commit", "?")[:9]
            w("| %s | `%s` | %s | %s |" % (name, sha, verdict, rvmap.get(name, "—")))
    w("")

    # 四 未闭合
    w("## 四 未闭合红")
    w("")
    rows = [l for l in issues.splitlines() if l.startswith("| P-")]
    open_rows = [r for r in rows if ("OPEN" in r or "RED" in r) and "FIXED" not in r]
    w("共 %d 条 OPEN（台账 `audit/ISSUES.md`）" % len(open_rows))
    w("")
    w("| 编号 | 归属 | 摘要 |")
    w("|---|---|---|")
    for r in open_rows:
        c = [x.strip() for x in r.strip("|").split("|")]
        if len(c) >= 4:
            w("| %s | %s | %s |" % (c[0], c[1], (c[2][:70] + "…") if len(c[2]) > 70 else c[2]))
    w("")

    # 五 仓库对齐
    w("## 五 仓库对齐")
    w("")
    w("| 仓 | 分支 | sha |")
    w("|---|---|---|")
    for repo_name, repo, refs in (
        ("delivery-hub", a.hub, ["origin/main", "origin/audit", "origin/inbox/520", "origin/inbox/iAn"]),
        ("520pro", a.p520, ["origin/main"]),
        ("zhiyuan-app", a.ian, ["origin/main", "origin/feat/iAn-lyrics-multisrc"]),
    ):
        for ref in refs:
            w("| %s | `%s` | `%s` |" % (repo_name, ref.replace("origin/", ""), ref_sha(repo, ref)))
    w("")

    text = "\n".join(L)
    out = os.path.join(a.hub, a.out) if not os.path.isabs(a.out) else a.out
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(text + "\n")
    print("BOARD %s  lines=%d  open=%d" % (out, len(L), len(open_rows)))


if __name__ == "__main__":
    main()
