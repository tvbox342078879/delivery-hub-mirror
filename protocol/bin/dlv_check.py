#!/usr/bin/env python3
# 交付单校验：front-matter 必填 / 六段齐全 / 结论词取值合法 / 禁词 / UNKNOWN 计数自洽。
# 用法: dlv_check.py <单文件>
# rc: 0 PASS / 1 BLOCK
import sys
import re
import pathlib

REQUIRED = ["dlv_id", "project", "type", "phase", "commit", "parent",
            "rollback_ref", "verdict", "unknown", "author", "rules_version", "ts"]
VERDICTS = {"PASS", "PARTIAL", "BLOCK"}
LINE_VERDICTS = {"PASS", "BLOCK", "FAIL", "SKIP", "UNKNOWN"}
SECTIONS = ["【一 取证】", "【二 判据】", "【三 改动】", "【四 未做与UNKNOWN】", "【五 回滚】", "【六 待拍板】"]
BANNED = ["基本可用", "大体", "应该没问题", "差不多", "大概率", "已基本完成", "应该可以", "问题不大"]


def main():
    if len(sys.argv) < 2:
        print("BLOCK 未给文件")
        return 1
    p = pathlib.Path(sys.argv[1])
    if not p.is_file():
        print("BLOCK 文件不存在：%s" % p)
        return 1
    raw = p.read_text(encoding="utf-8")
    errs, warns = [], []

    # front-matter
    m = re.match(r"(?s)^---\s*\n(.*?)\n---", raw)
    fm = {}
    if not m:
        errs.append("缺 front-matter（文件必须以 --- 开头，含 key: value 块）")
    else:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fm[k.strip()] = v.strip()
    for k in REQUIRED:
        if not fm.get(k):
            errs.append("front-matter 缺字段 %s" % k)
    if fm.get("verdict") and fm["verdict"] not in VERDICTS:
        errs.append("verdict 取值非法：%s（只许 %s）" % (fm["verdict"], "/".join(sorted(VERDICTS))))
    if not re.match(r"^DLV-[A-Za-z0-9]+-\d{8}-\d{3}$", fm.get("dlv_id", "")):
        errs.append("dlv_id 格式错：%s（应 DLV-<工程>-<YYYYMMDD>-<3位序号>）" % fm.get("dlv_id"))
    for k in ("commit", "parent"):
        if fm.get(k) and not re.match(r"^[0-9a-fA-F]{7,40}$", fm[k]):
            errs.append("%s 不是 commit sha：%s" % (k, fm[k]))

    body = raw[m.end():] if m else raw

    # 六段
    for s in SECTIONS:
        if s not in body:
            errs.append("缺段落 %s" % s)

    # 禁词
    for w in BANNED:
        if w in body:
            errs.append("出现禁词「%s」（结论词只许 PASS/BLOCK/FAIL/SKIP/UNKNOWN）" % w)

    # verdict 行取值
    for v in re.findall(r"(?m)^.*verdict:\s*([A-Za-z]+)", body):
        if v.upper() not in LINE_VERDICTS:
            errs.append("判据 verdict 取值非法：%s" % v)

    # 命令存在性
    if not re.search(r"(?m)^\s*\$ ", body):
        errs.append("全文无「$ 命令」行：判据必须给可执行命令")

    # UNKNOWN 计数自洽
    fm_unknown = fm.get("unknown")
    if fm_unknown and fm_unknown.isdigit():
        n = len(re.findall(r"verdict:\s*UNKNOWN", body))
        if int(fm_unknown) != n:
            errs.append("unknown 字段=%s 但正文 verdict: UNKNOWN 出现 %d 次" % (fm_unknown, n))

    if errs:
        print("BLOCK 交付单不合格（%d 项）：" % len(errs))
        for e in errs:
            print("  - " + e)
        return 1
    print("PASS 交付单合格 %s / %s / %s" % (fm["dlv_id"], fm["project"], fm["verdict"]))
    for w in warns:
        print("  warn " + w)
    return 0


if __name__ == "__main__":
    sys.exit(main())
