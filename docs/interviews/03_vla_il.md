# 卷三 · VLA 与模仿学习

从行为克隆到 VLA，整理动作生成、快慢系统，以及训练和真机部署中的常见问题。

共 80 道问答，其中 9 道手撕题。

[返回主册](../index.html)

---

## 模仿学习理论基础

<details class="qa" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×12</span> <b>Q01</b> · Behavior Cloning（BC）是什么？为什么会有 covariate shift？怎么缓解？</summary>

**答**：BC 用专家示教做监督学习，拟合给定观测下的动作。部署时策略偏离专家轨迹，会访问训练覆盖不足的状态，误差可能继续放大，这就是策略诱导的分布偏移。可用 DAgger 查询策略访问态的专家动作，补充恢复与失败数据，提高场景覆盖，并结合反馈重规划。动作块有助于时间一致性，但不是解决分布偏移的保证。

**易错**：单步监督误差小不保证长程成功；DAgger 的效果依赖专家查询和学习条件，不能简单说它几乎消除所有偏移。

**参考资料**：[DAgger 原论文](https://proceedings.mlr.press/v15/ross11a.html)。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×11</span> <b>Q02</b> · BC、DAgger、GAIL、IRL 的区别与适用场景？</summary>

**答**：BC 直接用专家的观测与动作训练策略，适合已有示教的任务。DAgger 让策略实际运行，请专家给它访问的新状态补动作，适合可以反复查询专家的场景。GAIL 用判别器区分专家与策略的行为，再把判别信号用于强化学习。逆强化学习则从示教推断奖励，用于研究什么目标能解释专家行为；同一行为可能对应多种奖励。

**易错**：DAgger 不是 BC 的训练 trick，是要持续访问专家；GAIL 训练不稳（GAN 通病），机器人上较少用。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q03</b> · DDPG / PPO / TD3 / SAC 的区别？哪些更适合机器人连续控制？</summary>

**答**：DDPG 和 TD3 用确定性策略生成连续动作，并通过经验回放复用数据。TD3 用两个价值网络缓解高估，还会延迟更新策略并平滑训练目标。SAC 同样能复用数据，但策略本身是随机的，目标中还含有熵项。PPO 通常用最近一批轨迹更新，容易配合并行仿真。选择时先看真机交互成本、是否已有可复用的数据，以及策略的动作概率能否计算。

**易错**：不能仅凭模型是 VLA 就选 PPO。若只有专家示教、没有可靠奖励或采样流程，行为克隆往往更容易建立基线。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q04</b> · Mobile ALOHA 怎么解决移动 + 双臂协同？它和静态 ALOHA 的数据怎么联合训练？</summary>

**答**：Mobile ALOHA 在双臂系统上加入移动底盘和全身遥操作接口，同步记录移动与操作示教；策略可联合预测手臂、夹爪和底盘动作。训练时将移动任务数据与静态 ALOHA 数据混合，利用后者的操作经验提高数据效率。原论文以每任务 50 条移动示教评估，收益随任务与方法变化。

**易错**：不能把论文不同任务汇总成统一30% 提升到 90%；动作维数须先说明是关节加夹爪还是仅机械自由度。

**参考资料**：[Mobile ALOHA 作者页](https://mobile-aloha.github.io/)。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q05</b> · 解释 Markov 性质，为什么 RL 假设 MDP？POMDP 是怎么扩展的？</summary>

**答**：**Markov 性质**：$P(s_{t+1} \mid s_t, a_t, s_{<t}, a_{<t}) = P(s_{t+1} \mid s_t, a_t)$，即下一状态只依赖当前 $(s, a)$，与历史无关。

**MDP**：$\langle S, A, P, R, \gamma \rangle$，假设 **fully observable**（agent 看到的就是真实 state）；Bellman 方程可解，DP/RL 算法都依赖它。

**POMDP**：加观测函数 $O$，agent 收到 $o_t = O(s_t)$ 而非真实 $s_t$；用 **belief state** $b_t = P(s_t \mid o_{\leq t}, a_{<t})$ 替代 $s_t$，或用 RNN/Transformer 编码历史。

**机器人现实**：几乎都是 POMDP（相机有限视野、力觉噪声、遮挡）；这是为什么 VLA 多用 history 帧 + 序列模型，而非单帧。

**易错**：POMDP 不等于不能 RL，只是要换 belief 或 history-conditioning。

</details>

<details class="qa" id="q06">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q06</b> · 值迭代和策略迭代的区别？最优值函数为什么直接对应最优策略？</summary>

**答**：
- **值迭代（VI）**：反复迭代 $V_{k+1}(s) = \max_a [R(s,a) + \gamma \mathbb{E}_{s'} V_k(s')]$ 直到收敛 $V^*$，最后 $\pi^*(s) = \arg\max_a Q^*(s, a)$。
- **策略迭代（PI）**：两步交替：① **评估**：解线性方程组求 $V^\pi$；② **改进**：$\pi'(s) = \arg\max_a Q^\pi(s, a)$。

**区别**：VI 每步只做局部 max + 一步 lookahead，便宜但需更多迭代；PI 每步评估完整 $V^\pi$，贵但收敛步数少。两者都收敛到 $V^*$。

**最优值 → 最优策略**：定义 $\pi^*(s) = \arg\max_a [R(s,a) + \gamma \,\mathbb{E}_{s' \sim P(\cdot \mid s,a)}\, V^*(s')]$，由 Bellman 最优方程，这就是 greedy w.r.t. $V^*$；已知环境模型和 $V^*$ 时，可据此选出最优动作。

**易错**：PI 的评估步在状态多时需要近似（GPI 即 partial PI）；值迭代对模型转移作期望，Q-learning 使用采样转移更新动作价值；扩大状态空间不会让前者自动变成后者。

</details>

<details class="qa" id="q07">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q07</b> · model-based RL 和 model-free RL 的区别？哪种更适合 sample-expensive 的真机训练？</summary>

**答**：无模型方法直接学习策略或价值函数，例如 PPO 和 SAC。有模型方法还会学习或使用环境动力学，可用它比较候选动作，也可像 Dreamer 那样用预测轨迹训练策略。真机采样昂贵时，复用预测轨迹可能节省交互；遇到复杂接触或长时预测误差时，也可能误导策略。应同时比较真实交互次数、计算开销和闭环成功率。

**易错**：Dreamer 不是 model-free，是 model-based + latent dynamics + imagination。

</details>

<details class="qa" id="q08">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q08</b> · GAE（Generalized Advantage Estimation）是什么？PPO 如何使用它，还能用什么替代？</summary>

**答**：**GAE** 是 advantage 估计器，在 high-variance MC 和 high-bias TD 之间用 $\lambda$ 插值：

$$\hat{A}_t^{\text{GAE}(\gamma, \lambda)} = \sum_{l=0}^\infty (\gamma\lambda)^l \delta_{t+l}, \quad \delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$$

- $\lambda=1$：纯 MC，方差大、无 bias；
- $\lambda=0$：纯 TD，方差小、有 bias；
- 实务 $\lambda \approx 0.95$, $\gamma \approx 0.99$ 是常见设置，具体取值需验证。

**PPO 离不开**：PPO 的目标是 $\mathbb{E}[\min(r_t \hat{A}_t, \text{clip}(r_t, 1\pm\epsilon)\hat{A}_t)]$，**没有 $\hat{A}$ 就没有 PPO**。GAE 给 $\hat{A}$ 提供低方差估计，是 PPO 在机器人/RLHF 上稳定收敛的关键。

**易错**：GAE 不是PPO 专属，TRPO / A3C 都能用；但 PPO clip + GAE 是最常见组合。

</details>

---

## VLA 模型架构时间线

<details class="qa" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×15</span> <b>Q09</b> · OpenVLA 与 RT-2 在架构上有哪些不同？怎样解释两者在论文评测中的成绩差异？</summary>

**答**：OpenVLA 用 SigLIP 与 DINOv2 提取视觉特征，再接 Llama-2 语言主干。RT-2 则以 PaLI-X 或 PaLM-E 等视觉语言模型为基础，用机器人轨迹和视觉语言数据联合微调。两类方法都能把离散动作写成模型可生成的序列，但字段和词表的映射约定并不完全一样。比较分数时还应核对数据、机器人与任务。

**易错**：比较结果取决于具体任务和训练条件。某组测试上的领先不能直接推广到零样本新任务。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q10</b> · RT-2 是怎么把动作编码成 token 的？为什么这种动作即文本 token方案有效但效率不高？</summary>

**答**：RT-2 将动作表示为八个离散字段：结束标志、末端三维平移、三维旋转和夹爪；连续量按范围量化为 256 档，再以模型可输出的 token 序列表示，与视觉语言任务联合微调。好处是复用 VLM 的语义知识与序列建模能力；代价是逐 token 生成带来的延迟，以及动作量化误差。具体 token 映射随 VLM 实现而异。

**易错**：RT-2 的八字段含结束标志；不要与 OpenVLA 常见的七维动作及词表映射混为一谈，也不能由 256 档推出某类插针任务必然失败。

**参考资料**：[RT-2 原论文](https://arxiv.org/html/2307.15818)。

</details>

<details class="qa" id="q11">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×8</span> <b>Q11</b> · π0、π0.5、π0.6／π*0.6 的差异是什么？KI 与 RECAP 怎样区分？</summary>

**答**：π0 结合预训练 VLM 与 flow 动作专家；π0.5 侧重多源联合训练和开放场景泛化。π0.6 是后续基座，π*0.6 使用 RECAP，从示教、自主执行和人工纠正数据中做优势条件策略学习。KI 是控制连续动作专家梯度对 VLM 影响的训练方法，不等于完全冻结主干。π0.7 的官方发布日期是 2026-04-16，强调多样条件与组合泛化。

**易错**：不能把 π0.6 基座与 π*0.6／RECAP 等同，也不能把优势条件化简写成高质量 token 加权；版本能力须按各自原文与实验设置说明。

**参考资料**：[KI 原论文](https://arxiv.org/abs/2505.23705)、[RECAP 原论文](https://arxiv.org/abs/2511.14759)、[π0.7 官方说明](https://www.pi.website/blog/pi07)。

</details>

<details class="qa" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q12</b> · RDT-1B、Octo、GR00T-N1 都是 VLA，它们的动作头分别长什么样？哪种结构更重？</summary>

**答**：RDT 把较大的 Transformer 用作去噪网络，反复更新整段动作。Octo 先用主干编码观测，再由较小的扩散动作头生成动作。GR00T N1 则把视觉语言理解和连续动作生成分给主干与动作专家。比较开销时要说明统计的是整个模型还是动作头，还要算清一次生成要调用动作头几次。

**易错**：动作头参数较少，并不直接等于整套系统延迟较低。视觉编码、动作块长度和采样步数都会影响实测结果。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q13</b> · FAST tokenizer 怎么结合 DCT 与 BPE？动作压缩率和推理加速是一回事吗？</summary>

**答**：先归一化动作块，对各动作维的时间序列做 DCT，缩放并量化系数，按频率顺序展开，再用针对动作系数训练的 BPE 压缩重复模式。它利用动作的时间相关性，使自回归模型用较少 token 表达整段动作。作者报告典型每块 30–60 token；压缩率、失真和速度取决于数据、块长及实现。

**易错**：论文的最高约 5 倍是训练加速；不能写成固定 5–10 倍推理加速，作者明确指出 π0-FAST 的 AR 推理比原 π0 的 flow 解码慢。

**参考资料**：[FAST 作者说明](https://www.pi.website/research/fast)。

</details>

<details class="qa" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q14</b> · OpenVLA 如何把动作离散化为 256 个 bin？量化和动作解码有哪些局限？</summary>

**答**：OpenVLA 将七维动作各自按训练数据的分位数范围归一化，再划分为 256 档，映射到动作 token，使用条件自回归分布训练。局限包括量化分辨率、超范围截断，以及连续动作块需要较多串行 token。量化误差须结合动作量程、控制接口和闭环容差评估；可比较连续动作头或压缩动作块。

**易错**：categorical 分布可以有多个高概率峰；不能说256 档就是单峰。离散精度不足、解码选取和多模态建模是不同问题。

**参考资料**：[OpenVLA 原论文](https://arxiv.org/html/2406.09246)。

</details>

<details class="qa" id="q15">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q15</b> · RT-1 → RT-2 → RT-X 的演进逻辑是什么？每一代的关键创新是什么？</summary>

**答**：RT-1 在大规模机器人示教上学习从图像和指令预测动作。RT-2 以已有视觉语言模型为起点，将机器人动作也写成序列，并与视觉语言任务联合训练。RT-X 关注另一个问题：把多个实验室、不同机器人采集的数据放在一起训练，能否改善任务表现。它指一组跨本体的实验与模型，不能简单看作把 RT-2 放大一代。

**易错**：RT-2 核心是 **co-finetune** 引入 web 数据，不是放大版 RT-1。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q16</b> · π0 用的是哪个 VLM backbone？为什么选 PaliGemma 而不是 Llama？</summary>

**答**：原始 π0 以 PaliGemma 的预训练视觉语言主干为基础，连接较小的 flow-matching 动作专家。PaliGemma 本身由 SigLIP 视觉编码器和 Gemma 语言模型组成，能提供已有视觉语义能力，并兼顾计算成本。这是论文的架构选择，不能据此断言所有 Llama 系模型都不适合机器人。

**易错**：PaliGemma 权重采用 Gemma 条款，不能写成 Apache 2.0；动作按 50 Hz 执行也不代表 VLM 每 20 ms 完整推理一次。

**参考资料**：[π0 原论文](https://arxiv.org/abs/2410.24164)、[Google PaliGemma 模型说明](https://google-research.github.io/big_vision/big_vision/configs/proj/paligemma/)。

</details>

<details class="qa" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q17</b> · π0 里 Action Expert 的 300M 参数为什么单独拆出来？和 backbone 怎么交互？</summary>

**答**：原始 π0 给动作 token 配置较小的专用 Transformer 权重，用 flow matching 学习连续动作块；视觉语言与动作部分通过注意力交互。推理先编码观测条件，再迭代更新带噪动作。分离参数有助于平衡预训练知识与动作生成的计算需求，但不意味着两个独立模型各训各的。

**易错**：原始 π0 不能统一描述成冻结主干或 LoRA，也不应把后续 KI 的梯度隔离倒写为原架构机制；块长、动作执行频率与重规划频率须分开。

**参考资料**：[π0 原论文](https://arxiv.org/abs/2410.24164)、[Knowledge Insulation 原论文](https://arxiv.org/abs/2505.23705)。

</details>

---

## Diffusion Policy / Flow Matching

<details class="qa" id="q18">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×11</span> <b>Q18</b> · Diffusion Policy 怎么把动作建模成去噪过程？相比 BC 直接回归动作有什么优势？</summary>

**答**：**建模**：把动作分布 $\pi(a \mid s)$ 用 score-based diffusion 建模。
- **训练**：在专家动作 $a^*$ 上加噪 $a_\tau = \sqrt{\bar\alpha_\tau} a^* + \sqrt{1-\bar\alpha_\tau}\,\varepsilon$，学噪声预测器 $\varepsilon_\theta(a_\tau, \tau, s)$。
- **推理**：从 $\varepsilon \sim \mathcal{N}(0, I)$ 起，反向 SDE/ODE 逐步 denoise 到 $a$（DDPM 50 步 / DDIM 10-20 步）。

**vs BC 优势**：
1. **多模态分布**：BC 回归会平均多专家路径输出中间不可执行动作；diffusion 显式建模多峰。
2. **chunk 一次生成**：天然支持 K 步动作 chunk（去噪整段而非单步）。
3. **长尾任务更稳**：噪声扰动训练相当于隐式数据增强。

**缺点**：① **推理慢**（10-50 step），高频控制需并行/蒸馏；② 训练目标对噪声调度敏感。

**易错**：这里对比的是扩散策略与直接回归单个动作。扩散策略本身也可以从专家示教学得，仍属于模仿学习。

</details>

<details class="qa" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×10</span> <b>Q19</b> · π0 为什么用 Flow Matching 而不是 Diffusion？50 Hz 控制频率涉及哪些工程取舍是什么？</summary>

**答**：π0 的动作专家预测给定带噪动作、时间和观测时的速度场，推理时从噪声出发，用数值积分生成连续动作块。直线插值是一种常用条件路径。选择这种训练目标不能证明它在所有任务上都比扩散更稳定或更快。

**易错**：50 Hz 表示每秒执行 50 个动作目标。若模型一次预测 50 个目标，这一块覆盖约一秒，但可以提前观察环境并重新规划。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q20</b> · Diffusion 和 Flow Matching 有什么本质区别？为什么 Flow Matching 在机器人上越来越流行？</summary>

**答**：扩散模型根据噪声过程学习 score、噪声或等价的参数化，生成时既可用随机采样，也可用确定性的概率流 ODE 等方案。Flow Matching 先指定概率路径，再用样本目标回归速度场，直线路径与扩散路径都是可选项。两类方法的路径和求解器可以有交集。

**易错**：时延取决于主干、动作块长度、求解器和调用次数，不能用 SDE 必慢、ODE 必快来区分。

</details>

<details class="qa" id="q21">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q21</b> · Diffusion Policy 推理时用 DDPM 还是 DDIM？步数怎么选才能既快又准？</summary>

**答**：同一个噪声预测网络可以搭配不同的采样方式。DDPM 逐步从噪声中取样；DDIM 可以减少求解步数，并在相应设置下使用确定性更新。少走几步通常更快，但也可能改变动作质量。应在相同硬件、块长和任务条件下比较端到端延迟、动作连续性和成功率，尤其要单看接触时刻的误差。

**易错**：执行器每 20 毫秒接收一次动作，不要求完整的去噪过程也在 20 毫秒内重跑一次。要区分动作执行和策略重规划。

</details>

<details class="qa" id="q22">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q22</b> · ACT 和 Diffusion Policy 各自适合什么任务？硬件 / 任务复杂度上谁更稳？</summary>

**答**：ACT 训练一个条件变分自编码器，推理时通常一次前向就能给出整段动作，适合先建立低延迟基线。Diffusion Policy 通过多步去噪生成动作块，在同一观测对应多条合理轨迹时值得尝试。两者都能处理精细操作。给定示教数据后，应实际比较任务成功率、接触阶段的错误和从观测到可执行动作的延迟。

**易错**：DP 不是通用更好；在 ALOHA 一类精细任务上 ACT 仍是 SOTA 之一。

</details>

<details class="qa" id="q23">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q23</b> · Reactive Diffusion Policy / Slow-Fast Diffusion Policy 是怎么解决 DP 推理慢的？</summary>

**答**：**问题**：DP 推理 10-50 step，高频接触控制不可行。

**Reactive Diffusion Policy（RDP）**：双层架构：**slow planner**（重型 visual-tactile diffusion，低频生成 chunk）+ **fast reactive policy / controller**（轻量、高频，根据实时触觉/力觉做微调）。针对接触丰富任务，关键是低延迟反馈。

**Slow-Fast Diffusion Policy**：思路类似：slow 大模型离线/低频生成动作 chunk 候选，fast 小 policy 在线选择 + 调整；与双系统 VLA 的S1 / S2同构。

**共同思路**：把慢的多模态生成和快的反应执行解耦，重 DP 推理移到低频通路，高频通路用轻量 head；接触任务上比纯 DP 显著更稳。

**易错**：RDP 不只是并行去噪 / streaming。核心是 slow planner + fast reactive controller 的双层；模型权重也分两套。

</details>

---

## Action Chunking & ACT

<details class="qa" id="q24">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×10</span> <b>Q24</b> · 什么是 Action Chunking？为什么 VLA 要预测一个动作 chunk 而不是单步动作？块大小怎么选？</summary>

**答**：策略一次预测未来一段动作，显式建模动作间的时间关系。执行时可以整块执行，也可以只执行前几步再重规划，或融合多次预测的重叠部分。块越长，通常越能摊销调用成本，但反馈反应可能变慢；实际调用频率取决于执行时域，不能只看预测块长。

**易错**：ACT 的 temporal ensembling 每个控制步都查询；原论文真机设置用过 k=100。不存在通用的 4 至 16 步最优范围，也没有固定 K 倍推理加速。

**参考资料**：[ACT 原论文](https://arxiv.org/html/2304.13705)。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q25</b> · ACT（Action Chunking with Transformers）的结构是什么？它用 VAE / CVAE 解决了什么问题？</summary>

**答**：原始 ACT 是条件 VAE 与 Transformer 策略：训练时后验编码器从关节状态和示教动作块推断潜变量 z；策略以相机图像、当前关节状态和 z 为条件，用 k 个位置查询并行预测动作序列，以重建损失和 KL 正则训练。推理移除的是后验编码器，视觉编码仍保留，并将 z 置零。

**易错**：原始 ACT 不默认输入文本指令，也不是自回归生成动作；z=0 是潜变量的确定性取值，不保证对应某条专家轨迹或动作分布的众数。

**参考资料**：[ACT 原论文](https://arxiv.org/html/2304.13705)。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q26</b> · 模仿学习里复合误差指什么？Action Chunking 是怎么缓解它的？理论解释是什么？</summary>

**答**：BC 在专家状态上训练，但部署中的小误差会使策略进入未见状态，后续错误继续放大；经典最坏情形下累计代价差可随任务时域二次增长。动作块联合预测一段行为，可能缩短有效决策时域并保持时序一致性，ACT 实验中能缓解复合误差。

**易错**：块内开环执行仍会受扰动和模型误差影响；不能直接把理论界中的 T 换成 T/K 就宣称误差降阶，更不能保证 chunk 内不累积偏差。

**参考资料**：[ACT 原论文](https://arxiv.org/html/2304.13705)、[DAgger 原论文](https://proceedings.mlr.press/v15/ross11a.html)。

</details>

<details class="qa" id="q27">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q27</b> · ACT 推理时把 z 固定为 0 有什么局限？为什么不随机采样？KL 权重 β 怎么调？</summary>

**答**：**$z = 0$ 的局限**：取 prior 的 mode → 在多模态任务上退化为代表性单解路径，丢失探索性；如果训练分布里多策略权重接近，$z = 0$ 可能落在平均路附近，物理仍不可执行。

**为什么不随机采样 $z \sim \mathcal{N}(0, I)$**：连续步骤独立采样 → 策略不连续（前 1 秒走左、后 1 秒走右）。解法是 **chunk 边界冻结 $z$**（同一 episode 内固定）或 **temporal ensemble** 平均；每步独立采样有时比 $z = 0$ 还差。

**KL 权重 β 调参（β-VAE 视角）**：
- β 过大 → **posterior collapse**，$z$ 失活（编码器输出近 $\mathcal{N}(0, I)$，无信息），解码器可能忽略潜变量，继续按设定的重建损失学习；原始 ACT 使用 L1。
- β 过小 → $z$ 太任性，推理 $z = 0$ 不再代表性。
- ACT 实务：β 取 $\sim$10 或更小；动作 reconstruction loss 权重 1.0；常监控 KL 项是否近 0（collapse 信号）。

**易错**：KL collapse 是 ACT 训练常见问题。KL → 0 不等于训练好了，是 latent 失活；要看 reconstruction 是否真的依赖 $z$。

</details>

---

## 视觉-语言对齐 & 数据

<details class="qa" id="q28">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q28</b> · 介绍一下 Open-X-Embodiment 数据集，它解决了什么问题？数据多样性对 VLA 泛化的影响？</summary>

**答**：Open X-Embodiment 汇集多个实验室在不同机器人上的操作轨迹，让研究者能测试跨任务、跨机器人的联合训练。复用时要先核对机器人观测、动作单位、控制方式和任务分布，再决定哪些数据适合混合。OpenVLA 的训练混合物是经过筛选的子集，不能把整个项目收录的数量当成某个模型实际使用的数据量。

**易错**：OXE ≠ 一个统一格式的数据集，是 ~60 个原始数据集 + RLDS 统一接口；RLDS 统一记录结构，动作的坐标系、维数与含义依各数据集；特定训练配方可另作映射。

</details>

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q29</b> · OpenVLA 的视觉编码器为什么用 SigLIP + DINOv2 双路融合？只用 CLIP 行不行？</summary>

**答**：SigLIP 通过图文配对学习物体与语言的联系，DINOv2 提供在自监督学习中得到的局部视觉特征。OpenVLA 把同一图像位置的两种特征沿通道拼接，再映射到语言主干的输入空间。只保留一个编码器也能搭建模型；是否损失抓取定位或指令理解能力，要在相同数据和控制条件下做消融实验。

**易错**：融合发生在每个图像位置的特征上。它不同于分别运行两套完整策略，再把两组动作取平均。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q30</b> · VLM 和 VLA 的区别是什么？VLA 多了什么模块？token 化方案怎么变？</summary>

**答**：
| | VLM（Vision-Language Model） | VLA（Vision-Language-Action） |
|---|---|---|
| 输入 | 图像 + 文本 | 图像 + 文本指令 + 历史 proprio |
| 输出 | 文本 token | **动作**（连续 / 离散 token） |
| 训练数据 | web 图文 | web + **机器人轨迹** |
| 多出模块 | — | **Action head**（离散 token 或 Flow Matching 头） |

**Token 化方案**：
- VLM：仅 text token（如 32K vocab）。
- VLA：text token + **action token**：
  - 离散方案（RT-2 / OpenVLA）：每维动作 256 bin，复用 LLM 词表最不常用 256 token；一步 7 维 = 7 token。
  - 连续方案（π0 / RDT）：action 不 token 化，直接由独立 Action Expert（Flow Matching / Diffusion）输出。
  - FAST：DCT + BPE 把 chunk 压成更少 token，介于两者之间。

**易错**：VLA 不是 VLM 加个 head 就完事。训练时要 co-finetune 机器人数据，否则 VLM 在动作分布上零样本不行。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q31</b> · 多模态对齐里 Q-Former、projection、cross-attention 这几种 connector 的区别？</summary>

**答**：投影层直接把每个视觉特征映射到语言模型的输入维度，结构简单，但图像分块较多时会占用较长的输入序列。Q-Former 用少量可学习的查询从视觉特征中读取信息，可控制传给语言模型的表示数量。交叉注意力则让语言模型在处理文本时访问视觉特征，需要把相应模块接入主干。

**易错**：压缩视觉表示能节省计算，也可能漏掉细小物体。要根据任务所需的空间细节选择连接方式。

</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q32</b> · DROID 和 Bridge 数据集的特点分别是什么？它们和 Open-X 是什么关系？</summary>

**答**：
- **Bridge / BridgeData V2**（2023）：多场景多任务，约 **60K 轨迹**；早期跨任务 IL 基础数据集；任务集中在 pick & place + 简单 manipulation。
- **DROID**（2024）：约 **564 个场景 / 350 小时 / 76K demonstrations / ~86 tasks**（arXiv 摘要写 84，项目页 86，版本口径差异）；多样性 SOTA，被誉为野外机器人数据集。

**Open-X 关系**：**Bridge V2 是 OXE 子集**；**DROID 不在 OXE 原始发布的约 60 个数据集中**。OXE（2023-10）早于 DROID（2024）发布，但二者常被联合用于后续训练 / fine-tune。

**训练用法**：
- OpenVLA / π0：先在 OXE 上预训练（含 Bridge 等）。
- DROID 常作为后续大规模 fine-tune 源（场景泛化）。
- Bridge 常作为评估 baseline。

**易错**：DROID 不是OXE 子集。它是后续发布、独立维护的数据集；常与 OXE 联合用但出处不同。

</details>

<details class="qa" id="q33">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q33</b> · 怎么解决 VLA 训练里多任务相互干扰 / 灾难性遗忘？跨域联合训练怎么做？</summary>

**答**：**现象**：fine-tune VLA on task A 后，task B 性能掉；或 web 知识被动作微调洗掉。

**解法**：
1. **LoRA** — 冻结大部分参数，只训低秩适配；保留预训练知识。
2. **Co-training（联合训练）** — 把所有任务 / 多数据集混训，共享 backbone；OpenVLA 在 OXE ~60 datasets 上的做法。
3. **Rehearsal** — 持续学习时保留旧任务数据，定期 replay 防遗忘。
4. **KI（Knowledge Insulation，π0.5）** — 隔离 VLM 与 Action Expert 的梯度，VLM 不被动作训练污染。
5. **Task-conditional LoRA** — 每任务一组 LoRA 权重，推理时按 task ID 加载。

**跨域联合训练**：① 按比例采样（按 dataset 大小开根号防大数据集 dominate）；② Embodiment token 告诉模型当前数据集；③ Action 标准化到统一 7 维末端 + gripper（不足补 0）。

**易错**：LoRA 不能完全避免遗忘。LoRA 矩阵也会污染前向；真正抗遗忘还需配合 KI 或 frozen backbone。

</details>

<details class="qa" id="q34">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q34</b> · 跨 embodiment 训练（手臂数不同 / 自由度不同）怎么对齐动作空间？Octo / RT-X 怎么做的？</summary>

**答**：**问题**：不同机器人 DoF 不同（**7-DoF Franka/Panda**、**6-DoF UR5e**、**14-DoF ALOHA 双臂**、**16-DoF Mobile ALOHA**）。

**RT-X / OpenVLA（单臂主流）**：canonicalize 到 **7 维 end-effector** [Δx, Δy, Δz, Δroll, Δpitch, Δyaw, gripper]。由关节状态求末端位姿用正运动学，执行末端目标时才可能使用逆运动学。

**双臂 / 移动**：保留原维度（14 / 16），用 **embodiment-specific action head** 或 **padding mask** 兼容；**不能截断到 7D**，否则丢第二臂或底盘动作。

**Octo**：可变长 action token + padding mask。

**关键技巧**：① embodiment-conditional token 告诉模型形态；② 动作按数据集 1%-99% 分位归一化；③ dataset 按大小开根号采样。

**易错**：单臂场景才能 7D canonicalization；双臂/移动需 embodiment-specific head + mask。

</details>

---

## 推理优化 & 控制频率

<details class="qa" id="q35">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q35</b> · 原始 OpenVLA 推理的瓶颈是什么？怎样评价优化后的速度和控制效果？</summary>

**答**：先区分视觉编码、prefill、逐 token 解码、动作头与数据传输的耗时。原始 OpenVLA 的串行动作 token 生成会限制低延迟控制；OFT 通过并行解码、动作块和连续回归改变这一瓶颈。量化、编译和缓存可进一步优化，但必须在目标输入、设备和控制接口下测量成功率与延迟。

**易错**：6 Hz不是模型常数；报告硬件、精度、动作块长、推理调用频率和动作执行频率。吞吐提高不代表端到端延迟等比例下降。

**参考资料**：[OpenVLA-OFT 作者页](https://openvla-oft.github.io/)。

</details>

<details class="qa" id="q36">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q36</b> · 如果模型推理只能跑 5 Hz 而机器人需要 50 Hz 控制，怎么办？说说工程方案。</summary>

**答**：先区分策略调用频率与动作执行频率。策略可一次预测动作块，控制器按更快周期执行；执行部分动作后重新观测，平衡反应性与推理开销。异步方案让旧块执行与新块生成重叠，但需处理推理期间已执行的前缀和切块连续性。RTC 将此建模为动作补全，让新预测衔接已承诺的动作。

**易错**：插值或简单平均不能补回缺失反馈，也不保证切块可行；需测端到端延迟、状态信息的滞后程度、约束与任务成功率。

**参考资料**：[RTC 作者说明](https://www.pi.website/research/real_time_chunking)。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q37</b> · LoRA 微调一个 VLA 有哪些注意点？冻结哪部分？为什么 OpenVLA 推荐 LoRA？</summary>

**答**：**LoRA**：在 attention 的 $Q/K/V/O$ 矩阵上加低秩适配 $\Delta W = BA$（$r \ll d$）。

**冻结策略**（VLA 实务）：
- **全冻结**：视觉编码器（SigLIP / DINOv2）+ LLM backbone。
- **训练**：LoRA 矩阵 + **action head**（含 Action Expert 等）+ optional 视觉 projector LoRA。

**超参经验**：
- rank $r$ = 4-16；
- alpha = $2r$（缩放因子）；
- 学习率 1e-4 ~ 5e-4；
- 目标模块：attention 的 $Q, K, V, O$（不一定全加）。

**OpenVLA 推荐 LoRA 原因**：
1. **显存预算**：LoRA 冻结主干，减少可训练参数及相应优化器状态。能否单卡训练还取决于精度、序列长度、批量大小和激活保存方式。
2. **不破坏 web 知识**：大部分参数 frozen，VLM 通识保留。
3. **社区迭代快**：每任务 ~MB 级 LoRA 权重，易共享。
4. **可组合**：多任务 LoRA 可加权组合。

**易错**：提高 LoRA 的秩会增加可训练参数，但不自动等同于全参数微调。要用旧任务和新任务的结果一起检查是否出现遗忘。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q38</b> · PaliGemma 为什么用 prefix-LM 注意力（图像 token 互看，动作 token 因果）？</summary>

**答**：**Prefix-LM attention**：
- **Prefix 部分**（图像 token + 系统 prompt）：**bidirectional**，互相可见。
- **Suffix 部分**（生成 / 动作 token）：**causal mask**，只能看前面。

**对比**：
- 纯 **causal LM**（GPT 风格）：所有 token 都因果；图像 token 只能看到自己之前的，视觉理解受限。
- 纯 **bidirectional**（BERT 风格）：不能 AR 生成。
- **Prefix-LM**：兼顾，图像 token 间信息充分流通，生成 token 仍是 AR。

**对 VLA 的价值**：
1. 图像 patch token 互相可见 → 空间推理更强。
2. 动作 token 因果 → 仍是 AR 解码，与 LLM 训练范式兼容。
3. π0 借鉴此设计：visual + text prefix（双向） + 动作块内的带噪动作可相互关注，通过 flow 生成，并非逐 token 因果解码。

**易错**：Prefix-LM 不是所有 token 都双向，只有 prefix 部分双向；suffix 仍是 causal，否则没法 AR 生成。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q39</b> · OpenVLA-OFT 加速 VLA 的怎样结合并行解码、动作块、连续动作头和 L1 回归？</summary>

**答**：**OFT recipe** = **parallel decoding + action chunking + continuous actions + L1 regression**（OpenVLA-OFT, arXiv:2502.19645）。

1. **Parallel Decoding**：抛弃 AR 串行（原 OpenVLA: 7 token/步），一次 forward 同时出 chunk 全部 $K \times 7$ 个动作分量（[ACTION] 占位 + bidirectional attention）。
2. **Action Chunking**：与 parallel 协同放大加速。
3. **Continuous Action Head**：放弃 256-bin，小 MLP 直接回归连续动作，无量化误差。
4. **L1 Loss**：比 L2 对 outlier / 噪声专家动作更鲁棒。

**论文报告**：action 生成吞吐 ≈ **26×**、单 step latency ≈ **3×** 改善；精度也提升。

**易错**：OFT 重训了 action head，不能直接套用 OpenVLA checkpoint。

</details>

<details class="qa" id="q40">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q40</b> · OpenVLA 输出是离散 token，怎么在推理时还原成连续动作？反量化误差怎么处理？</summary>

**答**：**还原流程**：
1. LLM 输出动作 token → 查表得 bin index $i \in [0, 255]$。
2. **Bin 中心还原**：每维动作在训练集 1%-99% 分位区间等分 256 bin，token $i$ → bin 中心值 $\hat{a}_{\text{norm}} = -1 + (i + 0.5)/256 \times 2$。
3. **反归一化**：用训练集的 $(\min, \max)$ 还原到物理量纲 $a = \hat{a}_{\text{norm}} \cdot (\max - \min)/2 + \text{mid}$。

**反量化误差**：
- 理想等宽 256 档的步长是量程的 1/256，在范围内按中心解码时最大舍入误差是半个步长；
- 在 ±10 cm 末端位置上 ≈ 0.78 mm 精度；
- 对粗操作够用，对插针 / 拧螺丝（< 0.1 mm）不够。

**处理方法**：
1. 任务允许就直接用。
2. 高精度任务换 OpenVLA-OFT 连续头。
3. 加 **PID / impedance** 后端 closed-loop 兜底（模型出 desired，控制器精确跟踪）。

**易错**：256 bin 不是够细，是 VLM 复用的权衡；精度需求高必须换连续头。

</details>

---

## Sim2Real

<details class="qa" id="q41">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q41</b> · Domain Randomization 是什么？在 VLA / Sim2Real 中怎么用？有哪些常见随机化维度？</summary>

**答**：**Domain Randomization（DR）**：训练时**随机化仿真参数**，强迫 policy 在分布外参数下仍鲁棒；本质是数据增强 + 隐式 domain adaptation。

**核心理念**：让仿真分布 **覆盖** 真实分布，训练覆盖有助于迁移，接触模型、延迟或感知的失配仍须在真机验证。

**常见维度**：
| 类别 | 随机化项 |
|---|---|
| **视觉** | 纹理、光照、相机内外参、背景、颜色 |
| **物理** | 质量、摩擦系数、关节阻尼、外力扰动、重力 |
| **控制** | 动作延迟、控制器增益、动作噪声 |
| **传感器** | IMU 偏置、相机噪声、关节编码器分辨率 |

**VLA / Sim2Real 用法**：
1. Sim 大规模 DR 训练（pretrain）；
2. 真机 demos fine-tune（domain adaptation）；
3. 与 **RMA** 配合：RMA 引入 latent 编码当前 domain，online 推断；DR + RMA 比纯 DR 强。

**易错**：DR 不是越多越好，过强会使任务无解，训练发散；需 curriculum（先弱后强）。

</details>

<details class="qa" id="q42">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q42</b> · Sim-to-Real Gap 主要来自哪？怎么缩小？在你项目里是怎么处理的？</summary>

**答**：从一次具体失败入手，把真实轨迹与相同初态、相同指令下的仿真轨迹对齐。图像不同就先查相机、光照和预处理，运动不同就查标定、延迟、执行器和接触参数。用真机测量做系统辨识，再对剩余不确定因素做随机化。项目回答应说明自己改了什么、如何对照，以及改动后的成功率。是否微调由独立真机试验决定。

**易错**：sim 训好不能直接用；先测直接迁移的基线，再判断补充真机示教能解决哪类失败。

</details>

---

## 双系统 / 系统观 / 前沿判断

<details class="qa" id="q43">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 6 次，尚未逐份核对原始面经">历史频次·待核</span> <b>Q43</b> · System 0／1／2 分别是什么？动作策略与底层控制的边界在哪里？</summary>

**答**：这是一种按职责理解机器人系统的分层方式，具体边界以各方案为准。

| 层级 | 定义 | 典型输入 → 输出 |
|---|---|---|
| System 2，任务推理层 | 理解场景和指令，确定任务目标与步骤 | 指令、场景 → 子目标或语义条件 |
| System 1，动作策略层 | 结合当前观测，把任务条件变成动作 | 观测、任务条件 → 动作块或关节目标 |
| System 0，底层控制层 | 跟踪动作目标，处理身体协调与稳定性 | 目标、本体反馈 → 关节或执行器指令 |

可以记为：**S2 定目标，S1 选动作，S0 管执行**。例如 Helix 02 的 S1 给出全身关节目标，S0 用高频反馈跟踪；S0 是学习控制器，并非 PID 的别名。

**易错**：分层不是统一的行业接口标准，也不按参数量或固定频率定义；VLA 在不同架构中可能覆盖不止一层。

**参考资料**：[Helix 02 官方架构](https://www.figure.ai/news/helix-02)、[GR00T N1 原论文](https://arxiv.org/abs/2503.14734)。

</details>

<details class="qa" id="q44">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q44</b> · 谈一下 VLA 在自动驾驶里的两种范式（模仿学习派 vs 模拟器 RL 派）的优劣？</summary>

**答**：模仿学习从驾驶记录中学习在给定场景下怎样行动，优势是能利用已有示范，难点是日志难以覆盖所有罕见险情。仿真强化学习允许重复设置难例、改变其他交通参与者的行为，但训练效果取决于仿真的交通和车辆模型是否可信。比较路线时应说明系统输出的是轨迹还是控制量，并分别验证正常驾驶、极端情形和闭环恢复。

**易错**：一家公司可以在不同模块和训练阶段同时使用多种方法。仅凭公开演示，不宜把整套量产系统归到某一种算法。

</details>

<details class="qa" id="q45">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q45</b> · 应聘具身机器人岗位时，怎样用项目说明自己了解模型部署？</summary>

**答**：做真机部署时，面试官可能沿着一次实际执行追问：观测怎样采集，模型输出什么动作，谁把动作转换成指令，机器人没有按预期运动时怎样定位问题。准备一个自己做过的例子，讲清时间戳、坐标系、控制频率以及失败后的恢复过程。若只做过仿真，也可以说明已验证的环节和仍需真机验证的问题。

**易错**：只在仿真中测试过的功能，应说明还缺哪些真机验证。做过真机实验的，可以用同一组任务的成功与失败记录说明效果。

</details>

<details class="qa" id="q46">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q46</b> · VLA 的 scaling law 存在吗？数据 / 模型 / 算力哪个维度最难 scale？</summary>

**答**：先固定任务、动作接口和评测协议，再分别增加示教数量、模型参数或训练算力，观察成功率和误差怎样变化。仅比较两个训练数据、架构和评测条件都不同的模型，无法得到规模规律。真机示教和闭环评测都费时，数据是否覆盖新物体、接触失败与恢复过程，也会影响继续扩大规模的收益。

**易错**：示教轨迹、视频帧与文本 token 是不同的数据单位。比较训练规模前，应先说清数据怎样计量、任务怎样评估。

</details>

<details class="qa" id="q47">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q47</b> · RECAP（π*0.6）的核心是什么？示教、自主执行与人工纠正怎样结合？</summary>

**答**：RECAP 使用示教、自主执行与人工纠正数据，结合价值估计获得动作块的优势信号，用优势条件策略学习区分较好与较差行为；执行时选择较好优势条件生成动作。策略再收集经验与纠正，形成迭代改进。π*0.6 指经 RECAP 后训练的策略，应与 π0.6 基座区分。

**易错**：不只是离线示教，也不是 reward-weighted regression 或默认 reward model 加 PPO；优势如何离散化、价值如何训练须依原文说明。

**参考资料**：[RECAP 原论文](https://arxiv.org/abs/2511.14759)。

</details>

<details class="qa" id="q48">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q48</b> · 把通用 VLA 部署到具体任务时，怎样判断主要瓶颈？</summary>

**答**：先指定部署任务。例如在固定工位抓取零件，要知道换一批零件或换光照后还能否抓稳，动作是否赶得上流水线，抓错后能否检测并恢复。再用独立真机试验记录成功率、人工干预次数、停机时间和单件成本。数据不足就补对应失败场景，时延超标就优化推理或控制接口。不同工位的瓶颈可能完全不同。

**易错**：不要只说模型还不够大，应结合失败记录说明当前瓶颈，检查扩大模型或增加数据能否解决它。

</details>

<details class="qa" id="q49">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q49</b> · 端到端 VLA 与高层规划加低层技能如何取舍，系统接口要说明什么？</summary>

**答**：先说明端到端的边界：模型可以从观测预测连续动作，也可由高层模型选择工具／技能再执行。前者减少手工接口，后者便于组合已有能力和局部恢复，但依赖状态、技能契约与结果验证。PyRUA-Lean 展示了将 VLA 等 primitives 纳入代码执行框架的具体方案；不能从个别论文推出唯一工业路线。

**易错**：不要把分层简单等同于特定频率或任务时长；大模型、动作策略与控制器分别输出什么、怎样反馈才是比较重点。

**参考资料**：[π0 原论文](https://arxiv.org/abs/2410.24164)、[PyRUA-Lean 原论文](https://arxiv.org/abs/2610.01939)。

</details>

<details class="qa" id="q50">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q50</b> · 哪些情况下值得使用世界模型与规划？和直接学习动作策略有什么取舍？</summary>

**答**：世界模型学习状态在动作作用下的变化，可用于预测、候选动作比较或想象轨迹训练。直接策略把计算更多集中在动作生成。选择取决于动力学可预测性、交互成本、任务时域、规划预算与模型误差；两者也能结合，例如动作条件潜在预测用于目标导向规划。需在相同数据和评测条件下比较。

**易错**：潜在状态并不天然可解释；世界模型也可能累积误差，不能保证用固定十分之一数据解决所有任务或必然优于直接策略。

**参考资料**：[V-JEPA 2 原论文](https://arxiv.org/abs/2506.09985)、[DreamerV3 原论文](https://arxiv.org/abs/2301.04104)。

</details>

<details class="qa" id="q51">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q51</b> · 机器人操作与足式运动在实际部署中，各自容易遇到哪些难题？</summary>

**答**：先说明应用场景。固定工位中的焊接、搬运早已有成熟的工业应用，面对陌生物体的家庭操作则更难。足式运动在已知地面上可较稳定地部署，但湿滑地面、狭窄空间和意外碰撞仍考验平衡与恢复。比较两个方向时，可分别看环境变化、接触的不确定性、演示成本，以及失败后能否安全复位。

**易错**：比较时说明任务和失败代价。固定工位的操作经验与平整地面的行走经验，都不能直接推广到开放环境。

</details>

<details class="qa" id="q52">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q52</b> · 多模态预训练怎样帮助具身泛化？它与 IL、RL、世界模型分别解决什么问题？</summary>

**答**：先定义泛化维度：新物体、场景、指令、任务组合或本体。VLM 预训练能提供视觉语义先验，IL 和 RL 提供行为学习信号；二者组合是重要路线，但效果仍依赖训练覆盖和物理接口。动作条件世界模型、表征学习、规划与控制也能提高特定泛化能力，应在明确的未见分布上比较。

**易错**：不能把多模态大模型是唯一泛化路径当定理；VLM、IL、RL 也不是互斥类别，预训练语义能力不自动保证精确控制。

**参考资料**：[V-JEPA 2 原论文](https://arxiv.org/abs/2506.09985)、[π0 原论文](https://arxiv.org/abs/2410.24164)。

</details>

---

## 项目与工程问题

<details class="qa" id="q53">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q53</b> · 强化学习和模仿学习如何结合？在你的项目里是怎么用的？</summary>

**答**：常见组合包括用示教学初始策略，再通过交互与奖励改进；也可联合示教损失与 RL 目标，或从含演示的离线数据学习。具体做法依赖动作分布、可计算的概率、奖励和交互预算。RECAP 是优势条件策略路线，结合自主执行与人工纠正，不等同于统一套 PPO。项目回答应交代真实做过的组合、数据、对照和失败。

**易错**：IL 与 RL 不是模型架构分类；不能保证混合后最稳，更不能把未做过的 BC→PPO 流程当自己的实践经历。

**参考资料**：[RECAP 原论文](https://arxiv.org/abs/2511.14759)。

</details>

<details class="qa" id="q54">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q54</b> · 你的项目里奖励函数怎么设计？为什么这么设？尝试过哪些其他形式？</summary>

**答**：先说清什么行为算任务成功，再解释每个奖励项要解决什么问题。例如抓取要验证物体确实被提起，不能只看夹爪是否接触。平滑项可以减少抖动，但权重太高会让动作变慢。介绍自己的项目时，应说明实际尝试过的奖励、观察到的错误行为，以及保留最后一种设计的证据。

**易错**：reward hacking 不靠 reward 曲线判断。要看 rollout 视频是否真完成任务（模型常找接近但不抓刷分）。

</details>

<details class="qa" id="q55">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q55</b> · 你怎么收集数据？真机示教 vs 仿真 vs 人类视频，各自的优劣和落地代价？</summary>

**答**：
| 来源 | 优点 | 缺点 |
|---|---|---|
| **真机示教**（teleop/VR） | 保真度最高、含接触反馈 | 1 demo 30-60s，人工最贵（ALOHA / DROID / Bridge） |
| **仿真** | 无限量、可标注 | Sim2Real gap，接触/软体仿不准（RLBench / ManiSkill / Isaac） |
| **人类视频** | 海量、多样 | 无 action label，需 retargeting（Ego4D / Something / Epic-Kitchens） |

**实务路线**：① 人类视频做 representation 预训练（R3M / VC-1 / VIP）→ ② 仿真大规模 DR pretrain → ③ 真机 ~300 demos fine-tune。

**易错**：选择数据源取决于任务缺什么。若缺的是接触时的关节动作，只增加普通视频未必能补足这项信息。

</details>

<details class="qa" id="q56">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q56</b> · 末端力控有噪声怎么办？阻抗控制 / 导纳控制怎么选？</summary>

**答**：
- **阻抗控制**（Impedance）：输入**期望位置** $x_d$，输出 **force/torque**；行为类似弹簧 + 阻尼，$F = K(x_d - x) + D(\dot{x}_d - \dot{x})$。
- **导纳控制**（Admittance）：输入**外力** $F_{\text{ext}}$，输出**位置变化**；行为是外力推 → 位置响应。

**选择**：
| 场景 | 选哪个 |
|---|---|
| 机器人**主动**接触（打磨、装配、插针） | **阻抗** |
| 人**主动**引导机器人（co-bot 教学） | **导纳** |
| 高刚度任务（精确定位） | 阻抗（高 K） |
| 高顺应性任务（抓软物） | 阻抗（低 K）或导纳 |

**力觉噪声处理**：
1. **低通滤波**（一阶 IIR / 卡尔曼）去高频抖动；
2. **死区**：小于阈值视为 0；
3. **力 / 力矩传感器标定**：去重力 + 偏置；
4. **冗余传感融合**：关节扭矩 + 末端 F/T 双重估算。

**易错**：阻抗 / 导纳是**对偶**关系，不是同义；两者都能调出不同的柔顺程度，区别在于力与运动分别作为哪个接口的输入和输出。

</details>

<details class="qa" id="q57">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q57</b> · 你的观测空间为什么这么设？图像 + proprio + force 多模态怎么对齐 / 归一化？</summary>

**答**：以抓取为例，相机提供物体与夹爪的位置关系，关节角和速度描述手臂当前姿态，力矩或触觉可帮助判断是否接触。先定策略采样时刻，再选当时已经到达的图像，对齐关节和力信号，避免把未来观测送给模型。图像按预训练编码器要求处理，各路相机保留身份；本体与动作按训练集统计或物理量程逐维缩放。力觉还须校准偏置、单位和坐标系。最后用回放核对每次动作看见了哪一帧。

**易错**：图像和关节状态都要沿用训练时的预处理方式。例如，训练时把像素缩放到 0 至 1，推理时直接输入 0 至 255 的像素值，就会改变模型看到的输入尺度。

</details>

<details class="qa" id="q58">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q58</b> · 在双臂 / 移动操作场景里，你怎么设计动作空间？关节空间 vs 末端空间，trade-off 在哪？</summary>

**答**：先看底层接受什么指令。关节目标适合直接复现示教动作，须保留关节顺序和限位；末端目标方便描述抓取位置与姿态，但要约定参考坐标系和旋转表示，再由控制器转成可执行指令。双臂应分别保留各臂与夹爪，移动底盘还要记录速度或位姿目标。以 ALOHA 为例，常见 14 维是每侧六个关节加一个夹爪。绝对目标依赖标定，增量目标要防累积漂移。动作维数相同也可能有不同物理含义。

**易错**：即使预测的末端位姿看起来合理，逆运动学也可能遇到奇异位形，或算出超出关节限位的解。底层控制器要先检查，再执行动作。

</details>

<details class="qa" id="q59">
<summary><span class="lv lv-l1">L1</span> <span class="freq">补充</span> <b>Q59</b> · 数据采集到训练的数据链路如何设计？需要记录哪些字段？</summary>

**答**：先保留能重放的原始记录，包括传感器采样时间、图像、机器人状态、发出的动作、实际执行结果和任务指令。再按轨迹整理数据，关联机器人与相机编号、标定、坐标系、单位、控制频率和成功标签。训练前先按任务需要划分轨迹，再用训练集计算归一化统计。任取一条训练样本，都应能追溯到它用了哪一帧观测和哪一条指令。

**易错**：不要只说收了一些视频，VLA 数据最关键的是 observation-action-time 三者可追溯。

</details>

<details class="qa" id="q60">
<summary><span class="lv lv-l1">L1</span> <span class="freq">补充</span> <b>Q60</b> · 多频率传感器如何时间同步？为什么必须同步？</summary>

**答**：真实机器人里相机、关节、力传感器和控制器频率通常不同，我会先统一时钟或记录硬件时间戳，再以策略训练的采样频率生成样本。相机取最近且不晚于样本时刻的帧，或在估计相机链路延迟后做 offset 校正；高频关节和力信号再按样本时刻插值、均值 / 末值聚合。同步的目的不是让底层控制降频，底层伺服仍常见于数百 Hz 到 1 kHz，而是让模型看到的 observation 对应它要模仿的 action。

**易错**：错位一两帧在视频里不明显，但 BC 会学成滞后控制，真机表现就是抓取慢半拍、接触时过冲。

</details>

<details class="qa" id="q61">
<summary><span class="lv lv-l1">L1</span> <span class="freq">补充</span> <b>Q61</b> · 机器人数据异常值如何清洗？归一化怎么做？</summary>

**答**：清洗要分三层：帧级异常，如图像黑屏、时间戳跳变、关节速度尖峰；片段级异常，如遥操作中断、夹爪未响应；episode 级异常，如任务失败或碰撞。普通 BC 通常以成功演示和有效动作片段为主，明显坏帧和无效 episode 不直接混入同一个监督目标；如果失败片段带有恢复动作、偏好标注或奖励信息，可以用于恢复策略、offline RL、偏好学习，甚至作为纠错示范的一部分。归一化上，图像按 backbone 要求做 mean / std，proprio 和 action 用训练集均值方差或固定物理范围，夹爪二值 / 连续值要单独处理。

**易错**：归一化统计只能 fit 训练集；用全量数据统计就是数据泄露。

</details>

<details class="qa" id="q62">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>Q62</b> · 多任务混合训练 vs 单任务微调怎么取舍？什么时候会互相干扰？</summary>

**答**：多任务混训适合想要泛化能力，尤其任务共享视觉、抓取、放置等底层技能时，它能让模型学到更稳的表征；单任务微调适合上线前追求某个任务的成功率和稳定性。互相干扰通常出现在任务动作分布冲突、语言指令不清、数据量极不均衡，或机器人形态不同却硬混时。工程上会用 task balancing、按任务采样、混入旧任务数据、LoRA adapter，或先通用预训练再小学习率微调。

**易错**：多任务不必然提升，防遗忘也不是靠混在一起自动解决，要靠采样比例、保留集和分任务评测。

</details>

<details class="qa" id="q63">
<summary><span class="lv lv-l1">L1</span> <span class="freq">补充</span> <b>Q63</b> · 训练中 loss 下降但真机成功率不升，怎么排查？</summary>

**答**：我会先判断这是离线指标和闭环执行不一致。第一步看 validation loss 是否同步下降，排除过拟合；第二步按任务、物体、场景、操作者分桶统计成功率和失败类型；第三步回放模型输出，看动作是否平滑、是否饱和、夹爪时机是否错；第四步查数据切分、归一化、坐标系、action delay 和推理频率。很多时候 loss 下降只是模型更会拟合平均动作，真机需要的是闭环纠偏和关键接触时刻的正确动作。

**易错**：不要只盯总 loss；机器人策略要看 rollout 视频、动作分布和真机分桶成功率。

</details>

<details class="qa" id="q64">
<summary><span class="lv lv-l1">L1</span> <span class="freq">补充</span> <b>Q64</b> · 真机上机械臂停滞、动作不连续或漂移，怎么排查？</summary>

**答**：我会按模型输出、通信链路、控制器、机器人状态四层排。先记录模型 action、反归一化 action、发送到控制器的 command、机器人实际 joint / EEF 轨迹，确认是不是单位、坐标系、限幅或 action chunk 拼接出了问题；再查推理耗时和通信延迟，看是否控制频率掉帧；最后看 IK 是否到奇异点、关节限位、安全保护或速度 / 加速度约束触发。漂移常见于相对动作累积误差，停滞常见于动作被安全层裁掉或夹爪 / 末端坐标系错。

**易错**：不要一句话归因模型不行，必须用日志对齐 commanded、desired 和 actual trajectory。

</details>

<details class="qa" id="q65">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>Q65</b> · 长序列任务成功率低，或物体随机摆放就失败，原因和优化？</summary>

**答**：长序列失败通常是复合误差，前面每一步的小偏差都会把后续状态带出训练分布；随机摆放失败则多半是视觉定位、相机外参、深度尺度、语言 grounding 或训练数据覆盖不足。优化上，短期可以加 action chunking、重规划频率、失败恢复数据和关键子任务检测；数据上要做位置、背景、光照、物体实例的覆盖；架构上可用分层规划，把长任务拆成 pick、place、open 等技能。

**易错**：随机化不是只换背景图，末端与物体的几何关系、遮挡和接触状态也要覆盖。

</details>

<details class="qa" id="q66">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>Q66</b> · 如果加触觉、力反馈或 3D 信息，数据采集和模型要怎么改？</summary>

**答**：加这些模态首先是数据问题：触觉、力、点云都要有时间戳、标定和单位；力传感器要视安装方式做 bias / gravity compensation；点云要处理外参、深度尺度和缺失点。模型上可以把 3D 用 point encoder 或 voxel / BEV encoder，触觉和力用 MLP / Transformer 编成 token，再和视觉语言 token 融合。输出端是否预测力或阻抗目标取决于底层控制栈；很多项目只是把力觉作为 observation 和安全约束，不直接让 VLA 输出力。

**易错**：模态越多不一定越好；同步、标定和噪声处理不到位会让模型更不稳定。

</details>

<details class="qa" id="q67">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>Q67</b> · 本地评测、官方榜单和真机结果不一致，怎么解释和验证？</summary>

**答**：我会把三者看成不同分布。本地评测可能和训练集接近，官方榜单强调标准 benchmark，真机还多了延迟、标定、控制器和环境扰动。解释时先确认 action space、图像预处理、相机视角、任务成功定义和容差是否一致，再看是否用了同一 checkpoint、同一归一化统计和同一推理频率。验证上要固定随机种子和评测脚本，同时保留 rollout 视频和失败分类，最后用真机 A / B test 决策。

**易错**：榜单高不代表真机稳，真机低也不一定是模型差，可能是部署接口或标定错。

</details>

<details class="qa" id="q68">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>Q68</b> · LoRA / PEFT 微调 VLA 时冻结哪里？怎么验证没有灾难性遗忘？</summary>

**答**：常见做法是冻结大部分视觉 backbone 和语言 backbone，只在 LLM attention / MLP 的低秩矩阵、action head 或 projector 上训练；数据很少时冻结更多，数据充足且 embodiment 差异大时可以开放 action head、adapter 或后几层。验证不能只看新任务成功率，还要保留一组旧任务、基础语言理解和原始机器人任务作为 replay eval，看是否出现旧任务成功率下降、语言指令理解退化或动作分布漂移。

**易错**：LoRA 省显存但不自动防遗忘；学习率、rank、训练步数和 replay 数据同样关键。

</details>

---

## 分层协作

<details class="qa qa-topic" id="q69">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q69</b> · 策略调用频率、动作执行频率与底层控制频率有什么区别？</summary>

**答**：策略调用频率是每秒重新运行模型的次数；动作执行频率是每秒向控制器下发多少个动作目标；底层控制频率是利用本体反馈更新执行器指令的速度。一次策略推理可以产生多个动作，因此三者不必相同。频率应按模型延迟、环境变化速度和控制器带宽选，并检查最坏延迟、抖动与观测时效。

**易错**：高频下发旧动作不等于高频感知与决策；S0／1／2 的编号也不自带固定 Hz。

**参考资料**：[RTC 作者说明](https://www.pi.website/research/real_time_chunking)、[ROS 2 实时系统说明](https://design.ros2.org/articles/realtime_background.html)。

</details>

<details class="qa qa-topic" id="q70">
<summary><span class="lv lv-l3">L3</span> <span class="freq">专题补充·非面经</span> <b>Q70</b> · 快慢系统异步运行时，怎样处理旧观测、新目标和动作块冲突？</summary>

**答**：可按以下思路设计协作接口：给观测、子目标与动作块记录时间戳、版本和有效期。S1 在 S2 计算期间继续依据新观测执行仍有效的目标；新结果返回后，先检查目标是否过期或已被替代，再在可控边界切换。切换动作块时，核对哪些动作已经执行，哪些已进入执行队列且无法撤回，再接上新动作。目标失效、超时或接触异常时，按硬件和任务预设停止、保持或回退，并反馈给上层。

**易错**：异步不等于把请求并行发出就完成协作；平滑拼接不能保证动作可行，停止或保持也需按场景验证。

**参考资料**：[Helix 官方架构与训练](https://www.figure.ai/news/helix)、[RTC 作者说明](https://www.pi.website/research/real_time_chunking)、[ROS 2 实时系统说明](https://design.ros2.org/articles/realtime_background.html)。本答为依据异步控制原则整理的工程建议，不代表所引系统逐项采用了上述接口。

</details>

<details class="qa qa-topic" id="q71">
<summary><span class="lv lv-l2">L2</span> <span class="freq">专题补充·非面经</span> <b>Q71</b> · 分层架构和端到端训练冲突吗？怎样判断是否需要分层？</summary>

**答**：分层描述模块职责，端到端训练描述损失能否跨模块联合优化，两者并不冲突。Helix 和 GR00T N1 都有职责分工，也有联合训练。是否分层取决于语义推理与控制的时延差异、动作接口、数据条件和调试需求。可以比较单体策略与分层方案的成功率、响应延迟、错误恢复和维护成本。

**易错**：不能把分层等同于独立训练，也不能把端到端等同于一个网络直接输出力矩；选型要说明收益与接口代价。

**参考资料**：[Helix 官方架构与训练](https://www.figure.ai/news/helix)、[GR00T N1 原论文](https://arxiv.org/abs/2503.14734)。

</details>

---

## 手撕代码

<details class="qa qa-handcoding" id="h01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>✍ H01</b> · 手撕 Behavior Cloning（连续 / 离散动作）</summary>

**考察点**：BC 本质是监督学习；连续 MSE / Gaussian NLL、离散 CE；根本限制是 distribution shift（无 reward 信号）。

**实现**：

```python
import torch
import torch.nn.functional as F

def bc_loss_mse(pi, s, a_star):
    # 连续 deterministic：action 须先归一化到 [-1,1]，否则量纲不一压不住
    return F.mse_loss(pi(s), a_star)

def bc_loss_gaussian(pi, s, a_star, log_std_min=-5.0, log_std_max=2.0):
    # 连续 stochastic：模型出 μ, log_σ；clamp log_σ 防数值发散
    mu, log_std = pi(s)
    log_std = log_std.clamp(log_std_min, log_std_max)
    # -log N(a*; μ, σ) 的可降项：0.5·((a-μ)/σ)² + log σ + const
    return (0.5 * ((a_star - mu) / log_std.exp()).pow(2) + log_std).sum(-1).mean()

def bc_loss_ce(pi, s, a_token):
    # 离散（OpenVLA-style）：a_token 是离散 bin id
    return F.cross_entropy(pi(s), a_token)
```

**易错**：把 BC 当 RL；忘 action 归一化；`log_σ` 不 clamp 数值发散；离散用 MSE（应 CE）。

</details>

<details class="qa qa-handcoding" id="h02">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×8</span> <b>✍ H02</b> · 手撕 Diffusion Policy 训练 step（DDPM ε-prediction）</summary>

**考察点**：`x_t=√ᾱ_t·x_0+√(1-ᾱ_t)·ε`；ε-prediction 目标；视觉 obs 作为 cross-attn condition。

**实现**：

```python
import torch
import torch.nn.functional as F

def make_alpha_bar(T=1000):
    # cosine schedule (Nichol & Dhariwal)：ᾱ_t = f(t)/f(0)，比 linear 末段更稳
    steps = torch.arange(T + 1) / T
    f = torch.cos((steps + 0.008) / 1.008 * torch.pi / 2).pow(2)
    return (f / f[0])[1:]  # 长度 T，单调递减，保证 1-ᾱ_t ∈ (0,1)

def dp_train_step(model, x0, cond, alpha_bar):
    # x0: [B, H, action_dim] 未来 H 步 action chunk
    # cond: [B, D_cond] 视觉特征（不能漏，否则退化为无条件采样）
    B = x0.size(0)
    t = torch.randint(0, len(alpha_bar), (B,), device=x0.device)
    ab = alpha_bar.to(device=x0.device, dtype=x0.dtype)[t].view(B, 1, 1)  # 广播到 [B,H,action_dim]
    eps = torch.randn_like(x0)
    xt = ab.sqrt() * x0 + (1 - ab).sqrt() * eps  # forward q(x_t|x_0)
    eps_pred = model(xt, t, cond=cond)
    return F.mse_loss(eps_pred, eps)  # ε-prediction 目标
```

**易错**：漏掉视觉 cond 进 UNet；把 action 当图像 spatial 维；推理 K 步太多（DDIM 10-50 即可）；不用 EMA 生成抖。

</details>

<details class="qa qa-handcoding" id="h03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>✍ H03</b> · 手撕 ACT action chunking loss</summary>

**考察点**：chunk 长度 k 缓解 distribution shift；CVAE latent z 建模动作多模态；temporal ensemble 推理。

**实现**：

```python
import torch
import torch.nn.functional as F

def act_loss(decoder, encoder, qpos, action_chunk, cond, beta=10.0):
    # action_chunk: [B, k, action_dim]；cond: 视觉特征
    # encoder 输入 [qpos, action_chunk]，[CLS] token 出 μ, log_σ²
    mu, logvar = encoder(qpos, action_chunk)             # [B, z_dim] each
    std = (0.5 * logvar).exp()
    z = mu + std * torch.randn_like(std)                  # 训练时采样 (reparam)
    # decoder：cross-attn(query=fixed pos, k/v = cond ⊕ qpos ⊕ z)
    a_hat = decoder(qpos=qpos, cond=cond, z=z)            # [B, k, action_dim]
    # 重建损失用 L1（ACT 论文实验上比 MSE 更稳）
    recon = F.l1_loss(a_hat, action_chunk)
    # KL(q‖N(0,I)) 闭式
    kl = 0.5 * (mu.pow(2) + logvar.exp() - 1 - logvar).sum(-1).mean()
    return recon + beta * kl

def act_inference(decoder, qpos, cond, z_dim):
    # 推理时 z=0 不再采样，避免 latent 抖动
    z = torch.zeros(qpos.size(0), z_dim, device=qpos.device)
    return decoder(qpos=qpos, cond=cond, z=z)
```

**易错**：chunk 太短退化为 BC；β 太大压死 latent；推理仍从 latent 采样导致抖动；recon 用 MSE 反而不如 L1 稳。

</details>

<details class="qa qa-handcoding" id="h04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>✍ H04</b> · 手撕 OpenVLA 风格 action token CE loss</summary>

**考察点**：连续动作离散到 256 bin → LM head next-token CE；OpenVLA 先用每维第 1 与 99 百分位界定范围，再在归一化范围内等宽切分；此处演示等宽分箱和自回归损失，复用原检查点时须严格匹配官方 tokenizer 的分箱边界和词表编号。

**实现**：

```python
import torch
import torch.nn.functional as F

def fit_bins_quantile(actions, n_bin=256):
    # 按每维第 1、99 百分位定范围，在范围内等宽分箱。
    limits = actions.new_tensor([0.01, 0.99])
    low, high = torch.quantile(actions, limits, dim=0)
    t = torch.linspace(0, 1, n_bin + 1, device=actions.device, dtype=actions.dtype)
    return low[:, None] + (high - low)[:, None] * t


def discretize(action, bins, vocab_offset):
    # action: [B, D]；bins: [D, n_bin+1]
    # 用 bucketize 找落在哪个区间 → token id（偏移到词表预留段）
    token_ids = torch.stack([
        torch.bucketize(action[:, d], bins[d, 1:-1])  # 去掉首尾哨兵
        for d in range(action.size(1))
    ], dim=1)
    return token_ids + vocab_offset  # 落到词表预留的 action token 段

def openvla_loss(logits, target_ids, action_mask):
    # logits: [B, L, V]；target_ids: [B, L]；action_mask 仅在 action token 处为 1
    # 屏蔽 prompt/image token 的 loss，只学 action 段
    logits, target_ids, action_mask = logits[:, :-1], target_ids[:, 1:], action_mask[:, 1:]
    return F.cross_entropy(logits.transpose(1, 2), target_ids,
                           reduction='none').mul(action_mask).sum() / action_mask.sum().clamp(min=1)
```

**易错**：用全局 min/max 切 bin 长尾压缩；mask 后 target_ids 仍要是合法 vocab id（用 `ignore_index=-100` 时改写法）；推理用 sampling 而非 argmax 致动作抖。

</details>

<details class="qa qa-handcoding" id="h05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>✍ H05</b> · 手撕 CLIP / InfoNCE 对比损失</summary>

**考察点**：对称 CE；温度 τ 用可学的 `exp(t)` + clamp；为何 i→t 与 t→i 各算一次（对齐两个方向）。

**实现**：

```python
import torch
import torch.nn as nn
import torch.nn.functional as F

class CLIPLoss(nn.Module):
    def __init__(self, init_t=0.07):
        super().__init__()
        # 学 log(1/τ)；用 exp 保证 τ>0；clamp 防梯度爆炸
        self.log_inv_t = nn.Parameter(torch.tensor(1.0 / init_t).log())

    def forward(self, img_feat, txt_feat):
        # 必须 L2 归一化，否则点积≠cosine
        img_emb = F.normalize(img_feat, dim=-1)
        txt_emb = F.normalize(txt_feat, dim=-1)
        # 对照官方 CLIP：clamp log(1/τ) ≤ ln(100) ≈ 4.605
        scale = self.log_inv_t.clamp(max=4.605).exp()
        logits = scale * img_emb @ txt_emb.T  # [N, N]
        labels = torch.arange(img_emb.size(0), device=img_emb.device)
        # 对称：i→t 沿行做 softmax；t→i 沿列做 softmax
        return (F.cross_entropy(logits, labels) +
                F.cross_entropy(logits.T, labels)) / 2
```

**易错**：忘 L2 归一化点积≠cosine；τ 未 clamp 梯度爆炸；batch 太小负样本不足；只算单向 CE 失对称性。

</details>

<details class="qa qa-handcoding" id="h06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>✍ H06</b> · 手撕 DAgger（数据聚合）训练流程</summary>

**考察点**：解决 BC 的 distribution shift；每轮 rollout 拿专家标注新数据回灌；β-mix 早期靠专家、后期靠 π。

**实现**：

```python
import random

def dagger_train(pi, expert, env, train_fn, n_iter=10, rollout_T=200):
    # train_fn(pi, dataset) -> 新 pi；专家与环境为黑箱
    dataset = expert.collect()  # D_0：纯专家轨迹（先 BC 起步）
    pi = train_fn(pi, dataset)
    for i in range(1, n_iter + 1):
        beta = max(0.05, 0.9 ** i)  # 退火不要太快，保留早期专家引导
        obs = env.reset()
        traj_obs, traj_act = [], []
        for _ in range(rollout_T):
            # β-mix rollout：以 β 用专家动作走、否则用 π；标注始终来自专家
            a_exec = expert.act(obs) if random.random() < beta else pi.act(obs)
            traj_obs.append(obs)
            traj_act.append(expert.act(obs))  # 关键：标注用专家在该 obs 的动作
            obs, _, done, _ = env.step(a_exec)
            if done:
                break
        dataset.extend(list(zip(traj_obs, traj_act)))  # 只加不替换
        pi = train_fn(pi, dataset)
    return pi
```

**易错**：标注用执行动作而非专家在该 obs 的动作（破坏 DAgger 本质）；β 退火太快首轮就全靠 π；数据集替换而非累加；忽略 query 选择策略致标注爆炸。

</details>

<details class="qa qa-handcoding" id="h07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>✍ H07</b> · 手撕 cross-attention（视觉-语言融合）</summary>

**考察点**：与 self-attn 唯一区别 = K/V 来自另一序列；输出长度跟 Q；mask 形状 `[L_q, L_kv]`。

**实现**：

```python
import math
import torch.nn as nn
import torch.nn.functional as F

class CrossAttention(nn.Module):
    def __init__(self, d_q, d_kv, d_model, h):
        super().__init__()
        assert d_model % h == 0
        self.h, self.d_k = h, d_model // h
        self.Wq = nn.Linear(d_q, d_model)
        self.Wk = nn.Linear(d_kv, d_model)  # K/V 从另一序列投影
        self.Wv = nn.Linear(d_kv, d_model)
        self.Wo = nn.Linear(d_model, d_model)

    def forward(self, x_q, x_kv, mask=None):
        # x_q: [B, Lq, d_q]; x_kv: [B, Lkv, d_kv]
        B, Lq, _ = x_q.shape
        Lkv = x_kv.size(1)
        q = self.Wq(x_q).view(B, Lq, self.h, self.d_k).transpose(1, 2)
        k = self.Wk(x_kv).view(B, Lkv, self.h, self.d_k).transpose(1, 2)
        v = self.Wv(x_kv).view(B, Lkv, self.h, self.d_k).transpose(1, 2)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d_k)
        if mask is not None:  # mask: [B, 1, Lq, Lkv]
            scores = scores.masked_fill(mask, float('-inf'))
        out = F.softmax(scores, -1) @ v  # 输出长度 = Lq
        return self.Wo(out.transpose(1, 2).contiguous().view(B, Lq, -1))
```

**易错**：把 K/V 也从 `x_q` 投影（变 self-attn）；mask 形状按 self-attn 设；V 忘换序列。

</details>

<details class="qa qa-handcoding" id="h08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>✍ H08</b> · 手撕 KV cache（增量解码）</summary>

**考察点**：预填充后，每步只计算新 token 的 Q、K、V；旧 K/V 复用而非重算；显存随序列线性增长。

**实现**：

```python
import math
import torch
import torch.nn.functional as F

def attn_with_kv_cache(q_new, k_new, v_new, kv_cache, layer_idx):
    # q_new/k_new/v_new: 当前 step token 的 q,k,v，形状 [B, h, 1, d_k]
    # kv_cache[layer_idx] = (K_past, V_past)，shape [B, h, L_past, d_k]
    if kv_cache[layer_idx] is None:
        K, V = k_new, v_new  # prefill 首步
    else:
        K_past, V_past = kv_cache[layer_idx]
        # 沿序列维 concat；旧 K/V 不再重算（这是 cache 核心）
        K = torch.cat([K_past, k_new], dim=2)
        V = torch.cat([V_past, v_new], dim=2)
    kv_cache[layer_idx] = (K, V)  # 写回
    d_k = q_new.size(-1)
    # decode 单步只算 [B,h,1,L_new] 的 scores，不需要 causal mask
    scores = q_new @ K.transpose(-2, -1) / math.sqrt(d_k)
    return F.softmax(scores, -1) @ V  # [B, h, 1, d_k]
```

**易错**：每步把整段重算（失去 cache 意义）；忘对新 K 也加 RoPE（位置错）；显存爆但没 paged 管理；并发请求共享同一 cache。

</details>

<details class="qa qa-handcoding" id="h09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">补充</span> <b>✍ H09</b> · 手撕 Flow Matching 训练 step</summary>

**考察点**：这是 rectified / linear path 版本的 Flow Matching。把归一化后的动作 $x_1$ 和噪声 $x_0$ 连成直线路径，随机采样 $t$ 得到 $x_t=(1-t)x_0+t x_1$，目标速度是 $v^*=x_1-x_0$，模型学习 $v_\theta(o,x_t,t)$。

**实现**：

```python
import torch
import torch.nn.functional as F

def flow_matching_loss(model, obs, action):
    # action 通常先归一化；形状可为 [B, D] 或 [B, horizon, D]
    x1 = action
    x0 = torch.randn_like(x1)
    t_shape = (x1.size(0),) + (1,) * (x1.ndim - 1)
    t = torch.rand(t_shape, device=x1.device, dtype=x1.dtype)
    xt = (1 - t) * x0 + t * x1
    v_target = x1 - x0
    v_pred = model(obs, xt, t)
    return F.mse_loss(v_pred, v_target)
```

**推理**：从噪声动作开始，用欧拉积分多步更新：$x \leftarrow x + \Delta t \cdot v_\theta(o,x,t)$，最后得到单步 action 或 action chunk。

**易错**：不要把 Flow Matching 说成预测噪声 $\epsilon$；这里回归的是速度场。也不要说所有 Flow Matching 都必须用这条直线路径，它只是机器人动作生成里常见、好讲的一种形式。

</details>
