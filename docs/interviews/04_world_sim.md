# 卷四 · 世界模型与仿真迁移

介绍世界模型如何帮助机器人学习，以及仿真与真机之间的差异该怎样处理。

共 35 道问答。

[返回主册](../index.html)

---

## 世界模型基础

<details class="qa" id="q01">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q01</b> · RSSM（循环状态空间模型）是什么？Dreamer 系列如何用它做想象训练？</summary>

**答**：RSSM（Recurrent State-Space Model，Hafner 2019 PlaNet）包含两条路径：
- **确定性路径** $h_t$（GRU 递归记忆）：保留长序列的历史信息
- **随机路径** $z_t$（随机隐变量：V1 用 Gaussian，V2/V3 用 Categorical 离散）：表达单步不确定性

两路拼接得到 latent state $(h_t, z_t)$。在训练时，$z_t$ 从观测中后验推断；在想象时，$z_t$ 从 RSSM 的先验中直接采样，无需真实环境交互。

**Dreamer 的想象训练**：世界模型在 latent 空间中前向 rollout 若干步，actor-critic 从这些想象轨迹中估计回报并更新策略。不同版本的策略梯度估计方法有所不同，节省多少真实交互取决于任务和对照算法。

**易错**：确定性部分负责传递历史，随机部分描述仅凭历史仍无法确定的变化。比较 RSSM 和普通单帧 VAE 时，先看模型是否显式建模时间。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q02</b> · PlaNet 是什么？和 Dreamer 的核心区别？RSSM 中确定性路径 + 随机路径分别起什么作用？</summary>

**答**：**PlaNet**（Hafner et al., 2019）是第一个用 RSSM 从像素做规划的模型。策略是**基于模型的规划**（CEM/随机射击搜索），在 latent 空间内采样动作序列、评估价值，选最优序列的第一步执行。

**与 Dreamer 的区别**：PlaNet 不学独立 actor，每步都要在线规划（慢）。Dreamer 额外学了 actor-critic，规划由 actor 网络内化，推理时直接运行一次策略网络，无需每步优化。

**两路的作用**：
- **确定性路径 $h_t$**（GRU）：跨步传递历史，提供给随机路径作上下文
- **随机路径 $z_t$**（随机隐变量）：建模单步观测的随机性/不确定性

**易错**：两种方法都学环境模型。PlaNet 在执行时搜索动作序列，Dreamer 则把大量模拟经验用于训练策略，执行时直接查询策略。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q03</b> · 什么是 latent imagination？Dreamer 如何在隐空间里学策略而不需要真实交互？</summary>

**答**：先用真实交互学出能预测后续状态、奖励等信息的世界模型，再从真实观测推断出的隐状态开始，让策略在模型中模拟若干步。价值网络估计这些模拟轨迹的回报，策略据此更新。模拟期间不必把每个状态还原成图像，也不必真的移动机器人。策略仍依赖真实经验来训练和校正世界模型。

**易错**：Dreamer 的 imagination 不是视频生成（不解码到像素），而是在 latent 向量空间中的前向传播；解码器只用于 RSSM 训练的重建损失。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q04</b> · model-based RL（Dreamer 类）和 model-free RL（PPO/SAC 类）在 sample efficiency 上的对比？</summary>

**答**：无模型方法直接用交互经验更新价值或策略。有模型方法多学一步环境如何变化，可以用同一批真实经验训练预测模型，再用模型模拟更多轨迹。真实交互昂贵时，这可能节省样本；不过每一步训练通常更耗算力，模型偏差也可能误导策略。应分别比较达到同一成功率所需的真实交互次数和实际训练时间。

**易错**：模拟一万步不等于采到一万步新的真实数据。报告样本效率时要说清统计的是实际交互还是模型预测。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q05</b> · MuZero 和 Dreamer 的核心区别？各自适合什么场景？</summary>

**答**：
| | Dreamer / PlaNet | MuZero |
|---|---|---|
| 观测重建 | **有**（解码器重建图像/状态） | **无**（decoder-free，隐式模型） |
| 规划方式 | Dreamer 用模拟轨迹训练策略，PlaNet 在每一步在线搜索动作序列 | MCTS（树搜索）+ 动力学网络 |
| 动作空间 | 连续为主 | 离散为主（board games / Atari） |
| 真机适用 | 强（连续控制，低采样数） | 弱（MCTS 开销大，实时性差） |
| 世界模型目标 | 最小化重建 + KL | 最小化 value/policy/reward 预测误差（价值等价原则） |

**关键差异**：MuZero 的世界模型不需要还原真实观测，只需要能做价值等价的预测（Schrittwieser 2020）；Dreamer 用重建损失保证世界模型学到有意义的 latent。

**适合场景**：MuZero → 离散决策、棋类、Atari；Dreamer → 连续控制、视觉机器人、仿真和真机。

**易错**：MuZero 不是更先进的 Dreamer，两者是不同范式；MuZero 的规划开销在实时连续控制中通常无法接受。

</details>

---

## Dreamer 系列进化

<details class="qa" id="q06">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×7</span> <b>Q06</b> · DreamerV3 相比 DreamerV1/V2 做了哪些改进？symlog 和 KL balancing 分别解决什么问题？</summary>

**答**：
- **V1**（2020 ICLR）：RSSM + 连续 latent + actor-critic 想象训练，首次像素级机器人控制
- **V2**（2021 ICLR）：离散 latent（Categorical 分布）+ KL balancing（α=0.8 偏先验），Atari 超人类
- **V3**（2023 Hafner，Nature 2025）：symlog 归一化 + free bits + 固定超参，7 类 domain 无需调参

**symlog 解决什么**：奖励尺度跨任务差异巨大，直接学习梯度不稳定。symlog(x) = sign(x)·ln(|x|+1) 压缩大值、线性化小值，稳定 reward/value 预测。

**KL balancing（α=0.8）解决什么**：若 posterior 和 prior 同等更新，prior 容易学得太简单。α=0.8 使更多梯度流向 prior，令其主动贴近 posterior，提升动力学预测质量。

**易错**：区分首次引入的机制和后续版本沿用的机制。例如 KL 的自由比特阈值早于 V3，不能只要在 V3 中出现就写成 V3 首创。

</details>

<details class="qa" id="q07">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q07</b> · DreamerV3 为什么能一套超参跨 7 大 domain？固定超参的背后是什么设计？</summary>

**答**：DreamerV3 的固定超参核心在于消除了**奖励尺度依赖**和**任务特定归一化**：

1. **symlog 统一奖励尺度**：不同任务奖励量级不一，symlog 压缩后 critic 和 actor 的学习率无需逐任务调整
2. **percentage-based value normalization**：用百分位数（5th / 95th）归一化 advantage，消除绝对数值的影响
3. **固定 KL free bits = 1 nat**：使 latent 既有足够信息量又不过度正则化，无需按任务调 β
4. **规模化鲁棒性**：模型够大（200M 参数），容量充足以应对不同 domain 的复杂性

**跨越的 7 类 domain**：Atari（离散）/ DMControl（连续）/ MineCraft（3D 探索）/ Crafter（多任务）/ DMLab（记忆） / BSuite（系统性测试）/ proprio state（低维）。

**易错**：固定超参不代表不需要训练更多步，不同任务环境步数仍有差异；固定的是**算法超参**，不是训练步数。

</details>

<details class="qa" id="q08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q08</b> · DayDreamer 实验说明了什么？世界模型是否能在真机上在线训练？</summary>

**答**：**DayDreamer**（Wu et al., CoRL 2022，UC Berkeley）是 Dreamer 的真机版本，关键结论：

- **四足行走从零学会**：Unitree A1 四足机器人从随机初始化出发，在**真机不重置**的情况下，约 **1 小时**内学会站立和行走（无需仿真、无需演示）
- **在线学习可行**：世界模型实时更新（边交互边训），策略在 latent imagination 中迭代，作者在四种真机上展示了在线学习；没有与相同平台、任务和预算对应的对照时，不报统一倍数
- **真机 adaptation**：学会走后 10 分钟内适应扰动（推动/地形变化）

**意义**：证明世界模型在真机上在线训练是可行的，不是只适合仿真；为无需 sim2real 的真机模型学习路线提供了可行 baseline。

**限制**：四足行走任务相对简单（无精细操作），高维操作任务在真机上的实时世界模型学习仍是开放问题。

**易错**：DayDreamer 不是不需要 sim2real的方案，而是不依赖仿真的替代方向；两条路线（sim2real 和真机在线学习）各有适用场景。

</details>

<details class="qa" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q09</b> · TD-MPC2 的隐式世界模型是什么概念？它和 DreamerV3 的 RSSM 有什么区别？</summary>

**答**：**TD-MPC2**（Hansen et al., ICLR 2024）的隐式世界模型（implicit world model）是 **decoder-free** 设计：

| | DreamerV3 | TD-MPC2 |
|---|---|---|
| 世界模型类型 | 显式（explicit）：有解码器，重建观测 | 隐式（implicit）：无解码器，不还原观测 |
| 训练信号 | 重建损失 + KL + reward 预测 | TD 误差 + reward + consistency loss |
| 规划方式 | 在模型想象轨迹上训练 actor 与 critic，DreamerV3 的 actor 采用带价值基线的 REINFORCE 估计 | MPC + CEM/MPPI（latent 空间规划） |
| 适用规模 | 较大模型（200M+） | 较小模型（1M~317M，多任务单权重） |
| 任务多样性 | 跨 7 大 domain | 104 任务，单套超参，包含操作和运动 |

**隐式的好处**：不需要重建观测，节省容量；用 SimNorm 归一化 latent，防止 latent 坍缩；decoder-free 使模型更轻量。

**易错**：TD-MPC2 没有用图像重建来训练解码器。要检查模型预测，可看它对后续奖励、价值和潜在状态的估计，不能把潜在状态直接当图像来读。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q10</b> · 世界模型用于 planning（MCTS/CEM/MPPI）的思路？MuZero 怎么做 planning？</summary>

**答**：世界模型能预测执行一串动作后的结果，规划器据此选动作。CEM 反复抽取动作序列，保留得分较高的样本来更新采样分布；MPPI 则按代价为多条候选轨迹加权。MuZero 学习表示、动力学、奖励与价值，在隐状态上做蒙特卡洛树搜索，用策略先验决定优先探索哪些分支，再把估值传回根节点。

**易错**：搜索阶段不用真的执行每个候选动作，不代表训练世界模型时也不需要数据。部署还要核对每次决策能分配多少搜索时间。

</details>

---

## Sim2Real 基础

<details class="qa" id="q11">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q11</b> · Sim2Real 中的 reality gap 主要来源有哪些？如何系统性解决？</summary>

**答**：可先按观测、动作执行和接触三个环节比较仿真与真机。相机看到的物体位置不同，先查标定、光照和遮挡；同一条关节指令的响应不同，查惯量、摩擦、驱动时延和限幅；只在抓稳或落脚时出错，再查表面材质、碰撞几何和接触模型。在测量基础上辨识参数，仍无法精确建模的因素可用随机化覆盖。

**易错**：并非所有 gap 都能靠 DR 覆盖；contact model 误差是硬性误差，DR 只是用分布包住，无法从根本消除接触力学的模拟误差。

</details>

<details class="qa" id="q12">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q12</b> · Domain Randomization（域随机化）是什么？为什么能缩小 reality gap？</summary>

**答**：**Domain Randomization（DR）**：在仿真训练时，将物理参数（摩擦、质量、关节刚度）和视觉参数（纹理、光照、相机位置）在预设范围内**随机采样**，迫使策略对参数变化保持鲁棒。

**为什么有效**：训练时改变参数，策略有机会学到在多种条件下都有效的动作。真机参数落在训练范围内有助于迁移，但如果接触模型或传感器本身有偏差，仍可能失败。

**两类 DR**：
- **物理 DR**：摩擦系数、关节阻尼、质量 → 应对动力学 gap
- **视觉 DR**：纹理贴图、光照强度、颜色扰动 → 应对渲染 gap（OpenAI dexterous hand 经典案例）

**关键超参**：随机化范围需要调，太窄覆盖不了真实，太宽任务太难导致训练不收敛。

**易错**：DR 不等于随机化越大越好；过大的随机范围会使任务变得无法学习（策略把大量训练时间花在极端条件上），需要 curriculum 逐步扩大范围。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q13</b> · Automatic Domain Randomization（ADR）是什么？比手动 DR 好在哪里？</summary>

**答**：人工域随机化要预先指定摩擦、质量等参数的范围。自动域随机化（ADR）专门在当前范围的边界测试策略：若处理某一端已经足够稳定，就向外扩展；若在边界持续失败，就暂时收窄。这样训练难度能随策略进展变化，但仍需定义成功指标、扩展步长和合理的参数上下限。

**易错**：ADR 不是一种新的随机化类型，而是一种**自动调整 DR 参数范围**的调度策略。

</details>

<details class="qa" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q14</b> · Domain Adaptation 和 Domain Randomization 是什么关系？Sim2Real 中各自的应用场景？</summary>

**答**：

| | Domain Randomization（DR） | Domain Adaptation（DA） |
|---|---|---|
| 时机 | 训练期间 | 取得目标域样本后，可在部署前适应，也可在测试时适应 |
| 思路 | 扩大 source domain 覆盖 target | 对齐 source 和 target 的分布 |
| 真实数据需求 | 不需要真实数据 | 需要少量真实数据（labeled or not） |
| 典型方法 | 随机化仿真参数 | DANN、MMD、GAN-based alignment |
| 部署场景 | zero-shot 迁移 | 有一定 real world 收集预算 |

**具身中的组合使用**：
- 先在随机化仿真中训练，再测直接部署到真机的成功率
- 再用少量真机数据微调，并用独立测试集检查收益
- 或用 sim-to-real 感知模块（视觉特征对齐）+ DR 策略组合

**易错**：DA 不是比 DR 更好的替代，两者互补；没有目标域样本时还可用物理建模、稳健控制等方法，有少量真实数据时 DA 是高效的补充。

</details>

<details class="qa" id="q15">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q15</b> · Digital Twin 在 sim2real 中的作用？与传统 DR 方法有什么区别？</summary>

**答**：**Digital Twin（数字孪生）**：对特定真实场景/机器人进行精确建模（几何、动力学、外观），使仿真尽量还原真实个体，目标是仿真精度高到不需要大范围 DR。

**和 DR 的对比**：

| | Digital Twin | Domain Randomization |
|---|---|---|
| 策略 | 精确仿真 → 减小 gap | 宽泛仿真 → 覆盖 gap |
| 构建成本 | 高（3D 扫描、系统辨识） | 低（随机化参数设范围） |
| 泛化性 | 绑定特定环境 | 泛化到更多场景 |
| 适合场景 | 工厂固定工位、已知机器人型号 | 多样化部署场景 |

**前沿融合**：用 3D Gaussian Splatting 快速构建数字孪生（分钟级），与 RL 训练流程结合；ManiSkill3 的数字孪生 RL 接口仍在开发中（WIP），是研究前沿方向。

**易错**：数字孪生能反映某台设备的细节，但设备会磨损，物体和光照也会变化。可围绕测得的参数继续随机化，并定期验证。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q16</b> · 仿真到真机的zero-shot transfer和fine-tuning transfer有何区别？哪种更常用？</summary>

**答**：
- **Zero-shot transfer**：仿真训练后**直接部署**到真机，无需真实数据；依赖 DR 或精确仿真覆盖真实分布。典型：ANYmal 四足行走（Lee 2020）、OpenAI dexterous hand（Andrychowicz 2020）。
- **Fine-tuning transfer**：仿真训练后用少量真实数据 fine-tune；真实环境数据几十到几千条即可显著提升成功率。典型：机械臂精细操作（夹夹手、拧瓶盖）。

**哪种更常用**：
- 步态策略可先在参数随机化后直接上机评估。若接触、执行器或时延超出训练范围，仍需重新辨识或适配。
- 灵巧操作（抓取/插针/翻转）→ **fine-tuning 更必要**，接触力精度要求高，仿真永远有残差

**实务建议**：先尝试 zero-shot，按任务所需的成功率和安全要求，判断是否值得收集真机数据微调；节省数据采集成本。

**易错**：fine-tuning 不等于从头在真机上训练（那是 online RL，成本高）；fine-tuning 的基础是仿真预训练，只需少量真实 step 微调。

</details>

---

## Teacher-Student / 自适应方法

<details class="qa" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q17</b> · Teacher-Student 框架在 sim2real 中怎么用？privileged observation 是什么？</summary>

**答**：教师策略在仿真中可以读取真实机器人难以直接测量的信息，例如地面摩擦或完整地形。学生只使用部署时可获得的关节、IMU 或相机观测，学习模仿教师动作，也可以学习预测教师使用的中间表示。把学生放回仿真运行并请教师为它遇到的状态补标签，有助于发现仅靠教师示范遗漏的情况。

**易错**：Teacher-Student 不是 knowledge distillation 的一般版本；特权观测是仿真专属的，不是从大模型蒸馏小模型；若 Student 观测与 Teacher 动作之间信息量差距太大，蒸馏也会失败。

</details>

<details class="qa" id="q18">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q18</b> · RMA（Rapid Motor Adaptation）的核心思路是什么？为什么比纯 DR 更鲁棒？</summary>

**答**：**RMA**（Kumar et al., RSS 2021）= Teacher-Student + 在线自适应模块，两阶段训练：

- **Phase 1（仿真）**：训练 base policy（输入 proprio + extrinsics 向量 $e$，$e$ 编码地形/摩擦等特权信息）+ extrinsics encoder
- **Phase 2**：冻结 base policy，训 adaptation module：用历史本体感觉序列（IMU/关节角）预测 $\hat{e} \approx e$

**真机部署**：adaptation module 实时估计 $\hat{e}$，base policy 用 $\hat{e}$ 适应未知环境，无需外感传感器。

**比纯 DR 更鲁棒**：DR 是被动覆盖，策略不知当前处于哪种环境；RMA 是主动适应，根据历史本体感觉动态估计当前参数，策略能感知到地形变化。

**易错**：从本体感觉历史推断的是对控制有用的环境表示。不同地面可能留下相近信号，因此仍要实测未见条件下的适应能力。

</details>

<details class="qa" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q19</b> · curriculum learning 在 sim2real 中怎么用？常见 curriculum 设计策略有哪些？</summary>

**答**：**Curriculum Learning（课程学习）**：从简单任务/环境逐步加难，让策略稳定收敛，避免直接在全难度下训练失败。

**在 Sim2Real 中的常见 Curriculum 策略**：

1. **地形 Curriculum**（运动控制）：从平地开始 → 加坡度 → 加台阶 → 加随机不规则地形。Isaac Lab 标配地形课程。
2. **随机化范围 Curriculum**（DR Curriculum）：DR 范围从窄到宽逐步扩展；ADR 本质上是自动化的 DR curriculum
3. **任务难度 Curriculum**（操作）：从接近成功位置开始 → 逐步增大初始距离；从固定目标 → 随机目标位置
4. **奖励塑造 Curriculum**（dense → sparse）：初期用稠密奖励引导，后期切换稀疏奖励增强泛化

**何时用**：策略在完整难度下无法启动时（cold start）；或 DR 范围过大导致训练崩溃时。

**易错**：提高难度时保留部分简单任务，便于检查是否遗忘。课程主要解决策略初期难以取得成功的问题，最终表现仍要单独测量。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q20</b> · 什么是 system identification（系统辨识）？如何与 DR 结合？</summary>

**答**：**System Identification（系统辨识，SysID）**：用真实机器人数据（如施加已知力矩后测量关节角度轨迹）估计物理模型参数（质量、惯量、摩擦、阻尼），使仿真参数尽量接近真实值。

**与 DR 的结合（标准实践）**：
1. 用 SysID 找到最优估计参数 $\theta^*$（均值）
2. 以 $\theta^*$ 为中心，在 ±uncertainty 范围内做 DR
3. 这样 DR 的覆盖是**有根据的分布**，不是盲猜范围

**好处**：DR 范围精准，不会过宽（浪费训练容量）也不会过窄（漏掉真实参数）。

**常见 SysID 方法**：最小二乘辨识（线性系统）/ 贝叶斯辨识（给出后验分布，直接指导 DR 范围）/ RMA 风格的在线辨识。

**易错**：系统辨识可以离线做，也可以在运行时持续更新参数。设备磨损或负载改变后，应重新检验原来的估计；RMA 等在线自适应方法是 SysID 的动态替代，无需离线标定步骤。

</details>

---

## 仿真器选型与工程

<details class="qa" id="q21">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q21</b> · Isaac Gym 和 Isaac Lab 的关系？与 MuJoCo 在仿真精度/速度上的对比？</summary>

**答**：Isaac Gym 提供基于 GPU 的并行物理仿真和强化学习接口。NVIDIA 后续把相关工作迁移到基于 Isaac Sim 的 Isaac Lab，后者还提供场景、传感器和任务管理工具。MuJoCo 同样可用于机器人控制研究，可以选择原生 CPU 实现或适用的加速后端。

**易错**：跨引擎比较要对齐时间步长、求解迭代、碰撞几何、传感器和并行环境数。速度可用每秒仿真步数衡量；接触质量要针对任务检验，例如着地冲量、穿透程度及与实测轨迹的偏差。

</details>

<details class="qa" id="q22">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q22</b> · MuJoCo、PyBullet、SAPIEN、Genesis 的特点对比？各自适合什么场景？</summary>

**答**：选仿真器要先看任务需要什么。MuJoCo 常用于刚体动力学和控制研究；PyBullet 便于快速搭建基础原型；SAPIEN 提供适合门、抽屉等关节物体的工具，也是 ManiSkill 的基础；Genesis 提供多种物理后端。比较时用同一机器人、场景、时间步和传感器设置，并同时检查吞吐与运动误差。

**易错**：宣传中的每秒仿真步数可能来自不同硬件、场景或并行数。不能把纯物理吞吐直接当成含相机渲染的训练速度。

</details>

<details class="qa" id="q23">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q23</b> · GPU 并行仿真（tensorized envs）的原理和关键优势？</summary>

**答**：**GPU 并行仿真**：将 N 个独立仿真环境的物理状态张量化，通过 GPU 的 SIMD（单指令多数据）并行架构同时计算 N 个环境的物理步。

**核心原理**：
- 所有 env 的物理状态（关节角、速度、接触力）打包为 [N, D] 的 GPU 张量
- 物理引擎（PhysX / JAX MuJoCo）在 GPU 上一次前向计算 N 个 env
- RL 的 policy 网络也在 GPU 上批量推断，无 CPU-GPU 数据传输瓶颈

**关键优势**：
- 吞吐量：Isaac Lab 单卡 4090 可跑 4096 个 ANYmal env，实际吞吐取决于场景复杂度、传感器配置和硬件
- 数据去相关：并行 env 采样多样轨迹，减少 on-policy 算法的 variance
- 训练时间：并行采样可提高吞吐，是否更快达到目标回报还取决于更新频率、批量大小与策略利用样本的效率。

**注意**：GPU env 数量不能无限增大。内存受限（128 env 约 3.5 GB GPU 内存，ManiSkill3 测试）；并行环境数会影响批量大小和采样分布，但不必然增大更新步幅。

**易错**：GPU 并行仿真不等于仿真精度更高，速度和精度是不同维度；PhysX 为了速度做了精度妥协，精细接触任务仍需 MuJoCo。

</details>

<details class="qa" id="q24">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q24</b> · URDF / MJCF / USD 三种机器人描述格式的区别？各仿真器对它们的支持情况？</summary>

**答**：

| 格式 | 来源 | 核心特点 | 适用场景 |
|---|---|---|---|
| **URDF** | ROS | XML 树形链结构；不支持 loop closure；无物理材质细节 | ROS / PyBullet / 快速原型 |
| **MJCF** | MuJoCo | 功能丰富（接触参数、肌腱、equality 约束），支持闭链 | MuJoCo 精细仿真、控制研究 |
| **USD** | Pixar / NVIDIA | 场景层级管理，支持传感器/光照/动态物体，工业级扩展 | Isaac Sim / Isaac Lab / 大规模渲染 |

**转换**：URDF → USD（Isaac Lab 官方工具）；URDF → MJCF（dm_control 工具）；信息量不同，转换有损失。

**选型**：学术研究 → URDF；精细操作 → MJCF；大规模 GPU 训练/渲染 → USD。

**易错**：URDF 不支持闭链（loop closure），平行四杆等机构必须用 MJCF 的 equality 约束；直接用 URDF 会出现关节约束错误。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q25</b> · 仿真器的接触/碰撞模型（contact model）对 sim2real 的影响？为什么抓取任务难做？</summary>

**答**：两个物体能否抓稳，既取决于摩擦系数，也取决于接触位置、力的分布和表面形变。仿真常用简化几何和有限的接触点近似这些因素。一处倒角或一层软垫的误差，可能让仿真里抓稳的物体在真机上滑落。可逐项对照夹持力、接触位置和滑移，用测量校正参数，再用闭环力觉或少量真机数据验证。

**易错**：在相同物体、夹持力和运动轨迹下，对比仿真与真机的滑移、接触力和抓取成功率，再决定求解器与参数是否适用。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q26</b> · ManiSkill 和 Isaac Lab 的 GPU 并行能力对比？哪个适合操作任务训练？</summary>

**答**：

| | ManiSkill3（SAPIEN/Vulkan） | Isaac Lab（Isaac Sim/PhysX） |
|---|---|---|
| 物理引擎 | SAPIEN（基于 PhysX 5 + Vulkan） | PhysX（NVIDIA 官方） |
| 128 env GPU 内存 | **3.5 GB** | 14.1 GB |
| 并行渲染 | 原生支持，速度极快 | 支持但资源占用高 |
| 操作任务丰富度 | 12+ 类操作域，human-artist 设计场景 | 操作任务少，步态类为主 |
| 学习框架集成 | RL + IL，直接支持视觉 obs RL | RL 为主 |
| 开源程度 | 完全开源 | Isaac Lab 开源，Isaac Sim 应用源码已公开，底层组件单独核对许可 |

**结论**：
- 操作任务（抓取/灵巧操作/移动操作）→ **ManiSkill3 更合适**（内存效率高、操作任务丰富、可从视觉训练）
- 步态/人形运动 → **Isaac Lab 更合适**（四足/双足步态生态更完整，官方 ANYmal/G1 模板）

**易错**：显存占用和仿真速度必须对应同一场景配置。比较操作系统的训练成本时，还要算相机渲染、观测处理和策略推理。

</details>

---

## 具身 Sim2Real 实战

<details class="qa" id="q27">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q27</b> · 人形机器人 sim2real 面临哪些特有挑战？和四足机器人 sim2real 有何不同？</summary>

**答**：两者都面对接触、执行器、时延和状态估计误差。人形常多出双足平衡、上肢负载与全身协调，摔倒风险和接触模式也更复杂；但自由度、稳定裕度及控制量取决于具体本体和步态。先校准执行器与时序，再结合参数辨识、域随机化、特权训练/学生蒸馏和真机分阶段测试。

**易错**：不能用固定自由度、接触点数或误差1厘米就摔倒概括所有平台；四足腾空和动态步态也有显著平衡挑战。

**参考资料**：[VIRAL 原论文](https://arxiv.org/abs/2511.15200)、[快速腿足学习原论文](https://proceedings.mlr.press/v164/rudin22a/rudin22a.pdf)。

</details>

<details class="qa" id="q28">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q28</b> · 操作任务的 sim2real（抓取/插针/双臂）和运动控制的 sim2real 有何核心区别？</summary>

**答**：两类任务都依赖动力学、接触、感知与执行器建模，但权重随任务变化。行走侧重平衡、足地接触和扰动恢复；抓取、插接等常更敏感于物体几何、摩擦、遮挡和接触状态。分别检查视觉与动力学 gap，用标定、随机化、闭环感知/力控及必要的真机数据验证修正。

**易错**：运动控制的 gap 并未被域随机化普遍解决，操作也并非总要真机微调；是否 zero-shot 只能依具体任务与保留测试结果判断。

**参考资料**：[VIRAL 原论文](https://arxiv.org/abs/2511.15200)、[动力学随机化原论文](https://arxiv.org/abs/1710.06537)。

</details>

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q29</b> · Genie / 视频生成世界模型和具身智能的关联？它能否直接作为机器人 policy？</summary>

**答**：视频世界模型预测动作或交互条件下的后续观测，可作为训练环境、想象 rollout 或规划的组成部分。Genie 3 官方展示的是可交互生成环境，视觉帧率不是机器人控制频率。成为机器人策略仍需定义观测、目标、动作接口和决策规则，验证物理一致性、时延与迁移。

**易错**：世界模型与策略是不同角色，但可以联合构建；不能由能生成视频推出能控关节，也不能断言所有视频模型永远不能参与策略。π0 的动作专家本身不是视频世界模型。

**参考资料**：[Genie 3 官方说明](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/)、[DreamerV3 原论文](https://arxiv.org/abs/2301.04104)。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q30</b> · JEPA（Joint-Embedding Predictive Architecture）和 Dreamer 世界模型的差异？</summary>

**答**：JEPA 是预测目标表征的架构原则。V-JEPA 2 先从无动作视频学习特征预测；其动作条件版本 V-JEPA 2-AC 再利用机器人交互数据学习动作对潜在状态的影响，可用于目标导向规划。Dreamer 则从带动作与奖励的交互数据学习潜在动力学，通过想象轨迹训练行为策略；常见 RSSM 配有观测解码与奖励预测。

**易错**：应区分无动作预训练与动作条件后训练；不能把所有 JEPA 都写成只能间接控制，也不能把 latent planning 与 Dreamer 的想象 actor 训练混为一谈。

**参考资料**：[V-JEPA 2 原论文](https://arxiv.org/abs/2506.09985)、[DreamerV3 原论文](https://arxiv.org/abs/2301.04104)。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q31</b> · TD-MPC 的 temporal difference + MPC 是如何结合的？和纯 MPC 有何区别？</summary>

**答**：**TD-MPC**（Hansen et al., 2022；TD-MPC2 ICLR 2024）结合 TD 学 value 和 MPC 做规划：

**TD 部分**：学 latent 动力学 $z_{t+1}=f(z_t,a_t)$、Q 函数（TD 误差监督）、reward 预测；TD-MPC2 引入了 SimNorm，原版 TD-MPC 不应混写为使用相同归一化。

**MPC 部分**：每步用 CEM 在 latent 空间搜索 H 步最优序列，序列末端价值用学到的 Q 评估（解决纯 MPC 只看 H 步的近视问题）；选第一步执行，下步重规划。

**与纯 MPC 的区别**：常规 MPC 也可以使用近似模型和终端代价。TD-MPC 的特点是从数据学习隐空间动力学和终端价值，用短期搜索结合长期回报估计来选动作。

**易错**：TD-MPC2 是 decoder-free（不重建观测），latent 只对 TD/reward 预测有意义，不是可视化状态；和 Dreamer 的重建式 latent 本质不同。

</details>

---

## 备选题

<details class="qa" id="n2">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N2</b> · V-JEPA 2 的预测目标是什么？和 Dreamer 的 reconstruction loss 有何区别？</summary>

**答**：**V-JEPA 2**（Meta，2025，100 万小时视频预训练）的预测目标是**遮挡区域的 patch 特征向量**，而非像素值：给定上下文帧（部分可见），预测被遮挡 patch 的 encoder 输出（在 feature space 中预测，而非 pixel space）。

**与 Dreamer 重建损失的区别**：
- Dreamer：decoder 将 latent 解码回像素，优化像素级 MSE；学的是能还原图像的 latent
- V-JEPA 2：predictor 在特征空间预测目标特征，无像素解码器；学的是能预测遮挡部分特征的表征

**V-JEPA 2 的优势**：避免了像素级重建的高频细节（噪声）干扰，表征质量更高；可直接迁移到 action-conditioned 场景进行下游操作策略学习。

**易错**：V-JEPA 不等于 JEPA（后者是架构原则），V-JEPA 是视频版本；V-JEPA 2 是 2025 年的更新版，加入了更多 embodied 相关任务评估。

</details>

<details class="qa" id="n3">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N3</b> · 仿真器中的 actuator 模型如何影响 sim2real？PD/torque 控制的选择？</summary>

**答**：**Actuator 模型**是 sim2real 中常被忽视的 gap 来源。仿真默认理想执行器（无延迟、无摩擦、线性响应），但真实电机有：电机动态延迟（约 3-10ms）、齿轮传动间隙（backlash）、热效应、电流饱和。

**PD vs Torque 控制的选择**：
- **PD 控制**：给定关节位置或速度目标，由底层控制器生成力矩。迁移到真机时仍要检查控制增益、电机延迟、限幅和摩擦。
- **Torque 控制**（精细操作）：直接输出关节力矩，完全暴露电机动态，gap 大但控制精度高

**实务建议**：步态控制（四足/人形）优选 PD 控制（配合适当 Kp/Kd 随机化）；精细操作优选 torque 控制 + 执行器延迟建模。

**易错**：位置环也受驱动时延和力矩上限影响。选择控制接口前，先看真机实际允许下发什么指令，再让仿真尽量复现这条链路。

</details>

<details class="qa" id="n4">
<summary><span class="lv lv-l1">L1</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N4</b> · Habitat 3.0 / SAPIEN 的应用场景？和 Isaac Lab 的定位有什么不同？</summary>

**答**：
- **Habitat 3.0**（Meta AI）：室内场景导航和人机协作仿真，强调**高真实感室内环境**（PhotoAugmented 渲染）；特色是社交导航（机器人与人协作）和语义导航任务；GPU 并行有限，主打感知-导航研究。
- **SAPIEN**（清华/斯坦福）：基于 PhysX 的关节物体仿真，提供大量**可关节化物体数据集**（PartNet-Mobility）；ManiSkill 基于 SAPIEN 构建；擅长门、抽屉、开关等关节操作任务。
- **Isaac Lab**：NVIDIA Omniverse 生态，专注**大规模 GPU 并行 RL**，四足/人形步态完整工具链；场景真实感高（USD/Omniverse 渲染）；操作任务相对较少。

**定位总结**：Habitat → 室内导航/人机协作；SAPIEN/ManiSkill → 关节物体操作；Isaac Lab → 大规模步态/运动 RL；MuJoCo → 学术控制基准。

**易错**：SAPIEN 和 ManiSkill 是不同层级。SAPIEN 是物理引擎层，ManiSkill3 是在 SAPIEN 上构建的任务基准框架，不要混淆。

</details>

<details class="qa" id="n5">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N5</b> · 世界模型的model error accumulation（模型误差累积）如何缓解？</summary>

**答**：**模型误差累积**：世界模型在 latent 空间的 H 步前向展开中，每步误差叠加，H 步后 latent 偏离真实状态越来越远，导致 imagination 训出的策略在真实环境中失效。

**缓解策略**：
1. **短 imagination horizon**：Dreamer 实务 H=15，不宜太长（合适的展开长度取决于模型误差、任务和价值估计，需要实验选择）
2. **不确定性感知**：对模型输出的不确定性加权，高不确定区域不做更新或降低学习率
3. **frequent model refresh**：每 N 个真实 step 后重新训世界模型，对齐当前策略的分布
4. **ensemble**：多个世界模型取平均，降低单模型 bias
5. **latent 正则化（SimNorm / free bits）**：防止 latent 随时间漂移

**与 offline RL 对比**：offline RL 中的 OOD 问题类似。策略迭代后访问的状态超出数据分布，解法都是保守更新 + 不确定性罚项。

**易错**：加大 H 不能提升 imagination 质量，只会加剧误差累积；增大 H 需要配合更好的世界模型质量（更多真实数据）。

</details>

---

*题库维护：可查 [具身智能面试题库主页](../index.html) 访问其他分册。*
