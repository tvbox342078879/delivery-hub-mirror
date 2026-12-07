# 交付纪律 v1（唯一真源）

rules_version: v1.1

> 本文件是三个角色（520 模型 / i安 模型 / 审计员）共用的唯一交付规矩。改本文件必须走"规则变更票"（type=FT，phase=RULE），一票一 commit，并在单里给旧条文与新条文对照。任何角色引用本文件时以本文件当前版本为准，聊天里说的不算。

## 一 角色与权限（固定，不得互换）

| 角色 | 写哪里 | 不写哪里 | 凭据 |
|---|---|---|---|
| 520 模型（施工） | hub `inbox/520/`、`520pro` 仓 | 他人 inbox、`audit/`、`protocol/` | 有 push 权 |
| i安 模型（施工 + 中枢抄写员） | hub `inbox/iAn/`、`zhiyuan-app` 仓、`audit/`（代抄审计员回单） | 他人 inbox、`protocol/`（除规则变更票） | 有 push 权 |
| 审计员（复核） | 只读 hub 三条分支；回单写成 `audit/DLV-*-复核.md` 交抄写员 | 不直接改任何工程仓源码、不 push | 只读 |

理由：审计员若同时能写，复核独立性消失；施工方若能改纪律，闸就形同虚设。

## 二 四条硬纪律

**D-01 交付即入库。** 未进 hub `inbox/<工程>/` 的工作 = 未交付。聊天里说"已完成"、把内容贴成文字、只给 commit sha 而不落单，一律按未交付处理（UNKNOWN）。

**D-02 一票一单。** 一个 commit 对应一张交付单，单号 `DLV-<工程>-<YYYYMMDD>-<三位序号>`，全局唯一，不得复用。跨票夹带改动 → 退回（D-11）。

**D-03 六段固定。** 顺序与标题不可改：【一 取证】【二 判据】【三 改动】【四 未做与UNKNOWN】【五 回滚】【六 待拍板】。缺段即不合格。

**D-04 判据成对。** 每条改动至少一组：正判据（该绿的绿）+ 反判据（该红的红）。反判据没有真红输出（rc 非 0 或 BLOCK 原文），该条记 FAIL，不记 PASS——这是本条的唯一口径。

## 三 证据形态

**D-05 三行体。** 每条判据三行：`$ 命令` / 输出（≤10 行，长输出落盘给路径）/ `verdict: PASS|BLOCK|FAIL|SKIP|UNKNOWN`。命令必须可复制执行，禁止"已运行过"。

**D-06 文件:行硬要求。** 任何"改了 X"必须给 `path:line`。给不出 → 该条 UNKNOWN。

**D-07 禁词。** 禁用：基本可用、大体、应该没问题、差不多、大概率、已基本完成、问题不大、已验证。结论只能落在 verdict 行。

**D-08 UNKNOWN 三要素。** 每条 UNKNOWN 必须写：项名 | 为什么判不了 | 需要什么条件才能判。三要素缺失 → 退回。

## 四 入场与交接（换模型 / 新项目）

**D-09 一档入场闸（所有人、每次开工）。** 开工前必须跑 `dlv.sh enter <工程> <仓>`，并把首屏的 `PREFLIGHT 领先=A 落后=B` 两数原样抄进本单第一段。跳过 = 开工无效。B>0 且未判 merge = 禁开工。

**D-10 二档换模型交接闸。** 任何模型被替换/接手，旧模型必须交一张 `type=HANDOFF` 单，含四值（远端 HEAD / 本地 HEAD / 落后 commit 数 / 到期点+责任人）+ 三条"接手必知"+ 三条"接手禁做"。四值缺一 → `handoff_ledger.py` BLOCK，接手模型据此拒开工。只写"用户已授权不推"而无四值 = BLOCK。

**D-11 三档新项目接入闸。** 新项目第一张单必须是 `type=ONBOARD`（序号 000），填固定六项：仓地址 / 构建命令 / 测试命令 / 交付落点 / 回滚手段 / 密钥位置（只写位置不写内容）。审计员签过之前，该项目不许开工；未签先开工的部分不计入交付。

**D-12 规则版本对齐。** 每张单 front-matter 必填 `rules_version`。与本文件当前版本不一致 → 退回重填（换模型时最常见的错就是拿旧规矩干活）。

## 五 回滚与复核

**D-13 回滚三件。** 每张 FT 单必须同时成立：引用可寻址（`git cat-file -e` rc=0）/ 指纹可校验（`sha256sum` 清单实跑）/ 恢复命令存在（一行"恢复命令：git …"）。三件缺一 → `rollback_gate.py` BLOCK。宣称"已备份"而无 ref = BLOCK。

**D-14 回单必回应。** 审计员回单里每条退回项给编号 R-n。下一张单必须以 `responds_to` 指回该回单，并在【三 改动】后附"上单整改对照表"（R-n → 改法 → 判据 → 结论）。

**D-15 审计可读性（v1.1 新增）。** 中枢必须存在一条**公开只读镜像**（`delivery-hub-mirror`），每次 `dlv.sh push` 同步推一份 `inbox/` + `audit/` + `STATE.json` + `START-HERE.md`。理由：审计员无 GitHub 凭据，私有仓对它等于不存在——已实测 `git ls-remote` 私有仓返回 `could not read Username`，即"交付了但审计员看不见 = 未交付"（D-01 的延伸）。单内仍禁写口令/密钥内容（沿用 D-06）。

## 六 推送机制（"自动推"如何成立）

1. `dlv.sh push <单>` 是**唯一推送出口**（推两条：`inbox/<工程>` + 镜像 `mirror`）：先跑 `dlv_check.py`，不过不推；过了才写进 hub `inbox/<工程>/` 并以 `DLV: <id> <verdict>` 提交、推到 `inbox/<工程>` 分支。
2. 各自仓装 pre-push 钩子，拦直推：

```bash
#!/usr/bin/env bash
# .git/hooks/pre-push
msg=$(git log -1 --format=%s)
case "$msg" in
  DLV:*|wip/*|Merge*) exit 0 ;;
  *) echo "BLOCK 直推被拦：commit message 须以 DLV: 或 wip/ 开头（交付走 dlv.sh push）"; exit 1 ;;
esac
```

3. 一人一分支（`inbox/520`、`inbox/iAn`、`audit`）→ 结构上不可能冲突，不需要 merge 演练。
4. 审计员 `git fetch` 三条分支即得全部交付，`git diff --stat inbox/<工程>` 就能判断"有没有新单"。

## 七 目录与命名

```
delivery-hub/
  START-HERE.md            唯一入口（人/模型第一步只读这个）
  STATE.json               现状快照（机器可读：各工程 head/phase/未闭环）
  protocol/                本纪律 + 模板 + 脚本 + 闸
  inbox/iAn/               i安 交付单 + INDEX.md
  inbox/520/               520 交付单 + INDEX.md
  audit/                   复核回单 + LEDGER.md
```

单文件命名只用 `DLV-…md`；索引 `INDEX.md` 一行一张单、最新在上、append-only。
