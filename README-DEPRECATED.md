# 本仓已废弃 · 不得作为拉令源

**生效 2026-12-11（审计侧裁定）。**

## 为什么废弃

```
mirror/inbox/520 = a3b4b6f  2026-12-09 22:06
origin/inbox/520 = 6b70d21  2026-12-11 13:59
$ git rev-list --left-right --count mirror/inbox/520...origin/inbox/520
0    80
```

本仓的 `inbox/520` 落后正仓 **80 个提交**，已停在 12-09。任何以本仓为拉令源的施工方，看到的最新令必然是 12-09 之前的——这就是 520 反复"拉不到令"的直接原因之一。

## 唯一令道

```
delivery-hub 的 inbox/<项目> 分支
  520     → inbox/520
  iAn     → inbox/iAn
  AppV2   → inbox/AppV2
```

```bash
git fetch --prune origin inbox/<项目>
git log -1 --format='%h %ci %s' origin/inbox/<项目>
git ls-tree -r --name-only origin/inbox/<项目> | grep -E 'INSTR|RK|NOTICE|DLV'
```

三行都跑过、看到目标单文件名，才算"拿到令"。**本仓不提供令。**

## 本仓里已有的内容

历史内容不搬、不删、不再更新，仅作存档查阅。其中 `INVENTORY.md`、`test_rule_negative.py`、`DLV-520-20261211-902.md` 等是施工方误当业务仓写入的产物，按 v1.56 D-34 附二，业务产物应落各自业务仓，不作为任何判据依据。

## 同时废止的行为

- 禁止向本仓任何分支 push 交付单或业务产物
- 禁止把本仓 clone 作为工作区
