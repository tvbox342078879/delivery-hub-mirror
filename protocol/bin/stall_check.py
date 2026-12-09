#!/usr/bin/env python3
"""卡死观测闸：判断施工方是"还在动"还是"卡住了"。

为什么需要它：2026-12-09 520 会话不可插话（单 worker 运行中），
用户与审计方都只能从对话界面猜它是否还活着。业内的根因是一致的：
①循环检测失效（同动作反复） ②阻塞型工具无超时（网络永远等）
③上下文组装震荡 ④限流/插件崩溃 ⑤缺终止条件 ⑥单 worker 不可插话。
其中"不可插话"是产品层，改不了；但"是否还活着"可以变成仓库里的事实。

本闸只回答一个问题：最近一次可见进展距今多久。
可见进展 = max(PROGRESS 文件里最新 ts, git 最后提交时间)。
出口：0 有进展 / 1 STALL（超时无进展）/ 2 参数错或心跳文件缺失

用法：
  python3 protocol/bin/stall_check.py --repo <施工仓> [--max-idle 600]
"""
import argparse, json, os, re, subprocess, sys, time, datetime

ISO = re.compile(r"(\d{4}-\d{2}-\d{2)[T ](\d{2}:\d{2}(?::\d{2})?)")

def collect_ts(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, str):
                m = ISO.search(v)
                if m and ("ts" in k.lower() or "time" in k.lower() or "at" in k.lower() or "date" in k.lower()):
                    out.append(v)
            else:
                collect_ts(v, out)
    elif isinstance(obj, list):
        for v in obj:
            collect_ts(v, out)

def parse(s):
    m = ISO.search(s)
    if not m:
        return None
    fmt = "%Y-%m-%dT%H:%M:%S" if m.group(2).count(":") == 2 else "%Y-%m-%dT%H:%M"
    try:
        dt = datetime.datetime.strptime(m.group(0).replace(" ", "T"), fmt)
        return dt.replace(tzinfo=datetime.timezone(datetime.timedelta(hours=8))).timestamp()
    except Exception:
        return None

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--max-idle", type=int, default=900)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    cands, sources = [], []
    pf = None
    for rel in ("docs/交付/PROGRESS.json", "docs/PROGRESS.json"):
        p = os.path.join(a.repo, rel)
        if os.path.isfile(p):
            pf = p; break
    if pf:
        try:
            ts_list = []
            collect_ts(json.load(open(pf, encoding="utf-8")), ts_list)
            vals = [t for t in (parse(s) for s in ts_list) if t]
            if vals:
                cands.append(max(vals)); sources.append(pf)
        except Exception as e:
            sources.append("%s(不可解析:%s)" % (pf, e))
    else:
        sources.append("PROGRESS.json 缺失")

    # 只看当前 HEAD 会漏掉“别的分支刚推过”（clone 停在 main 时最典型）
    p = subprocess.run(["git", "-C", a.repo, "for-each-ref", "--sort=-committerdate",
                        "--format=%(committerdate:unix)", "refs/remotes"], capture_output=True, text=True)
    if p.returncode == 0:
        vals = [int(x) for x in p.stdout.split() if x.isdigit()]
        if vals:
            cands.append(max(vals)); sources.append("git 远端分支最新")
    p = subprocess.run(["git", "-C", a.repo, "log", "-1", "--pretty=%ct"], capture_output=True, text=True)
    if p.returncode == 0 and p.stdout.strip().isdigit():
        cands.append(int(p.stdout.strip())); sources.append("git HEAD")

    if not cands:
        print("  ✗ [NO_HEARTBEAT] 既无 PROGRESS 时间戳又无提交：无法判断是否还活着（%s）" % "；".join(sources))
        return 2

    last = max(cands)
    idle = int(time.time() - last)
    when = datetime.datetime.fromtimestamp(last).strftime("%Y-%m-%d %H:%M")

    if a.json:
        print(json.dumps({"last": when, "idle_sec": idle, "max_idle": a.max_idle,
                          "stall": idle > a.max_idle, "sources": sources}, ensure_ascii=False))
    else:
        print("  最近进展：%s（来源 %s）｜距现在 %d 分 %d 秒（阈值 %d 秒）"
              % (when, "、".join(sources), idle // 60, idle % 60, a.max_idle))
    if idle > a.max_idle:
        print("  ✗ [STALL] 超过 %d 秒无可见进展——按“疑似卡死”处理：要求心跳落盘，或新开会话断点续跑" % a.max_idle)
        return 1
    print("  ✓ [ALIVE] 仍在推进")
    return 0

if __name__ == "__main__":
    sys.exit(main())
