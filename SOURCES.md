# 《Web 界面测试中的异步等待综述》文献与数据来源

编号沿用论文的参考文献顺序。点击题名可查看原文或出版页。表 5 为[可控回调演示](demo.html)，表 6 为[重复查询实验](lab.html)。两组运行记录见 [results](results/)。

| 编号 | 论文与数据 | 证据位置与限制 |
|---|---|---|
| 1 | [Towards a Robust Waiting Strategy for Web GUI Testing for an Industrial Software System](https://socs.uoguelph.ca/~lliao01/web-home/publications/Haonan_ASE_2024.pdf) · [DOI](https://doi.org/10.1145/3691620.3695269) | §3.3 图 2 说明联动控件。§5.2 表 2 及表后分析确认 24/26 与 Ajax 问题。§5.4 表 4 仅有 5 对可比耗时，本文表 4 已逐行比对。 |
| 2 | [A Survey of Flaky Tests](https://o-parry.github.io/papers/2021a.pdf) · [DOI](https://doi.org/10.1145/3476105) | 按印刷卷期采用 2022 年。线上首发于 2021-10-26，卷期日期为 2022-01-31。首段及 §4.1 讨论不稳定测试的定义及其对测试可靠性的影响。 |
| 3 | [An empirical analysis of flaky tests](https://mir.cs.illinois.edu/~marinov/publications/LuoETAL14FlakyTestsAnalysis.pdf) · [DOI](https://doi.org/10.1145/2635868.2635920) | §3.1、§5.2。161 条可归因提交中 38 条同时修改测试与被测程序。三类变化的含义不同，这些提交不能用来估计 Web 产品的缺陷比例。 |
| 4 | [The Oracle Problem in Software Testing: A Survey](https://philmcminn.com/publications/barr2015.pdf) · [DOI](https://doi.org/10.1109/TSE.2014.2372785) | 定义 2.4 与 §4。用来界定正确性判断。把观察时点与业务断言分开是本文对界面测试的解释。 |
| 5 | [测试集有效性评价：问题、进展与挑战](https://rjxb.alljournals.cn/jos/article/pdf/6953) · [DOI](https://doi.org/10.13328/j.cnki.jos.006953) | 《软件学报》官网及全文 §1.1 图 3、§4.3.3。仅支持检错有效性与代理指标的区分。 |
| 6 | [An Empirical Analysis of UI-Based Flaky Tests](https://weihang-wang.github.io/papers/UIFlaky-icse21.pdf) · [DOI](https://doi.org/10.1109/ICSE43902.2021.00141) | 表 IV 的 Web 列为 15、47、17，合计 79/152。表 V 未说明触发方式 101 条。用例图 1 是外部头像加载。跨平台总数在表 I 与表 IV 有出入，正文只用可复算的 Web 列。 |
| 7 | [移动应用GUI测试自动生成技术综述](https://rjxb.alljournals.cn/jos/article/pdf/7313) · [DOI](https://doi.org/10.13328/j.cnki.jos.007313) | 《软件学报》官网及全文 §3.3.4，第 2729 页。AdaT 为移动端渲染判稳的对照，不作为 Web 效果证据。 |
| 8 | [An Empirical Study of Web Flaky Tests: Understanding and Unveiling DOM Event Interaction Challenges](https://mpapad.github.io/publications/pdfs/ICST25.pdf) · [DOI](https://doi.org/10.1109/ICST62969.2025.10989030) | 研究对象 49 个 Web 项目、123 例。表 V 的 62、47、14 是修复策略频数，无法推导三类成功率。 |
| 9 | [Practical AJAX race detection for JavaScript web applications](https://cs.au.dk/~amoeller/papers/ajaxracer/paper.pdf) · [DOI](https://doi.org/10.1145/3236024.3236038) | §3 图 3，加油站筛选。用户按钮顺序相同，响应顺序不同，可能使最终列表与筛选不一致。文中甲乙查询是简化构造。 |
| 10 | [Non-Flaky and Nearly Optimal Time-Based Treatment of Asynchronous Wait Web Tests](https://orbilu.uni.lu/bitstream/10993/62356/1/non-flaky.pdf) · [DOI](https://doi.org/10.1145/3695989) | §3.1–3.3 表 1、§6.1 表 2。49 例中 31 例采用时间类补丁，后者的 DOM 原因有 18 例。D 组为 16 例，另有 M 组 2 例。计时据 [15] 复算。 |
| 11 | [WEFix: Intelligent Automatic Generation of Explicit Waits for Efficient Web End-to-End Flaky Tests](https://weihang-wang.github.io/papers/WWW24.pdf) · [DOI](https://doi.org/10.1145/3589334.3645628) | §4.3 清单 4 为逐交互命令固定暂停。§4.4 表 3 的 45 行合计与汇总行一致。§4.5 表 4 的 7 行计时与本文表 3 一致。 |
| 12 | [Wait, Wait. No, Tell Me. Analyzing Selenium Configuration Effects on Test Flakiness](https://kstolee.github.io/assets/papers/kai2019ast.pdf) · [DOI](https://doi.org/10.1109/AST.2019.000-1) | §IV、§V-A 图 2 与 RQ2 讨论。每轮 30 次构建。图 2 记录累计失败次数，去重后的用例数比较见正文。 |
| 13 | [Reproducing Timing-Dependent GUI Flaky Tests in Android Apps via a Single Event Delay](https://zhendong2050.github.io/res/ISSTA24.pdf) · [DOI](https://doi.org/10.1145/3650212.3680377) | §6 表 1、§7.1–7.2 表 2。80 个 Android 用例中复现过 73 个，73 个中有 53 个在各自配置下 20 次均成功。 |
| 14 | [Pinpointing Flakiness in Web Tests via DOM Event Analysis and LLM-based Reasoning](https://mpapad.github.io/publications/pdfs/ICST2026-2.pdf) · [DOI](https://doi.org/10.1109/ICST69053.2026.00026) | §IV-B 至 D、表 II 和 III。122 例，Top-1 为 58、80、95，以开发者修复行作参照。部分样本来自文献 6 和 8，不能直接相加。 |
| 15 | [The software and dataset of Time-based repair of asynchronous wait flaky tests in web testing](https://zenodo.org/records/12093942) · [DOI](https://doi.org/10.5281/zenodo.12093942) | 数据集具体版本。记录署名 Anonymous，许可 CC BY 4.0。提取 time-fix 工作表中 B、J、K、N、O 等列，随附 CSV 保留行号。见下方复算说明。 |
| 16 | [SleepReplacer: a novel tool-based approach for replacing thread sleeps in selenium WebDriver test code](https://link.springer.com/article/10.1007/s11219-022-09596-z) · [DOI](https://doi.org/10.1007/s11219-022-09596-z) | §5.3.1、表 2 和表 5。281/307 条休眠通过替换验证。Addressbook 与 PRINTO 的替换比例和节时大小并不一致，验证轮数也不同。 |
| 17 | [The Importance of Accounting for Execution Failures when Predicting Test Flakiness](https://guillaumehaben.github.io/papers/ASE_2024_The_Importance_of_Accounting_for_Execution_Failures_when_Predicting_Test_Flakiness.pdf) · [DOI](https://doi.org/10.1145/3691620.3695261) | §4.1–4.2、§6.3 图 5、§8.3。897/2343 约 38.3%，分母为曾在某次构建中重跑仍失败的用例，持续失败是代理信号。 |
| 18 | [Combinatorial Methods for Event Sequence Testing](https://csrc.nist.gov/pubs/conference/2012/04/21/combinatorial-methods-for-event-sequence-testing/final) · [DOI](https://doi.org/10.1109/ICST.2012.147) | 事件间相对顺序的覆盖。因实验只有一至三个请求，直接枚举四组返回排列，未使用压缩测试集算法。 |
| 19 | [蜕变测试研究进展及其在并行程序测试中的研究展望](https://www.jos.org.cn/html/2023/1/6425.htm) · [DOI](https://doi.org/10.13328/j.cnki.jos.006425) | 采用定义 1、2 的关系与衍生用例概念。只改变返回顺序的关系是本例根据业务要求给出的。 |
| 20 | [Test Flimsiness: Characterizing Flakiness Induced by Mutation to the Code Under Test](https://www.gregorykapfhammer.com/download/research/papers/key/Parry2026-paper.pdf) · [DOI](https://doi.org/10.1145/3744916.3773125) | §3.1 表 1 与 §4.3。28 个 Python 项目中有 15 个观察到变异诱发的波动。作者明确未直接测量漏报风险。 |

## 表格处理说明

- **TRaf**　[文献 10 作者稿表 2](https://orbilu.uni.lu/bitstream/10993/62356/1/non-flaky.pdf#page=15)与[文献 15 公开数据版本](https://doi.org/10.5281/zenodo.12093942)一起核对。[数据集](https://zenodo.org/records/12093942)署名 Anonymous，以 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 发布。取 AsyncWaitFlakiness/dataset(all-time_fix_compute).xlsx 的 time-fix 工作表第 2–32 行，保留行号、项目和分组，取 J、N、K、O 四列并另加公开稿基线，转为 CSV。按两列均值之差除以开发者基准列均值计算降幅，K14、K16 使用原工作簿的 936.10、2207.86 毫秒。工作簿与论文的行序略有不同，匹配时同时核对项目和计时。
- **WEFix**　文件恢复数摘自[文献 11 表 3](https://weihang-wang.github.io/papers/WWW24.pdf#page=7)，文件名按原表简写。第 32、38 行同名，按行号分别计入。七套运行时间来自表 4，单位统一为秒。Storybook 原套件在表 4 记 14 秒，表 2 记 16 秒。正文采用表 4，代码另算 16 秒的对照，未改动 CSV。
- **工业回放**　[文献 1 表 4](https://socs.uoguelph.ca/~lliao01/web-home/publications/Haonan_ASE_2024.pdf#page=9)给出两组均完成的五条流程。取原编号和两列秒数，增加差值。以固定 10 秒组为基准，目标状态组节约 37.44% 的时间。反过来算，固定等待组多用 59.84% 的时间。其余 21 条流程不参与这项计算。
- **范围**　数据表供复算文中选取的结果。引用原研究时以论文原文及作者发布的版本为准。
