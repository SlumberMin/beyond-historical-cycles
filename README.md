# 超越历史周期律

**假如机器干了大部分活，一个普通人能不能拒绝一份不公平的工作，还能安心地付下个月的房租？**

林岚关掉早上六点的闹钟。过了几秒，她又把它打开。新生产线已经学会了她做了十二年的活。每月十二号要交房租，十五号妈妈去做康复。下一笔钱，几号来？

林岚是虚构人物。她家这张账单从中国居民收支数据算起。这个项目追问，技术带来的财富如何分配，谁能掌握决定别人生活的权力，人们又能怎样和平地改掉已经失效的规则。

**[从林岚的故事读起](read/everyday.md)**　·　**[下载家庭月账计算器](https://github.com/SlumberMin/beyond-historical-cycles/releases/download/v2.0/everyday.html)**　·　**[两轮研究与全部下载](https://github.com/SlumberMin/beyond-historical-cycles/releases/tag/v2.0)**

## 三个问题，三篇文章

| 想从哪里开始 | 网页阅读 | 下载原文 | 离线工具 |
| --- | --- | --- | --- |
| 没有工资，生活靠什么维持 | [机器干了大部分活，我们靠什么生活？](read/everyday.md) | [PDF](round-2/机器干了大部分活，我们靠什么生活？.pdf) · [Word](round-2/机器干了大部分活，我们靠什么生活？.docx) | [我家的未来月账](https://github.com/SlumberMin/beyond-historical-cycles/releases/download/v2.0/everyday.html) |
| 怎样防止少数人长期垄断权力 | [面向长期文明演化的人类社会制度设计](read/institutions.md) | [PDF](papers/institutions.pdf) · [Word](papers/institutions.docx) | [制度压力测试与文献索引](https://github.com/SlumberMin/beyond-historical-cycles/releases/download/v2.0/institutions.html) |
| 王朝兴衰真有固定的周期吗 | [如何跳出历史周期律？](read/history.md) | [PDF](papers/history.pdf) · [Word](papers/history.docx) | [引文核查与数据复算](https://github.com/SlumberMin/beyond-historical-cycles/releases/download/v2.0/history.html) |

HTML 下载后用浏览器打开，可以离线操作。家庭账本在本机计算，不上传填写的数字。

## 可以亲手试的两件事

**第一件，给两户人家分同一笔钱。** 林岚和母亲租房，母亲需要上门照护。老周夫妇住自己的房子，无需额外照护。假设两家都没有工资或私人投资收入，机器带来的公共预算相同。

| 每月怎么分 | 林岚母女月底 | 老周夫妇月底 |
| --- | ---: | ---: |
| 全部平分现金 | 差 1,708 元 | 余 692 元 |
| 先承担额外照护，再平分现金 | 差 808 元 | 余 92 元 |
| 再给合资格者每人 600 元住房帮助 | 余 92 元 | 差 208 元 |
| 改为每人 450 元住房帮助 | 差 133 元 | 差 133 元 |

这组结果是[假设情景](round-2/inputs.json)下的账本。按人平摊，机器每月净收益 4,000 元，公共部门分得 47.5%，余款归私人所有者。公共部分留出 10% 储备后，每人可安排 1,710 元。另假设五类消费价格减半，20% 的人每月需要 1,500 元额外照护，25% 的人符合住房帮助条件。试着改掉其中一项，看看结论何时会翻转。可查[分配结果](round-2/results/plans.csv)与[住房补助比较](round-2/results/equal_cost.csv)。

**第二件，给四座机房换一个主人。** 每座机房承担四分之一的任务。如果必须经同一平台批准才能开机，四块不同的招牌究竟给了创业者几种选择？[控制权算例](round-2/results/control.csv)展示了单方能停掉多少工作。它没有估计现实中出故障的概率。

## 证据和局限

- [第一轮](round-1/README.md)比较历史样本、三种制度方案和十种压力情景。历史问题、制度设想和仿真实验分别论证。[文献核查表](round-1/文献核查表.csv)列出每项来源可以支持的内容及边界。
- [第二轮](round-2/README.md)用居民收支、历史财富分组和实际发放记录校准部分起点，保留无法估计的未来条件。[证据表](round-2/evidence.csv)和[研究日志](round-2/研究日志.md)记录来源、方法变更和被反例推翻的判断。
- 本项目使用 AI 辅助检索、写作、建模和反方分析。反方意见来自独立的 AI 审查过程，尚未经外部同行评审。人物和情节不代表受访者。模型无法证明某种社会形态永远有效。

## 复算

建议使用 Python 3.12。在仓库根目录打开终端，以下命令仅用标准库复算第二轮的家庭账、历史对照和静态压力测试。

```sh
python round-2/verify.py --accounts
```

要连同两轮动态模型一起运行，可以在独立的 Python 环境中执行以下命令。第一轮的依赖已包含第二轮需要的 NumPy。

```sh
python -m pip install -r round-1/requirements.txt
python round-2/verify.py
python round-1/verify_run.py
```

历史论文所用的原始学术附件没有放入仓库。如需复算两张历史表，可运行下列命令，由脚本下载原始附件、核对 SHA-256 后计算。已有本地文件的用法见[第一轮说明](round-1/README.md)。

```sh
python round-1/verify_run.py --history
```

验证程序会在临时目录计算，保留已发布的结果。两轮数据中有些文件按原始字节校验，仓库的换行规则应随代码一同保留。

## 怎样参与

最有帮助的贡献是能改变结论的反例。欢迎在 [Issues](https://github.com/SlumberMin/beyond-historical-cycles/issues) 提供原始出处、具体页码、可公开的复算步骤或另一套假设。请勿上传真实家庭的身份资料、医疗记录或私人账单。

## 许可与引用

原创程序及交互工具代码采用 [MIT 许可](LICENSE)。原创研究文字和图表适用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.zh-hans)。第三方论文、数据和引用材料保留各自的权利与使用条件。详见[资料使用说明](NOTICE.md)。

引用本项目时，请注明 SlumberMin、《超越历史周期律》、所用研究轮次与[版本链接](https://github.com/SlumberMin/beyond-historical-cycles/releases/tag/v2.0)。
