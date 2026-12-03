# 卷十 · 具身评测与实验设计

本卷围绕机器人操作与 VLA 的仿真评测整理通用问答，涵盖基准选型、实验协议、复现、统计和真机验证。每个基准先用一句话说明定义、特点和任务，再说明读分数时的边界。

**题目统计**：专题补充 18 · 手撕 0 · N 备选 0 · 合计 **18** 个条目。

**难度分布**：L1 **2** · L2 **14** · L3 **2**。

**来源与性质**：本卷依据原论文、作者代码和官方文档编写，统一标为专题补充·非面经，不计企业面试频次。选题服务于通用面试准备，不声称已被企业问过或达到高频。资料核对：2026-12-03；具体榜单协议可能更新，复现时还需固定版本。

[返回主册](../index.html) · [卷三：VLA 与分层协作](03_vla_il.html#q43)

---

## §1 基准定义与任务（7 题）

<details class="qa qa-topic" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">专题补充·非面经</span> <b>Q01</b> · 仿真器、数据集和 Benchmark 分别是什么？</summary>

**答**：仿真器负责计算物理演化并生成观测；数据集保存示教、状态和动作等样本；Benchmark 是一套评测约定，包含任务、测试条件、成功判据和统计方法。它可以同时提供仿真环境和数据。例如 LIBERO 提供操作任务与示教，但换训练集、测试初态或统计方式，就可能改变分数含义。

**易错**：先分清工具、样本和考试规则，再谈选型；同一仿真器上的结果不一定可比。

**核验**：[LIBERO 作者仓库](https://github.com/Lifelong-Robot-Learning/LIBERO)。

</details>

<details class="qa qa-topic" id="q02">
<summary><span class="lv lv-l1">L1</span> <span class="freq">专题补充·非面经</span> <b>Q02</b> · LIBERO 是什么基准？各任务集主要考察什么？</summary>

**答**：LIBERO 是面向多任务与终身机器人学习的语言条件桌面操作仿真基准，用抓取、放置、开合等任务研究知识迁移。Spatial、Object、Goal 分别控制空间关系、物体和任务目标的变化；LIBERO-100 涉及多种知识的组合，原始设置再分为 90 个预训练任务和 10 个后续学习任务。现在的 VLA 论文也常在选定任务集上微调并测成功率。

**易错**：LIBERO-10 常被称为 Long，但在这些任务上微调后测分，不等于完成了原始终身学习或未见任务泛化评测。

**核验**：[LIBERO 作者仓库](https://github.com/Lifelong-Robot-Learning/LIBERO)、[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)。

</details>

<details class="qa qa-topic" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q03</b> · LIBERO-Plus 是什么基准？为什么原始 LIBERO 高分还不够？</summary>

**答**：LIBERO-Plus 是面向 VLA 的桌面操作鲁棒性仿真基准，通过改变视角、物体布局等条件，检验机器人还能否按指令完成抓取、放置等任务。扰动涵盖相机视角、机器人初态、语言指令、光照、背景、传感器噪声和物体布局。它能帮助区分模型是适应了固定评测条件，还是对输入与场景变化保持稳定。

**易错**：它与原始 LIBERO 的任务条件不同，分数不能直接横比；还要披露是否用过相关扰动数据训练。

**核验**：[LIBERO-Plus 作者仓库](https://github.com/sylvestf/LIBERO-plus)。

</details>

<details class="qa qa-topic" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q04</b> · RoboTwin 2.0 是什么基准？Clean 和 Randomized 怎样比较？</summary>

**答**：RoboTwin 2.0 是面向双臂操作的仿真数据生成与评测基准，以双手配合的抓取、放置、交接和工具操作等任务，考察协调能力与场景鲁棒性。Clean 和 Randomized 表示不同环境设置，比较时必须同时写明训练和测试条件，例如 Clean→Clean、Clean→Randomized。再核对任务范围、示教量和观测模态。

**易错**：只写 Randomized 分数不够；在随机化数据上训练，与只用 Clean 数据训练后跨分布测试，考察的能力不同。

**核验**：[RoboTwin 官方评测协议](https://robotwin-platform.github.io/leaderboard.html)。

</details>

<details class="qa qa-topic" id="q05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q05</b> · SimplerEnv 是什么基准？它怎样连接仿真与真机评测？</summary>

**答**：SimplerEnv 是针对真实机器人配置构建的操作策略仿真评测环境，包含抓放物体、开合抽屉等任务，目标是低成本估计真机策略表现。它通过视觉匹配和控制响应匹配，减少仿真与真实执行的差异；作者用成对的仿真和真机实验，检验策略表现及排序是否相关。

**易错**：它按真机条件搭建仿真，用来评估已有策略，不等于在仿真中训练后直接迁移真机；相关性只对已验证的设置成立。

**核验**：[SIMPLER 作者研究页](https://simpler-env.github.io/)。

</details>

<details class="qa qa-topic" id="q06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q06</b> · RoboCasa365 是什么基准？原子任务和组合任务有什么区别？</summary>

**答**：RoboCasa365 是面向通用机器人策略的厨房操作仿真基准，覆盖开关柜门、取放物品、烹饪准备和清洁等日常任务，强调多样厨房中的技能与任务组合。原子任务考单项技能，组合任务要求串联多个步骤；评测还区分训练中出现过的组合和未见组合。读榜单时要核对具体子集，不能把基准名称中的 365 当作每张榜单的测试题数。

**易错**：未见组合任务不必然意味着物体、厨房和基础技能都未见；泛化对象要逐项说明。

**核验**：[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)。

</details>

<details class="qa qa-topic" id="q07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q07</b> · BEHAVIOR-1K 是什么基准？它和桌面操作基准有何不同？</summary>

**答**：BEHAVIOR-1K 是以真实家庭需求为依据的长时序移动操作仿真基准，定义了整理、清洁、烹饪等一千类日常活动，并用 OmniGibson 支持丰富物体交互。相比桌面抓放，它更强调机器人在房间中移动、连续操作多个对象并满足完整任务目标，适合检验多阶段执行与恢复能力。

**易错**：基准的一千类活动不等于某届比赛全部测试一千题；还要核对比赛子集、机器人和允许的动作接口。

**核验**：[BEHAVIOR 官方文档](https://behavior.stanford.edu/)。

</details>

## §2 实验协议、复现与统计（8 题）

<details class="qa qa-topic" id="q08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q08</b> · 怎样根据研究目标选择 Benchmark 和 baseline？</summary>

**答**：先说清想验证哪项能力。研究动作生成，可先在固定数据和观测条件下比较 ACT、Diffusion Policy 或合适的 VLA；研究鲁棒性，选有受控扰动的任务；研究长任务，选多阶段或组合任务。主基准用于验证核心假设，再用另一类设置检验结论边界。baseline 应能回答同一个问题，并披露预训练、数据和算力差异。

**易错**：多跑榜单不能代替实验设计；强 baseline 和可解释的对照，比只挑容易出高分的任务更重要。

**核验**：[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)、[LIBERO-Plus 作者仓库](https://github.com/sylvestf/LIBERO-plus)、[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)。

</details>

<details class="qa qa-topic" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q09</b> · 零样本、任务微调、多任务训练与未见任务评测有什么区别？</summary>

**答**：零样本表示针对声明的测试任务或条件，没有额外示教或参数更新，必须说明零样本相对于什么。任务微调用目标任务数据更新模型；多任务训练联合使用多个任务数据；未见任务评测要求测试任务按明确规则从训练中留出。它们不是互斥标签，例如多任务训练后的模型也可以测试未见任务。

**易错**：测试初态未见不等于任务未见；只说 zero-shot 而不交代预训练覆盖和适应过程，无法判断泛化范围。

**核验**：[LIBERO 作者仓库](https://github.com/Lifelong-Robot-Learning/LIBERO)、[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)。

</details>

<details class="qa qa-topic" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q10</b> · 同一 Benchmark 上的两个成功率，什么条件下才可直接比较？</summary>

**答**：先核对任务版本、子集、初态、成功判据、时限和重试规则；再核对训练数据、预训练来源、单任务或多任务设置、相机与深度等输入；最后核对动作接口、控制频率和统计方式。若条件不同，分数仍可报告，但要列出差异并限定结论，不能把提升全部归因于模型结构。

**易错**：同名 Benchmark 不保证同一试卷；额外观测、更多训练数据或更长时限，都可能改变比较结论。

**核验**：[RoboTwin 官方评测协议](https://robotwin-platform.github.io/leaderboard.html)、[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)、[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)。

</details>

<details class="qa qa-topic" id="q11">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q11</b> · 复现成功率低于论文，应该怎样逐层排查？</summary>

**答**：先固定论文对应的代码、权重、依赖与环境资源版本，用官方配置跑通少量任务。再依次核对图像预处理、相机顺序、本体状态、动作反归一化、坐标系和夹爪约定；随后查动作块执行、控制频率、初始化等待、任务时限与终止条件。保留轨迹和逐任务结果，定位差距后一次只改一项。

**易错**：先确认输入、动作和评测协议一致，再考虑重新训练；不要靠改测试时限把分数调到论文附近。

**核验**：[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)、[LIBERO 作者仓库](https://github.com/Lifelong-Robot-Learning/LIBERO)、[RoboTwin 官方评测协议](https://robotwin-platform.github.io/leaderboard.html)。

</details>

<details class="qa qa-topic" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q12</b> · 成功率、任务进度和任务耗时应该怎样定义和汇总？</summary>

**答**：先按任务目标定义成败，并约定超时、碰撞、异常退出和重试的计数方式。任务进度可按预先规定的子目标及权重计分，与完整成功率分开报告。耗时要写清从何时开始、何时结束，用仿真时间还是实际经过时间，以及是否只统计成功回合。任务平均是先算各任务成功率再等权平均；试验平均是合并全部试验计算。各任务试验数相同时二者相同，不同时可能不同。

**易错**：平均方式和分母必须明确；只统计成功回合的速度，可能掩盖大量失败或超时。

**核验**：[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)、[BEHAVIOR 官方文档](https://behavior.stanford.edu/)。

</details>

<details class="qa qa-topic" id="q13">
<summary><span class="lv lv-l3">L3</span> <span class="freq">专题补充·非面经</span> <b>Q13</b> · 成功率从 90% 提升到 92%，怎样判断提升是否可靠？</summary>

**答**：先报告成功次数和总试验数，再看任务范围、训练种子与测试初态。90/100 与 92/100 仅相差两次成功，不能只凭点估计断言提升。可给单任务成功率计算 Wilson 区间，跨任务与训练种子的总体结果则按相应层级估计不确定性；同一批初态可做配对比较，报告差值区间。

**易错**：单个成功率区间是否重叠，不等于差异显著性检验；同一轨迹的多帧也不是独立试验。

**核验**：[NIST 比例置信区间](https://www.itl.nist.gov/div898/handbook/prc/section2/prc241.htm)、[Deep RL at the Edge of the Statistical Precipice](https://arxiv.org/abs/2108.13264)。

</details>

<details class="qa qa-topic" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q14</b> · 怎样设计泛化测试，并避免数据泄漏和测试集过拟合？</summary>

**答**：先指定要留出的对象：物体实例、布局、指令表达、场景或任务组合，再按相应单位划分数据。完整轨迹应属于同一划分，归一化统计只用训练集。用验证集选模型与超参数，测试集用于最终评估；若反复看测试结果改方案，应另留新的测试集。报告预训练数据可能与测试内容重合的情况。

**易错**：相邻帧随机切分会泄漏；新布局、新物体和新任务是不同维度，不能只用泛化一词概括。

**核验**：[LIBERO-Plus 作者仓库](https://github.com/sylvestf/LIBERO-plus)、[RoboCasa365 官方评测协议](https://robocasa.ai/leaderboard.html)、[LIBERO 作者仓库](https://github.com/Lifelong-Robot-Learning/LIBERO)、[scikit-learn 数据泄漏说明](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage)。

</details>

<details class="qa qa-topic" id="q15">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q15</b> · 怎样验证 VLA 真正在理解指令，而不是只看场景猜动作？</summary>

**答**：固定场景和初态，让同一批物体支持多个可执行任务，只改变指令要求的对象、顺序或空间关系，再检查动作是否随语义正确改变。另测同义改写和无关措辞变化，观察语义不变时是否稳定。可加入去掉指令或打乱指令的对照，逐类统计目标选择和任务成功情况。

**易错**：同义改写只测表达鲁棒性；场景里只有唯一可行动作时，高成功率不足以证明理解了指令。

**核验**：[LIBERO-Plus 作者仓库](https://github.com/sylvestf/LIBERO-plus)、[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)。

</details>

## §3 实时性、消融与真机验证（3 题）

<details class="qa qa-topic" id="q16">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q16</b> · 推理期间暂停仿真，会怎样影响实时性评测？</summary>

**答**：暂停时，机器人与物体不会在模型计算期间继续演化，因此成功率未充分暴露计算延迟引起的观测过期和动作滞后。应分别报告仿真控制时间、从开始到结束实际经过的时间和推理延迟，并在环境持续推进或显式注入延迟的设置下复测。还要说明动作块长度、策略调用频率、执行频率及超时处理。

**易错**：仿真步数少、离线推理吞吐高，都不直接代表真实闭环快；同步仿真仍可用于声明清楚的任务评测。

**核验**：[RTC 作者说明](https://www.pi.website/research/real_time_chunking)、[ROS 2 实时系统说明](https://design.ros2.org/articles/realtime_background.html)。

</details>

<details class="qa qa-topic" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q17</b> · 怎样设计消融，区分收益来自模型、数据还是更多计算？</summary>

**答**：先固定任务、划分、观测和评测协议，列出各方案的训练数据量、预训练来源、训练预算与推理预算。逐项改变模块或训练目标，保留完整模型和关键组合对照；若模块存在交互，再做组合消融。用多个随机种子重复训练并报告逐任务结果，同时说明等数据、等算力或等延迟比较各自回答什么问题。

**易错**：一次换主干、加数据又延长训练，无法单独证明结构有效；消融版本也需要合理调参。

**核验**：[OpenVLA-OFT 作者研究页](https://openvla-oft.github.io/)、[Deep RL at the Edge of the Statistical Precipice](https://arxiv.org/abs/2108.13264)。

</details>

<details class="qa qa-topic" id="q18">
<summary><span class="lv lv-l3">L3</span> <span class="freq">专题补充·非面经</span> <b>Q18</b> · 仿真分数提高后，怎样用有限真机预算验证收益？</summary>

**答**：按预先约定的代表任务、难例和扰动条件选取测试集，在相同硬件、标定和初态规则下比较新旧策略，交错安排执行顺序。记录成功率、耗时、碰撞、人工干预及失败原因，预留安全停止与复位时间。再检查仿真中的提升方向是否在真机上重现，若不一致，优先核对视觉、控制、接触和延迟差异。

**易错**：仿真排序可以提供线索，但需要在目标硬件与任务上验证；少量精选成功视频不能代替对照实验。

**核验**：[SIMPLER 作者研究页](https://simpler-env.github.io/)、[RTC 作者说明](https://www.pi.website/research/real_time_chunking)。

</details>


