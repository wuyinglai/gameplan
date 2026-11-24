# -*- coding: utf-8 -*-
"""新旧 A 类同步校验 v3（2026-11-24）
① 每个系统文件夹的编号必须恰好是 0..N —— 无重号、无缺号、无「脚本不再产出的陈旧文件」
② 逐系统比较「非空行」序列（切分处的空行数量可能差 1 行，属拆分产物，不算差异）
用法：python _同步校验.py    → 全部一致时退出码 0，否则 1
"""
import io, os, re, sys, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
OLD = os.path.join(os.path.dirname(HERE), "A类文件", "正文")
SYSTEMS = ["第1A类_地图与商路系统_权威口径", "第2A类_地点系统_权威口径",
           "第3A类_商队资源与失败系统_权威口径", "第4A类_战斗系统_权威口径",
           "第5A类_天气与事件系统_权威口径", "第6A类_角色技能与成长系统_权威口径",
           "第7A类_世界观与设定_权威口径", "第8A类_灰烬生态系统_权威口径",
           "第10A类_经济系统_权威口径"]
bad = 0
for s in SYSTEMS:
    old = [l for l in io.open(os.path.join(OLD, s + ".md"), encoding="utf-8").read().split("\n") if l.strip()]
    d = os.path.join(HERE, s)
    files = [f for f in os.listdir(d) if f.endswith(".md")]
    nums = sorted(int(re.match(r"第.*?\.(\d+)_", f).group(1)) for f in files)
    dup = sorted(set(n for n in nums if nums.count(n) > 1))
    missing = [n for n in range(len(nums)) if n not in nums]
    if dup or missing:
        print("❌ 编号有问题：", s, "· 重号", dup, "· 缺号", missing,
              "→ 跑 `_迁移脚本_全量.py --archive` 把陈旧文件归档")
        bad += 1
        continue
    subs = sorted(files, key=lambda f: int(re.match(r"第.*?\.(\d+)_", f).group(1)))
    recon = []
    for fn in subs:
        body = io.open(os.path.join(d, fn), encoding="utf-8").read().split("\n")[5:]  # 去掉 5 行文件头
        recon += [l for l in body if l.strip()]
    if recon == old:
        print("✅ 一致", s, "（%d 个文件 · %d 非空行）" % (len(subs), len(old)))
    else:
        diff = [l for l in difflib.unified_diff(old, recon, lineterm="", n=0)
                if l.startswith(("+", "-")) and not l.startswith(("+++", "---"))]
        print("❌ 实质差异 %d 行：" % len(diff), s)
        for l in diff[:6]:
            print("    ", l[:100])
        bad += 1
print("结论：", "9 个系统全部与旧 A 类逐字同步" if bad == 0 else "%d 个系统有问题" % bad)
sys.exit(1 if bad else 0)
