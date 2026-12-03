# 2026-12-03 分层协作与具身评测选题记录

## 范围

用户明确排除此前建议的 8 道新论文题，授权由执行者决定本轮题目和答案，并要求最后由两位 Astra 独立评审。此前仓库已有的卷九 8 题不在本轮改动范围。

本轮修订卷三 Q43，新增卷三 Q69 至 Q71，共 3 题；新增卷十 18 题，其中 Q02 至 Q07 为 6 类 Benchmark 的定义与任务。用户要求每个基准先有一句总述，System 0／1／2 有明确功能边界。普通答案及易错合计目标不超过 350 字。

## 面经依据与计数

公开汇编 https://damodev.csdn.net/6a466468662f9a54cb885011.html 有快慢系统、Benchmark 选型、基线对比等问法，但缺少逐题对应原帖的证据。本轮不将汇编与转载算为独立面经，不增加任何高频次数。Q43 原有 6 次改为历史频次·待核，保留原值说明而不继续作为已核次数展示。全部 21 道新增题标为专题补充·非面经，频次为 0。

## 选题依据

- Q43：按功能解释 S2 任务推理、S1 动作策略、S0 底层控制；定义须注明边界以具体架构为准。Helix 02 为三层例子，Helix 与 GR00T N1 说明分层与联合训练不冲突。
- 卷三 Q69 至 Q71：频率区分、异步协作、分层与端到端训练。与卷五原有的通信/推理抖动题分别聚焦接口语义、任务条件有效性和架构取舍。
- 卷十 Q01 至 Q07：仿真器/数据/基准边界与 6 类代表基准，先定义再说明任务和评测边界。
- 卷十 Q08 至 Q15：选型、协议、公平比较、复现、指标、统计、泛化和语言依赖。
- 卷十 Q16 至 Q18：暂停仿真的时间假设、消融和真机对照。卷三 Q67 保留作为项目排障概览，链接卷十进一步复习。
- 不使用最新名次或模型发布热度替代题目价值，不按公司分组，不写论文复述式新题。

## 一手技术资料

- helix2：https://www.figure.ai/news/helix-02
- helix：https://www.figure.ai/news/helix
- gr00t：https://arxiv.org/abs/2503.14734
- rtc：https://www.pi.website/research/real_time_chunking
- ros：https://design.ros2.org/articles/realtime_background.html
- libero：https://github.com/Lifelong-Robot-Learning/LIBERO
- plus：https://github.com/sylvestf/LIBERO-plus
- twin：https://robotwin-platform.github.io/leaderboard.html
- simpler：https://simpler-env.github.io/
- casa：https://robocasa.ai/leaderboard.html
- behavior：https://behavior.stanford.edu/
- oft：https://openvla-oft.github.io/
- nist：https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm
- rlstats：https://arxiv.org/abs/2108.13264

- 数据泄漏核验：https://scikit-learn.org/stable/common_pitfalls.html#data-leakage

## 评审与发布

两位用户指定的 Astra 独立审阅同一批 22 个问答，分别重点检查技术事实与中文表达，同时检查证据、标签、字数和重复。根据实际评审意见修订后复核。生成 Markdown 与 HTML，同步入口、题数和 README。先完成评审与校验，再写入 GitHub。

