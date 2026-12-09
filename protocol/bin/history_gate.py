#!/usr/bin/env python3
"""历史改写闸：确认 hub 分支的已有提交没有被顶掉。

为什么需要它：2026-12-09 审计方为"对齐镜像"对 inbox/520 执行 --force，
把施工方刚推的交付单 3bda1db 顶出历史，施工方无从察觉。
施工方对 hub 只有镜像读权，一次 force 即可静默删除其唯一交付。
本闸把"历史只能追加"变成可机检事实。

用法：
  python3 protocol/bin/history_gate.py --repo <hub> --baseline audit/HUB-BASELINE.json
  python3 protocol/bin/history_gate.py --repo <hub> --baseline audit/HUB-BASELINE.json --update
判据（每个 ref 一条）：
  A 基线 commit 仍是远端 HEAD 的祖先  → OK
  B 不是祖先                          → HISTORY_REWRITTEN（历史被改写，施工方提交被顶掉）
  C 基线对象在库里找不到               → OBJECT_GONE（更严重：历史已被彻底移除）
出口：0 全绿 / 1 有红 / 2 参数错
基线更新：只允许在"确认无 rewrite"后执行 --update，生成新的 sha 快照。
"""
import argparse, json, os, subprocess, sys

def git(repo, *args):
    p = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout.strip(), p.stderr.strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--baseline", required=True)
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--remote", default="origin")
    a = ap.parse_args()

    if not os.path.isfile(a.baseline):
        print(f"ERR 基线文件不存在：{a.baseline}（首次运行请先 --update 建档）")
        return 2
    data = json.load(open(a.baseline, encoding="utf-8"))
    refs = data.get("refs", {})
    reds, oks = [], []

    for ref, base in sorted(refs.items()):
        rc, out, _ = git(a.repo, "rev-parse", f"{a.remote}/{ref}" if not ref.startswith(a.remote) else ref)
        if rc != 0:
            reds.append(("REF_MISSING", ref, f"远端分支读不到：{ref}"))
            continue
        head = out
        rc_e, _, _ = git(a.repo, "cat-file", "-e", f"{base}^{{commit}}")
        if rc_e != 0:
            reds.append(("OBJECT_GONE", ref, f"基线 {base[:8]} 在库中已不存在"))
            continue
        rc_a, _, _ = git(a.repo, "merge-base", "--is-ancestor", base, head)
        if rc_a == 0:
            oks.append((ref, base[:8], head[:8]))
        else:
            reds.append(("HISTORY_REWRITTEN", ref,
                         f"基线 {base[:8]} 已不在 {ref} 的祖先链（现 HEAD {head[:8]}）：该分支被 force/改写，期间提交可能被静默删除"))

    for ref, b, h in oks:
        print(f"  ✓ {ref} 基线 {b} 仍在 HEAD {h} 的祖先链")
    for code, ref, msg in reds:
        print(f"  ✗ [{code}] {ref}：{msg}")

    print(f"结果：{len(oks)} ✓ ｜ {len(reds)} ✗")
    if a.update:
        new = {"refs": {}}
        for ref in refs:
            rc, head, _ = git(a.repo, "rev-parse", f"{a.remote}/{ref}")
            if rc == 0:
                new["refs"][ref] = head
        json.dump(new, open(a.baseline, "w", encoding="utf-8"), ensure_ascii=False, indent=2, sort_keys=True)
        print(f"基线已更新：{a.baseline}（{len(new['refs'])} 个分支）")
        return 0
    return 1 if reds else 0

if __name__ == "__main__":
    sys.exit(main())
