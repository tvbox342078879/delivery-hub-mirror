# START HERE · 唯一入口

> 不管你是什么模型、接手哪个项目、隔了多久回来：**只从这一页进**。不要从聊天记录进，不要凭记忆开工。

## 第一步：确认你是谁

| 你是 | 你的写入范围 | 你的第一条命令 |
|---|---|---|
| 520 模型 | `inbox/520/`、`520pro` 仓 | `bash protocol/bin/dlv.sh enter 520 /workspace/520pro` |
| i安 模型 | `inbox/iAn/`、`zhiyuan-app` 仓、`audit/`（代抄） | `bash protocol/bin/dlv.sh enter iAn /workspace/zhiyuan-app` |
| 审计员 | 只读 | `git fetch --all && bash protocol/gates/preflight_ledger.py <repo>` |

## 第一步半：认领身份（D-17，v1.2 起强制）

```bash
python3 protocol/bin/dlv_whoami.py --actor <520|iAn|audit> --repo <你的仓> --hub-branch <inbox/自己>
```
`VERDICT=PASS` 才开工。**在别人的仓里跑、或想推别人的分支，会当场 FAIL**——这就是"未经用户明确动别人仓库不允许私自动"的机器版。真要动别人仓，先要一张 `type=AUTHZ` 单（用户授权原文 + 范围 + 有效期 + 授权人）。

## 第二步：只读三样

1. `protocol/DELIVERY-RULES.md` —— 纪律（当前 `rules_version: v1`）
2. `STATE.json` —— 各工程现状快照（上一笔 head、阶段、未闭环项、卡在哪）
3. `audit/LEDGER.md` 最后 5 条 —— 最近被退回什么，别重犯

## 第三步：必跑入场闸（D-09）

`dlv.sh enter` 会一次给出四件事：规则版本 / 现状 / **领先 A 落后 B** / 未闭环单。首屏那两数必须原样抄进交付单第一段。跳过 = 开工无效。

## 第四步：交什么

- 常规工作 → `dlv.sh new <工程> FT <阶段>` 生成单 → 填 → `dlv.sh check` → `dlv.sh push`
- 换模型 → `type=HANDOFF`（四值 + 必知 3 + 禁做 3）
- 新项目 → `type=ONBOARD`（序号 000，六项自检，审计员签过才开工）
- 聊天里只回一行：`DLV-<id> <verdict> pushed <sha>`

## 第五步：被退回了怎么办

回单在 `audit/DLV-<id>-复核.md`，每条退回项有编号 R-n。下一张单 `responds_to` 指回它，并在【三 改动】后附对照表（R-n → 改法 → 判据 → 结论）。**不许在聊天里解释，只改单。**

## 三条最容易犯的错（已发生过）

1. 交叙述不交单 → 按未交付记（D-01）。
2. 用"文本里有没有这个词"当判据 → 记 FAIL（D-04），520 侧实测 contains 判据占 91.6%，等于没判。
3. rules_version 用旧的 → 直接退回（D-12）。这是换模型时最高频的错误。

## 钥匙清单（D-16）

真源已归位（2026-12-09）：条文与表见 `protocol/DELIVERY-RULES.md` 的 **D-16** 条。本节不再重复，避免两处副本漂移（D-07d 同型）。

现行摘要：审计员只写 `audit`；iAn 写 `inbox/iAn`；520 写 key 未发，交付走 D-07c 代收 + D-24.R；陌生读者只读镜像 `mirror` / `audit`。
