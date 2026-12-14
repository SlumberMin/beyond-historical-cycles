"""复算文中两张统计表。Python 3.9+ 标准库即可。
Run: python reproduce.py [pnas.2218834120.sd02.csv]
如未指定文件，优先读取脚本同目录的原始 CSV，否则下载公开附件并校验。
"""
from collections import Counter
from pathlib import Path
from urllib.request import urlopen
from math import prod
from statistics import median
import csv
import io
import sys
import hashlib

HERE = Path(__file__).resolve().parent
FILE = "pnas.2218834120.sd02.csv"
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC10691336.1/" + FILE
HASH = "e5d6bbb2c9c21e68559d03ea2973b78d339b80e7b96789b0a3d59243565758c0"


def read_raw():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / FILE
    if path.exists():
        raw = path.read_bytes()
    elif len(sys.argv) == 1:
        with urlopen(URL, timeout=90) as stream:
            raw = stream.read()
    else:
        raise FileNotFoundError(path)
    if hashlib.sha256(raw).hexdigest() != HASH:
        raise ValueError("原始文件校验失败。请核实附件版本，不要用表格软件重存原件。")
    if not path.exists():
        path.write_bytes(raw)
    # 计算所用列均为 ASCII，其他文本按单字节解码，不需转换原文件。
    rows = list(csv.DictReader(io.StringIO(raw.decode("latin-1"), newline="")))
    assert len(rows) == 731
    selected = [r for r in rows if -2000 <= float(r["formation"]) <= 1800]
    assert all(r["censored"] in ("TRUE", "FALSE") for r in selected)
    assert all(abs(float(r["collapse"]) - float(r["formation"]) -
                   float(r["age"])) < 1e-6 for r in selected)
    unknown = [r for r in selected if r["Political_Type"] == "unknown"]
    assert len(unknown) == 147
    assert {(r["Source"], r["Region"]) for r in unknown} == {("Xu", "China")}
    typed = [r for r in selected if r["Political_Type"] != "unknown"]
    later = [r for r in typed if float(r["formation"]) >= 1000]
    return {"类型已标明": typed, "全部年代合格记录": selected, "类型已标明且始于1000年及以后": later}


def peak(ages, width):
    # 扫描所有 [x, x+width) 区间。平局选最早左端点。
    # 任一非空窗口都能把左端点移到窗口最小观测值而不丢失原有记录。
    right, best, first = 0, 0, None
    for left, x in enumerate(ages):
        while right < len(ages) and ages[right] < x + width:
            right += 1
        if right - left > best:
            first, best = x, right - left
    return best, first


def analyse(samples):
    bins = [["样本", "记录", "右删失", "已终结", "终结年数中位数",
             "窗宽（年）", "最早最密窗口左界（含）", "右界（不含）", "窗口计数", "占已终结比例（%）"]]
    risks = [["样本", "区间左界（含）", "右界（不含）", "区间起点风险集",
              "区间终结数", "区间删失数", "条件终结概率（%）"]]
    for name, rows in samples.items():
        observed = sorted(float(r["age"]) for r in rows if r["censored"] == "FALSE")
        censored = sorted(float(r["age"]) for r in rows if r["censored"] == "TRUE")
        ages = observed + censored
        for width in (25, 50, 100):
            count, start = peak(observed, width)
            bins.append([name, len(rows), len(censored), len(observed), median(observed),
                         width, start, start+width, count, f"{100*count/len(observed):.1f}"])
        # Kaplan–Meier 乘积极限估计。年龄达到左界且尚未在此前退出者列入风险集。
        # 同时发生终结和删失时，先计终结，后移除删失。
        events = Counter(observed)
        for a in (0, 100, 200, 300):
            b = a+100
            survive = prod(1 - events[t] / sum(x >= t for x in ages)
                           for t in sorted(events) if a <= t < b)
            risks.append([name, a, b, sum(x >= a for x in ages),
                          sum(a <= x < b for x in observed), sum(a <= x < b for x in censored),
                          f"{100*(1-survive):.1f}"])
    assert [r[8] for r in bins[1:]] == [33,56,99,42,64,114,17,32,57]
    assert [r[-1] for r in risks[1:5]] == ["22.1","34.4","44.1","42.0"]
    return bins, risks


if __name__ == "__main__":
    for name, table in zip(("table1_windows", "table2_risks"), analyse(read_raw())):
        target = HERE / (name+".csv")
        with target.open("w", encoding="utf-8-sig", newline="") as stream:
            csv.writer(stream).writerows(table)
        print(target.name)
        for row in table:
            print("  ".join(map(str, row)))
