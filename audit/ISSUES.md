# 问题台账（ISSUES）

规则：一条问题一个编号；每条必须有「路径（怎么复现）」「判据（机器怎么判红）」「状态」。
没有判据的问题不许进台账，只算"感觉"。状态只许 OPEN / RED / FIXED / WONTFIX。

| 编号 | 工程 | 问题 | 路径 | 判据 | 状态 |
|---|---|---|---|---|---|
| P-001 | iAn | 云盘净化第五步「列清单」第三层文件不可见 | 工坊→云盘净化→读取文件清单→展开分类→展开子目录→文件不出现 | D5 条数==total 且 truncated=false；D6 三层 fixture 每分类 40/40 可见；D7 超限必须提示未列 N 项；D8 dirErrors 必须显示 | OPEN（2026-12-08 立，主因：pan.py:345 limit=500 静默截断，转存路径 :1065 为 5000） |
| P-002 | iAn | 首页列表渲染高度为 0（白屏） | 冷启动→首页列表 | R2 列表可见 measuredHeight>0（1s 内）；R3 展开 START 必有 END | OPEN（2026-12-08 立；历史 v0.2.55/56/57 三次"根治"均复现） |
| P-003 | iAn | 追踪只记动作、不记结果，覆盖仅 8 处 | 任意操作后看诊断包 | 八条路径每项至少一条带 result 的事件；缺一即红 | OPEN（2026-12-08 立；TraceLog.kt 59 行 MAX=30，apply 异步） |
| P-004 | 全局 | **幽灵交付**：活做了不交单，只在会话内口头回复 | 会话说"做完了"→查 hub `inbox/<工程>/` 无对应 DLV | D-24.1：施工仓每个非 merge 提交须被某 DLV 的 commit/parent 命中，否则 `NO_RECEIPT` | OPEN（2026-12-09 立；实测 zhiyuan-app 12-08 起 69 条提交仅 2 条命中，12-09 分支 46 条零命中） |
| P-005 | 全局 | **交付双落点**：施工方把 DLV 写在自己仓 `docs/交付/`，未推 hub `inbox/<工程>/` | 对比两处同名 DLV | D-24.2：两处 `sha256` 必须逐字一致，不一致记 `COPY_DRIFT` | OPEN（2026-12-09 立；hub inbox/iAn 最新为 12-08 02:42，而仓内 `DLV-006` 于 12-08 17:19 已回填） |
| P-006 | 全局 | **规划被绕过**：任务不经 PLAN 下发，PROGRESS 不记账 | 比对下发日与 `PLAN-*.json` / `PROGRESS.json` 的 `updated_at` | G8：下发件 front-matter 缺 `plan_id` 或 `plan_id ∉ PLAN` 即 BLOCK | OPEN（2026-12-09 立；PLAN-iAn 停 12-08 06:17、PROGRESS 停 12-08 17:10，12-09 全部任务清单外） |
| P-007 | 全局 | **S 段两仓分叉 7 条**：520 `通用层/rules/施工纪律.md` 末号 S-19，zhiyuan-app `docs/施工纪律.md` 末号 S-12 | 两仓 grep S-段末号 | `docs/施工纪律.md` 的 S 段末号必须等于真源；不等即 `STALE_COPY` | OPEN（2026-12-09 立；实测 19 vs 12；导致 S-20 在 iAn 侧成跳号，D-26 第二例） |
| P-008 | 全局 | **claim 闸误报**：front-matter 与【四 UNKNOWN】段被判 `MEMORY_CLAIM` | 对合格单跑 `--check claim` | 合格单须 PASS、造假冒充须 FAIL；两者同时成立 | OPEN→FIXED（2026-12-09 立并修，PR#2 `pr/d27b`；回归：造假样本仍 1 红、合格单 0 红） |
| P-009 | 审计方 | **审计方 force 覆盖施工方交付**：为“对齐镜像”对 `inbox/520` 执行 `--force`，把 520 刚推的 `3bda1db`（DLV-520-20261209-010）顶出历史，施工方无从察觉 | 施工方对 hub 只有镜像读权；审计方有写权但无“只追加”约束，一次 force 即静默删除他方唯一交付 | D-29 历史只追加（禁 force inbox/*）+ `history_gate.py` 三子检 + `audit/HUB-BASELINE.json`；PR#3 已 merge（main `72fc214`） | FIXED（2026-12-09：已恢复 `3f79434`，双样本实测绿/红成立） |
| P-010 | 全局 | `receipt_gate.py --branch <feat>` 报 `commits=0`（应为区间内提交数），`dlv=0`（未识别 hub 单） | 闸脚本对非默认分支的区间与单路径解析有缺陷 | 修正区间算法与 dlv 扫描路径；回归：对已知 3 提交区间须报 commits=3 | OPEN（2026-12-09 发现，待修，未阻断本轮判定） |
| P-011 | 520 | **判据输入未入库致结论不可复现**：`ledger_laws.py` 依赖 `monitor_targets.json`（被 .gitignore 排除，仓里只有 .example），任何 clone 上 L1/L2/L3 只能得 `·`，而单内报“L1 全绿” | 真实配置与判据同源却被排除出仓；结论只在施工方沙箱成立 | 三选一：输入缺失即 UNKNOWN 且单内声明 / 入脱敏样例 + `--input` / 真源改仓内可提交路径（DEC-520-006【三】） | OPEN（2026-12-09 立，待 520 处置） |
| P-012 | 全局 | **镜像仓长期没有 `main` 分支**：`delivery-hub-mirror` 只有 audit / inbox/520 / inbox/iAn / mirror 四条，规则真源（protocol/DELIVERY-RULES.md）在镜像上不存在 | 镜像由审计方按需推送分支，从未建 main；施工方若从镜像读规则，必然读回本地旧副本 | 已补建 `main@6ae42f04`（v1.7）；加入交付检查清单：每次改 protocol 必推镜像 main | FIXED（2026-12-09 补建；三次“旧副本”事件之根因） |
| P-013 | 全通道 | **会话运行中不可插话 + 单 worker 阻塞**：520 在跑长任务（21:19→21:34 连写代码与单），用户在会话里发不出新指令，审计方也无法判断“它是否还活着” | 产品层单 worker 串行，无中断点；状态只在对话里，不落盘 | D-30：心跳 PROGRESS + 单轮≤25 步 + 同动作 3 次熔断 + 网络 30s 超时 + stall_check.py + next_step/resume_cmd 断点 | FIXED（2026-12-09 v1.8，PR#5 merge `7bfb970`） |

| P-014 | 审计方 | **"已落仓"未推送**：审计方在会话里宣布已落 DEC/INSTR，实际只写本地未 commit 未 push，施工方 fetch 后看不到，只能回"无新令"，令再次退化为聊天转达 | 宣布落仓后不核 `ls-remote` 真值即结束本轮 | 每份审计件推完必须贴 `git ls-remote` 真值（分支 + sha）；宣布值与 ls-remote 不一致即红 `ANNOUNCED_NOT_PUSHED` | FIXED（2026-12-09 立；DEC-008 首例，已补推 audit `1ee0def` / inbox/iAn `b0f6e4d`） |

| P-015 | 审计方 | **代收写入 0 字节空单 + 复核漏检**：hub `inbox/520/DLV-520-20261209-011.md` 实为 0 字节（blob e69de29），而我方 RV-520-004 判 PASS 并称"两处 sha256 一致"，实际无法比对 | D-24.R 代收后不核 blob size；RV 不核越界文件 | 代收后必须 `ls-tree -l` 每份 DLV size>0，且与自仓同名文件 sha256 一致；任一为 0 即红 `EMPTY_RECEIPT`。RV 必查提交全量文件，越白名单即 NO_RECEIPT | FIXED（2026-12-09 立；已按自仓 main 重取 010/011，`inbox/520@a3b4b6f`） |
| P-016 | 全局 | **`receipt_gate` 对【三 改动】为 path:line 列表时误报 `EMPTY_PAYLOAD`**：011 第 77 行起有完整【三 改动】段但为逐条列表，闸按表格结构解析判空 | 闸只认 `| 文件:行 |` 表格，不认 `- path:line` 列表 | 闸须同时接受两种形态；回归：011 重跑不得报 EMPTY_PAYLOAD | OPEN（2026-12-09 立） |

| P-017 | 520 | **把判断也交出去（甩手掌柜）**：12-07~12-08 期间大量施工经子代理完成，父会话只派不收、不验产物是否存在，"做完了"全由子代理自述 | 派单后父会话不检查 artifact_path；PROGRESS 21 项无一项 `by` 记子代理 | D-31.5 验收门：每张派单必须写 artifact_path，父代理每轮检查存在且非空，不存在判未完成、不得推进 | OPEN（2026-12-09 立；令 DEC-520-008 交复盘单待证） |

| P-018 | iAn | **只 fetch audit/inbox，从不 fetch main**：零拉取令固定为 `fetch origin audit inbox/iAn`，本地 `origin/main` 长期停在 v1.3，导致「现取正源」取到旧 ref，`rules_version` 连续两单错报（v1.5、v1.3），且据旧 ref 断言「v1.8 两仓均无」 | 单内自称现取正源但无 `git log --oneline -1 origin/main` 输出；版本号与 hub main 不符 | 单内必须贴 `origin/main` 最新提交与 `DELIVERY-RULES.md` 前三行；`rules_version` 与输出不一致即红 `STALE_SOURCE` | OPEN（2026-12-09 立，RV-iAn-006） |
