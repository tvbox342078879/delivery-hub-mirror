# 裁定台账（audit/LEDGER.md）

审计员唯一落点。**每出一张回单，先在本表记一行，再落单文件**；两者不一致视为台账损坏。
裁决四值：`PASS` / `PARTIAL` / `BLOCK` / `UNKNOWN`（不得自造第五值）。

| 编号 | 对象 | 基线 | 裁决 | 落点 | 时间 | 备注 |
|---|---|---|---|---|---|---|
| RV-iAn-20261208-001 | zhiyuan-app @35c16aa | — | BLOCK | `audit/RV-iAn-20261208-001-复核.md` | 2026-12-08 | R-1..R-8 |
| RV-iAn-20261208-002 | zhiyuan-app @3bdda5c | 001 | PARTIAL | `audit/RV-iAn-20261208-002-复核.md` | 2026-12-08 | R-9..R-12 + 私钥高危 |
| DEC-iAn-20261208-001 | RV-iAn-20261208-003【六】四条 | 7564f1f | PASS（用户授权：按建议） | `audit/DEC-iAn-20261208-001-四条待拍板裁决.md` | 2026-12-08 | 签名措辞A/hosts绑定A/R-7异地A/Gradle不升B；authz_by=用户 |
| RV-iAn-20261208-003 | zhiyuan-app @7564f1f | RV-iAn-20261208-002 | PARTIAL | `audit/RV-iAn-20261208-003-复核.md` | 2026-12-08 | R-13(R-9 未接线)/R-14(进度版本)；R-11/R-12/R-7 已闭环 |
| INC-iAn-20261208T030835 | INCIDENT-iAn-20261208T030835 | zhiyuan-app @7564f1f | PASS（只读，无票，不追责） | `docs/交付/INCIDENT-iAn-20261208T030835.md`（对方仓） | 2026-12-08 | iAn 误在 520pro 跑 preflight；已登记，口径提醒一次 |
| RV-520-20261208-001 | 520pro @d17c0f9 | d94d18e | PARTIAL | `audit/RV-520-20261208-001-复核.md` | 2026-12-08 | R-13/R-14/R-17；R-15/R-16 撤回（上游未就绪） |
| RV-iAn-20261209-001 | zhiyuan-app @6199c59 | 12-08 起 69 条 | **FAIL** | `audit/RV-iAn-20261209-001-交付缺口.md` | 2026-12-09 | 12-09 零 DLV 进 hub；67/69 提交 NO_RECEIPT；分支 46 条零单 |
| RV-520-20261209-001 | 520pro @cbaf743 | — | PARTIAL | `audit/RV-520-20261209-001-提交与交付单.md` | 2026-12-09 | 12-09 零提交无缺口；G8/五态/archive 漂移三项未落 |
| DEC-iAn-20261209-001 | RV-iAn-20261209-001【三】 | 6199c59 | 下发 | `audit/DEC-iAn-20261209-001-G8-下发.md` | 2026-12-09 | G8 入口闸 + 今日补账；authz_by=用户（12-09 拍板） |
| DEC-520-20261209-001 | RV-520-20261209-001【三】 | cbaf743 | 下发 | `audit/DEC-520-20261209-001-G8-下发.md` | 2026-12-09 | G8 对齐 + S-20 收口 + 五态+前置修漂移 |
| FT-audit-20261209-001 | D-01 无机检 | DELIVERY-RULES v1.3 | UNKNOWN（待授权） | `audit/FT-audit-20261209-001-回执闸D-24.md` | 2026-12-09 | 拟增 D-24 五子条；D-16 空号待裁定 |
| PR-d24-d16 @7d79fff | 用户「以上三条，同意你的建议」 | DELIVERY-RULES v1.3 | 已提 PR #1 待 merge | `delivery-hub/pull/1`（分支 `pr/d24-d16`） | 2026-12-09 | D-16 真源归位 + D-24 五子条 + D-24.R 代收出口 + receipt_gate.py；实测 43 条真红，relay 模式降至 5 |
| INC-iAn-audit-20261209-001 | 审计员自查 | `/home/user/520pro` | **INCIDENT（自记，不追施工方）** | 本行 | 2026-12-09 | 该副本为 11-23 05:31 clone，本地 `d6ffe86` 落后远程 41 个提交，却曾用于下「520 停摆」结论；D-26 第 3 点第一例。已改用 `git fetch` 后重判 |
| PR-d24-d16 v1.5 @61e5f4c | 用户追加四条待办 | DELIVERY-RULES v1.4 | 已提 PR#1 待 merge | `delivery-hub/pull/1` | 2026-12-09 | D-25 平台无关 / D-26 副本时效 / D-27 记忆不构成证据(+D-27a) / D-28 问题转机制票 + discipline_gate.py 四检 |
| MERGE-PR1 @7758a1e | protocol v1.5 | pr/d24-d16 @61e5f4c | **MERGED**（用户授权代签：「授权你代签」） | `delivery-hub` main | 2026-12-09 | main 已验：rules_version v1.5，两闸脚本在树 |
| DEC-iAn-20261209-002 | RV-iAn-20261209-001 T 清单 | main@7758a1e | 下发 | `audit/DEC-iAn-20261209-002-接入与补单.md` | 2026-12-09 | 接入两行+七段+三张补单；authz 「以上两条都授权」 |
| DEC-520-20261209-002 | RV-520-20261209-001 T 清单 | main@7758a1e | 下发 | `audit/DEC-520-20261209-002-接入与前置.md` | 2026-12-09 | 接入两行+五态+先修漂移+交公钥；authz 同上 |
| DEC-520-20261209-003 | 520「T4 需拍板」+S-20 落点 | cbaf743 | 下发（裁定） | `audit/DEC-520-20261209-003-T4裁定与S20落点.md` | 2026-12-09 | 预算 20 不动必退役（据 :322-324 注释）；S-20 落 `通用层/rules/施工纪律.md` 单一真源，否决 5 处手抄 |
| DEC-iAn-20261209-003 | iAn「S-20 新件 confirmed」不实 | 10078ef | 下发（纠偏） | `audit/DEC-iAn-20261209-003-S段对齐与补单.md` | 2026-12-09 | 本仓 S 段末号 S-12 vs 520 S-19，差 7 条，禁落 S-20（跳号）；日志必须入库 |
| RV-iAn-20261209-002 | DLV-iAn-20261209-001 @10078ef | hub inbox 65e8df7 | **PARTIAL** | `audit/RV-iAn-20261209-002-首单复核.md` | 2026-12-09 | 通道首次跑通；成果达标；R-1 v1.1 版本 / R-2 无自仓副本 / R-3 日志未推 / R-4 旧副本致拉取令误判 |
| PR#2 pr/d27b @176b2b5 | P-008 闸误报 | main v1.5 | 已提 PR 待 merge | `delivery-hub/pull/2` | 2026-12-09 | claim 闸跳过 front-matter 与 UNKNOWN 段；回归双样本通过 |

## 落单纪律（审计员自守）

1. **先写台账行，再写单文件**，同一次提交推入 `audit`，不允许只写文件不记行。
2. 裁决必须带 `文件:行` 或 `命令→结果`；无证据的裁决只能写 `UNKNOWN`。
3. 撤回必须在原单里留痕（写明"撤回"及原因与日期），不许静默删除。
4. 本表只增不改：改判一律新增一行，旧行保留。

## 附：i安侧台账（merge 保留，两版并存）

# audit 回单台账

| 序 | 回单 | 对应交付单 | verdict | 落点 |
|---|---|---|---|---|
| 1 | RV-iAn-20261208-001 | DLV-iAn-20261208-001 | PARTIAL | audit/RV-iAn-20261208-001-复核.md |
| 2 | RV-iAn-20261208-002 | DLV-iAn-20261208-002 | PARTIAL | audit/RV-iAn-20261208-002-复核.md |
| 收 DLV-520-20261209-010 | 520 首张 12-09 单 @3bda1db | hub inbox/520 | 收（后被我误覆盖，已恢复） | `audit/RV-520-20261209-002-首单复核.md` | 2026-12-09 | 五态声称落地；自仓未 commit 故 commit 字段 cbaf743 不含改动；T4 红系沙箱 B-22 |
| P-009 force 覆盖 | 审计方 --force inbox/520 | main v1.6 | FIXED | `protocol/bin/history_gate.py` + `audit/ISSUES.md` | 2026-12-09 | 恢复 3f79434；D-29 生效 |
| RV-iAn-20261209-003 | 重推单 @2b44639 / HEAD 3cd5afe | hub inbox/iAn | **PARTIAL**（差两字段） | `audit/RV-iAn-20261209-003-重推复核.md` | 2026-12-09 | R-1~R-4 全过、六条实跑全中；dlv_check 仍 BLOCK（缺 actor/progress_ref），其 rc=0 系旧副本；COPY_DRIFT 6 为旧账 |
| RV-520-20261209-003 | 5425a1e 五件落地 | 520pro main + hub inbox/520 | **PARTIAL**（4/5 件过） | `audit/RV-520-20261209-003-五件落地复核.md` | 2026-12-09 | 撤B-22解T4 / 五态 / 入口闸 selftest 6:6 / 两闸接入 均实测通过；单字段 cbaf743 与 PLACEHOLDER_SHA 未正、公钥未交、L1 不可复现 |
| RV-iAn-20261209-004 | 第四版 @505ea16 / HEAD 05ed0fa | hub inbox/iAn | **PASS** | `audit/RV-iAn-20261209-004-转PASS.md` | 2026-12-09 | 三行补齐后 dlv_check PASS；副本 1f3ab32f 一致；日志 7；六条实跑全中；仅余旧账 COPY_DRIFT 5 已声明 |
| PR#4 pr/sel @6ae42f04 | D-24.6 SELF_TRAILER | main v1.7 | 已 merge（审计方点） | `delivery-hub/pull/4` | 2026-12-09 | 解 trailer_commit 自指循环；双样本 red5/red7 |
| P-012 镜像缺 main | 镜像仓无规则真源分支 | delivery-hub-mirror | FIXED | `main@6ae42f04` v1.7 | 2026-12-09 | 解释 iAn/520 三次“读旧副本”的通道根因：镜像上根本没有可拉的 main |
| RV-520-20261209-004 | DLV-011 @da9e00b（commit 5425a1e） | hub inbox/520（代收） | **PASS** | `audit/RV-520-20261209-004-第11单复核.md` | 2026-12-09 | 单字段已正位、sha256 一致 5b2aaa29、dlv_check PASS、公钥已交；L1 口径仍挂 DEC |
| PR#5 pr/stall @7bfb970 | D-30 长任务可观测 | main v1.8 | 已 merge（审计方点） | `delivery-hub/pull/5` | 2026-12-09 | 528→ALIVE 7分 / iAn→STALL 138分，双样本成立 |
| RV-iAn-20261209-005 | DLV-002 @7254c79（commit 4ce3aaa） | hub inbox/iAn | **PASS** | `audit/RV-iAn-20261209-005-T6复核.md` | 2026-12-09 | T-6 B 方案落地：S-2x=0、唯一真源仅 1 处指向 520、S-01~S-12 未动；整改 rules_version v1.5→v1.8、反判据补"本文件是施工纪律"=0、回滚用 git rm |
| P-014 "已落仓"未推送 | 审计方宣布落仓未 push | audit + inbox/iAn | FIXED | `audit/ISSUES.md` | 2026-12-09 | DEC-008 首例；补推后真值 audit 1ee0def / inbox/iAn b0f6e4d |

| RV-520-20261209-005 | 六修 @9b148d8 | 520pro main | **PARTIAL** | `audit/RV-520-20261209-005-六修复核.md` | 2026-12-09 | R-1/3/4/5/6 过；R-2 做反（009 弃单被洗成 commit=5425a1e→DANGLING+COPY_DRIFT）；9b148d8 与 da9e00b 双 NO_RECEIPT；S-20/21 仍 0；心跳停 12-08 |
| P-015 代收空单 | hub 011 为 0 字节 | inbox/520 | FIXED | `inbox/520@a3b4b6f` | 2026-12-09 | 审计方代收事故；RV-004 判 PASS 未察觉；已重取 010/011 并与自仓 sha 一致 |
