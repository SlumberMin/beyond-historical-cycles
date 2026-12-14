# 超越历史周期律　第一轮研究档案

版本 1.0，2026 年 12 月 14 日。关联报告为《超越历史周期律：面向长期文明演化的人类社会制度设计》。报告和离线交互图与压缩包并列交付。这里保存复核与继续研究所需的材料。

## 建议的阅读方式

- 对最佳社会形态感兴趣，先看报告第 2、22 和 25 页。第 10 至 12 页分别给出三种可单独运行的制度原型。三案是权利配置的组合方案，未证明全球首次提出。推荐组合没有整体试验。
- 对 AI 分配感兴趣，先看第 13 至 15 页，再看第 19 至 20 页的表 7、表 8。对比不同窗口和不同创新假设。离线交互图的“分红能改善生活吗”提供同一比较。
- 对事实有疑问，打开“文献核查表.csv”。第一列与报告对应，列明首次引用页、著录、URL、核查位置、能支持的陈述和边界。独立反方备忘录内部的编号各自独立。
- 对结论有疑问，按顺序看“研究日志.md”“假设与反例.csv”和 model 中的三份 review 文件，再决定是否重算。
- 文件均使用 UTF-8。源代码和主输出列名用英文。完整字段释义、算法、初始条件见“模型说明.md”。只阅读结果不需安装任何软件包。

## 文件与报告的对应

| 位置 | 内容 |
| --- | --- |
| history | 报告表 1、2 的复算程序和两张聚合表。原始学术附件不重复分发，文献 [7] 是下载地址，脚本验证 SHA-256 |
| model/design-0.md、protocol.md、lock.txt | 初始原型、本地事前实验约定、六项原始输入的本地校验记录。参数在 simulate.py 中以 DEFAULT 和 LIMIT 固定，parameters.json 由运行自动写出 |
| model/review-econ.md、review-history.md、review-tech.md | 三个独立 AI 反方进程给出的七视角审查，共 21 项质疑。不代表受聘专家或外部同行评议 |
| model/simulate.py、parameters.json、execution.txt | 报告表 5、11 的假设和主仿真。执行记录中的运行时间与硬件有关 |
| model/runs.csv、trajectory.csv | 每条路径保留两个窗口的均值。另有主实验各期的跨重复均值。没有保存每户每期个体面板 |
| model/means.csv、paired.csv | 表 6 的均值、表 7 的所有成对差和蒙特卡洛标准误 |
| model/sensitivity.csv、ranges.csv | 32 组参数下的逐组均差、方向计数与最小值、中位数、最大值 |
| model/events.csv、shock_minus_base.csv | 第 40 至 49 期和第 40 至 55 期等诊断、终点、同制度相对常态损失 |
| model/analyse.py、one_factor.csv、schedule.csv | 主表汇总和额外单因素、审查节奏诊断，后两类为事后分析 |
| model/structure.py、structure.csv | 报告第 20 页等处的结构假设反例。表 8 的主值取 paired.csv，0 与 3 取 one_factor.csv，−0.5 取 structure.csv 中正向激励的 B 减 O |
| verify_run.py、requirements.txt、SHA256SUMS.txt | 复算入口、已测环境的包版本、压缩包内部各文件的哈希。哈希仅检验文件一致性 |

## 从副本复算

先把压缩包解压到可写目录，进入包含 verify_run.py 的目录。实测 Python 3.12.14、NumPy 2.3.5、pandas 3.0.1。建议在独立虚拟环境中安装列出的两个依赖。默认指令只重跑仿真，不需要网络。临时输出在独立子目录里创建，比较结束后清理。主实验和敏感性分析合计 16,320 条路径，事后诊断单独运行。

```text
python -m pip install -r requirements.txt
python verify_run.py
```

若还需要重算历史统计表，可用以下任一指令。第一条用标准库下载公开原附件，第二条指向用户已有的未经改写的副本，第三条只复算历史、无需 NumPy 或 pandas。

```text
python verify_run.py --history
python verify_run.py --history /path/to/pnas.2218834120.sd02.csv
python history/reproduce.py
```

完整性验证会核对初始文件的哈希，并比较每张主要与追加实验结果表。浮点比较容差为绝对 2×10⁻⁸、相对 10⁻⁸。不要用表格软件重存原始附件。若要修改模型，先复制到新目录，保留冻结版。按 simulate.py、analyse.py、structure.py 的顺序运行可重建本地表格，直接运行这些脚本会替换它们所在目录里的派生文件。

## 证据使用约定

历史记录用于有限的寿命描述，未校准模型。模型中没有现实国家的拟合参数，也没有“文明崩溃概率”。校验一致不能证明社会行为假设真实。模拟的制度差分别依赖运行费、技术反应、互相接替的能力和证据依赖等设定。每次提出结论都应同时核对反例、漏掉的人和实际执行所需的资源。
