# 清单变更台账（只增不改）

| 日期 | 清单 | 版本 | 变更 | 依据（文件:行 / 命令→结果） |
|---|---|---|---|---|
| 2026-12-08 | PLAN-520 | v5.1→v5.2 | 移出 `P0-2 注册 guard_cmd` | 实测两仓：`520pro` 无任何 settings 文件（`git ls-files|grep -i settings` 零命中），`zhiyuan-app` 有 `boot/settings.hooks.json`。该项落点属 iAn 仓，520 侧无对象，保留会永久挂红。依据：RV-520-20261208-001 R-17 复议。 |
