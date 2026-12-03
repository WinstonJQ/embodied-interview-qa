# 附录 · 大模型控制机器人与具身 Agent

讨论大模型如何控制机器人，以及具身 Agent、Harness 和 RSI 的相关方法。

共 8 道问答。

[返回主册](../index.html)

---

## 决策模型与机器人应用

<details class="qa qa-frontier" id="f01">
<summary><span class="lv lv-l2">L2</span> <span class="freq">前沿拓展·非面经</span> <b>F01</b> · Jev／System One／RLCD 在公开资料中分别指什么？与 JEPA 有何区别？</summary>

**答**：TypeSafe 将 Jev 定位为首个 System One 模型：对给定状态和预定义问题按规定的格式返回决策，并给出各选项的概率。RLCD 是其公布的训练方法名称，意为面向校准决策的强化学习。Meta 的 JEPA 是联合嵌入预测架构，研究目标与接口均不同。

**易错**：名称相近不代表同一模型；官方未公开足以复现的 RLCD 损失、网络细节与训练数据，不能自行补写算法。

**参考资料**：[TypeSafe 原始公告](https://typesafe.ai/blog/introducing-system-one-models-and-jev)、[Meta I-JEPA 原始研究页](https://ai.meta.com/research/publications/self-supervised-learning-from-images-with-a-joint-embedding-predictive-architecture/)。


</details>

<details class="qa qa-frontier" id="f02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">前沿拓展·非面经</span> <b>F02</b> · RoboJEV 怎样让 Jev 控制机械臂？为什么不能只看 schema 和置信度验收？</summary>

**答**：RoboJEV 把 MuJoCo 的末端／物体位姿、夹爪与接触等特权结构化状态交给 TypeSafe Jev；先选意图，再选 XYZ 方向和夹爪指令，笛卡尔控制器负责执行，系统再根据仿真中的物理状态判断动作是否成功。schema 只约束输出形状；`confidence` 是概率分布集中度，校准也不保证当前动作成功。

**易错**：RoboJEV 的这个项目没有使用相机，也没有验证真机效果。它在等待 API 返回时暂停仿真，演示视频还省略了等待时间。Jev 另有实验性图像接口，两者要分清。

**参考资料**：[RoboJEV 作者仓库](https://github.com/lykycy123/RoboJEV)、[TypeSafe 入门文档](https://docs.typesafe.ai/introduction)、[概率校准说明](https://docs.typesafe.ai/introduction/machine-learning-primer)、[置信度说明](https://docs.typesafe.ai/confidence)、[实验性图像文档](https://docs.typesafe.ai/images)。


</details>

---

## 通用模型控制与 VLA 协作

<details class="qa qa-frontier" id="f03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">前沿拓展·非面经</span> <b>F03</b> · Astranomy 的 Direct、Agentic、Orchestrated 三种 Astra 机器人接口如何分工？</summary>

**答**：Direct 每次由 Astra 直接给末端／关节目标或轨迹段，不保留跨调用会话；Agentic 用持久会话保留交互历史并生成动作；Orchestrated 审阅动作模型的候选，可接受、修改或接管。动作段执行后再送新图像、机器人状态和反馈。模型推理耗时与底层控制频率应分别测量。

**易错**：报告中的 15 Hz 指仿真控制步频率。以成功回合为例，Direct 末端接口平均每次推理约需 18.56 秒，期间仿真暂停。两个数字衡量的是不同环节。

**参考资料**：[NVIDIA Astranomy 作者报告](https://research.nvidia.com/labs/srl/projects/astranomy/)。


</details>

<details class="qa qa-frontier" id="f04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">前沿拓展·非面经</span> <b>F04</b> · RoboDojo 的 Astra 演示能证明什么？为什么不能据此认定动态真机控制可靠？</summary>

**答**：RoboDojo 主评测是 42 个任务、2100 次仿真试验，说明模型在该动作接口和基准下能完成部分任务。作者只选了部分真机案例检查问题；作者因不合理或不安全动作及设备损伤中止正式真机协议。因此需另测推理等待期间的环境变化、接触扰动、安全停止与实际成功率。

**易错**：选出的真机片段不是完整真机基准；仿真任务成功也不能推出连续动态环境或硬件上的实时闭环可靠性。

**参考资料**：[RoboDojo Astra 原论文](https://arxiv.org/html/2609.24170v1)。


</details>

<details class="qa qa-frontier" id="f05">
<summary><span class="lv lv-l3">L3</span> <span class="freq">前沿拓展·非面经</span> <b>F05</b> · Astra＋VLA：候选轨迹审阅与 Python 原语编排有何不同？</summary>

**答**：银河通用研究先用经过任务微调的 π0.5 生成候选关节轨迹，Astra 选择沿用前段或用短末端动作局部覆盖。PyRUA-Lean 则由 Astra 写 Python cell，组合含冻结 VLA 的原语、检查中间结果并决定后续调用。前者改候选动作，后者编排可复用执行接口。

**易错**：银河通用结果是 RoboDojo 仿真子集；PyRUA 的无 VLA 扩展是另设实验，4B Coder 未在该设置测试。不能混成同一系统或泛化到真机。

**参考资料**：[银河通用候选轨迹研究](https://arxiv.org/html/2609.38537v1)、[PyRUA-Lean 原论文 v2](https://arxiv.org/html/2610.01939v2)。


</details>

---

## 具身 Agent、Harness 与 RSI

<details class="qa qa-frontier" id="f06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">前沿拓展·非面经</span> <b>F06</b> · 机器人怎样用传感器观测、执行工具和验收程序形成闭环？</summary>

**答**：Thea 每轮先读取最新的传感器观测，再让模型选择工具。工具执行后，运行框架会检查操作结果；Show-Harness 让 VLM 输出离散语义动作，再由本体解释器转成有工作空间限制的控制目标。二者均让模型动作经过执行层，并据后续观测继续决策；Thea 另设强制操作评价。

**易错**：模型说完成、工具返回成功或评价器给分都不能单独充当物理真值；不同论文的工具调用与语义动作接口也不能混写。

**参考资料**：[Thea 作者系统说明](https://eit-hai.github.io/thea/system.html)、[Show-Harness 原论文](https://arxiv.org/html/2609.10522v1)。


</details>

<details class="qa qa-frontier" id="f07">
<summary><span class="lv lv-l3">L3</span> <span class="freq">前沿拓展·非面经</span> <b>F07</b> · 具身 Agent 的 RSI 究竟在修改什么？</summary>

**答**：这里的 RSI 指递归自我改进。先区分系统改了什么，以及改动何时生效。RegenHarness 提议跨任务修订上下文、模板和路由等配置；COAP 由 coding agent 在开发期改共享代码，执行期冻结；EmbodiedEvo 继承代码技能和文字经验；ENPIRE 在人工协助建立任务接口后，还可改训练算法并更新策略权重。

**易错**：一次失败重试不等于跨任务改进；这里 RSI 是 Recursive Self-Improvement，运动模仿论文中的 RSI 也可指 Reference State Initialization。

**参考资料**：[RegenHarness 原论文](https://arxiv.org/html/2609.27612v1)、[COAP 原论文](https://arxiv.org/html/2610.12369v1)、[EmbodiedEvo 原论文](https://arxiv.org/html/2610.18867v1)、[ENPIRE 原论文](https://arxiv.org/html/2606.19980v1)、[Reference State Initialization 原论文](https://arxiv.org/abs/1907.11842)。


</details>

<details class="qa qa-frontier" id="f08">
<summary><span class="lv lv-l3">L3</span> <span class="freq">前沿拓展·非面经</span> <b>F08</b> · 怎样验证机器人 RSI 确实带来了改进，并排查性能退步和测试数据泄漏？</summary>

**答**：保留旧版，比较时固定或记录模型／策略版本与预算，使用独立验收指标；开发、选优、留出测试按任务与布局隔离，记录每次改动、失败和回滚，在新场景重复比较并单列真机验证。RegenHarness 提出版本门禁，尚未证明持续量化增益；COAP 的结果限于使用已知资产的仿真；ENPIRE 与 EmbodiedRSI 的真机证据限于各自配置的任务。

**易错**：验证集得分持续上升，还需用未见任务检验效果。EmbodiedRSI 的真机实验先用各任务的示范微调底层策略，再冻结参数，因此真机结果包含任务示范的贡献。

**参考资料**：[RegenHarness 原论文](https://arxiv.org/html/2609.27612v1)、[COAP 原论文](https://arxiv.org/html/2610.12369v1)、[ENPIRE 原论文](https://arxiv.org/html/2606.19980v1)、[EmbodiedRSI 原论文](https://arxiv.org/html/2610.10498v1)。


</details>
