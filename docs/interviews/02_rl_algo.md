# 卷二 · 强化学习算法

介绍 PPO、SAC、离线强化学习等算法的原理、区别和使用场景。

共 53 道问答，其中 10 道手撕题。

[返回主册](../index.html)

---

## 策略优化基础

<details class="qa" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×15</span> <b>Q01</b> · on-policy 和 off-policy 的区别？各自有哪些代表算法？</summary>

**答**：同策略学习用所评估的策略收集轨迹，代表算法有 REINFORCE、A2C 和 PPO。PPO 每轮先固定采样策略，再用同一批轨迹更新几轮，随后重新采样。离策略学习允许采样策略和目标策略不同，例如 DQN、TD3 和 SAC 可以从经验回放中反复取样。旧数据是否有用，还取决于它是否覆盖目标策略可能采取的动作。

**易错**：SAC 是 off-policy，PPO 虽然用了重要性采样，但用旧数据的 epoch 数很少（通常 3-10 epoch），学术上仍归 on-policy；不要说PPO 是 off-policy。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×12</span> <b>Q02</b> · 策略梯度定理是什么？为什么要减去 baseline？</summary>

**答**：**策略梯度定理**：$\nabla_\theta J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}\!\left[\sum_t \nabla_\theta \log \pi_\theta(a_t|s_t) \cdot G_t\right]$，其中 $G_t$ 是从时刻 $t$ 起的累积回报。

**为什么减 baseline**：$G_t$ 方差极大（随机轨迹可达 $\pm$几百），导致梯度噪声大、收敛慢。减去与动作无关的 baseline $b(s_t)$（常取 $V^\pi(s_t)$）后：
- **不影响期望**（$b$ 与动作无关，减去后梯度期望不变）
- **方差显著降低**：$G_t - V(s_t)$ 是优势的样本估计，给定状态和动作后的条件期望才等于真实优势，只保留这个动作比平均好多少的信号

**易错**：baseline 必须与动作 $a_t$ 无关，否则会引入 bias；用 $V(s_t)$ 作 baseline 是最常见选择。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×12</span> <b>Q03</b> · Actor-Critic 框架是什么？与纯 Policy Gradient 的区别？</summary>

**答**：Actor 根据状态决定动作，Critic 则估计状态或动作的长期价值。REINFORCE 通常要等回合结束，才能知道某个动作之后实际得到了多少回报。Actor-Critic 可以把当前奖励与下一状态的价值估计合起来，提前更新策略。这样常能降低更新的波动，但价值估计不准时，也会把偏差传给策略。

**易错**：AC 的两网络说法是概念层面；实际实现中 Actor 和 Critic 常共享前几层特征，只在输出头分叉。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×10</span> <b>Q04</b> · GAE（Generalized Advantage Estimation）是什么？λ 怎么控制 bias-variance 权衡？</summary>

**答**：**GAE** 在 MC 高方差 ($\lambda=1$) 与 TD 低方差但有 bias ($\lambda=0$) 之间用指数加权插值：

$$\hat{A}_t^{\text{GAE}(\gamma,\lambda)} = \sum_{l=0}^{\infty}(\gamma\lambda)^l \delta_{t+l}, \quad \delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$$

- $\lambda \to 1$：接近 MC，方差大、bias 小；
- $\lambda \to 0$：接近单步 TD，方差小、bias 大；
- 一组常见起始值：**$\lambda \approx 0.95$, $\gamma \approx 0.99$**。

**PPO 与 GAE**：PPO 的策略梯度目标 $\mathbb{E}[\min(r_t\hat{A}_t, \text{clip}(r_t,1\pm\varepsilon)\hat{A}_t)]$ 需要 $\hat{A}_t$，GAE 提供低方差的 $\hat{A}_t$ 估计，是 PPO 稳定收敛的关键。

**易错**：GAE 不是 PPO 专属，TRPO/A3C 也用；但 PPO + GAE 是当前最常见组合。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q05</b> · A3C 和 A2C 的区别？为什么 A3C 提出时被认为是突破？</summary>

**答**：A3C 让多个工作进程分别与环境交互，各自把梯度提交给共享模型。不同进程走过的轨迹不尽相同，可以减弱连续样本之间的相关性，也无需保存庞大的回放缓冲区。A2C 则等待各进程完成同一轮采样，再统一更新。同步方式便于合批计算，异步方式减少等待，但不同进程看到的参数可能略有滞后。

**易错**：A3C 不是 off-policy，仍是 on-policy；它的异步不仅体现在采样上，各工作进程还会分别向共享参数提交更新，不是说能复用旧数据。

</details>

<details class="qa" id="q06">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×10</span> <b>Q06</b> · TD 误差（TD error）是什么？和 Bellman 方程有什么关系？</summary>

**答**：**TD 误差**（时序差分误差）：$\delta_t = r_t + \gamma V(s_{t+1}) - V(s_t)$，表示实际得到的 bootstrap 估计与当前估计之差。

**与 Bellman 方程的关系**：Bellman 期望方程 $V^\pi(s) = \mathbb{E}[r + \gamma V^\pi(s')]$，若 $V$ 满足 Bellman 方程，则 $\mathbb{E}[\delta_t] = 0$；TD 学习就是用随机梯度把 $\delta_t$ 向 0 推。

**核心作用**：① 提供单步可计算的 critic 更新信号（不需等轨迹结束）；② 等于 GAE 公式里的 $\delta_{t+l}$ 基本单元；③ Prioritized Replay 用 $|\delta_t|$ 衡量样本重要性。

**易错**：$\delta_t$ 是带符号的误差，正值表示实际比预期好、负值表示实际比预期差；直接用 $\delta_t^2$ 做损失就是 critic 的 MSE loss。

</details>

<details class="qa" id="q07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q07</b> · 重要性采样（Importance Sampling）在 RL 中的作用？PPO 怎么用的？</summary>

**答**：**重要性采样（IS）**：当数据分布 $q$ 与目标分布 $p$ 不一致时，用比值 $w = p(x)/q(x)$ 纠正：$\mathbb{E}_p[f(x)] = \mathbb{E}_q[w \cdot f(x)]$。

**RL 中的用途**：① 允许 on-policy 算法用旧策略数据做多轮 mini-batch 更新（提升数据效率）；② off-policy 评估（用行为策略数据评估目标策略）。

**PPO 怎么用**：定义比值 $r_t(\theta) = \pi_\theta(a|s) / \pi_{\theta_{\text{old}}}(a|s)$，梯度目标变为：
$$L^{\text{CLIP}} = \mathbb{E}_t\!\left[\min\!\left(r_t \hat{A}_t, \text{clip}(r_t, 1-\varepsilon, 1+\varepsilon)\hat{A}_t\right)\right]$$
**Clip 机制**不是 IS 本身，而是限制 $r_t$ 偏离 1 太远（$\varepsilon$ 通常 0.2），防止比值失控、方差爆炸。

**易错**：PPO 的 clip 只影响梯度计算，不是完整 IS 校正；仅当最小值选中常数截断分支时，该样本的策略项梯度为零；其他样本和共享参数仍能改变这个动作的概率。

</details>

<details class="qa" id="q08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q08</b> · 多步回报（n-step return）是什么？和 TD(0) / MC 的关系？</summary>

**答**：**n-step return**：$G_t^{(n)} = r_t + \gamma r_{t+1} + \ldots + \gamma^{n-1}r_{t+n-1} + \gamma^n V(s_{t+n})$，即向前展 n 步后接 bootstrap。

**关系**：
- $n=1$：单步 TD（TD(0)）；低方差、高 bias（V 估计不准影响大）
- $n \to \infty$：蒙特卡洛（MC）；高方差、零 bias（用真实 G）
- 中间值：bias-variance 权衡；$\lambda$-return（GAE 是其指数加权版本）

**实务选 n 的经验**：短任务（episode < 50 步）可用较大 n；长任务（> 500 步）n 过大会导致方差爆炸，通常 n=3-10 + GAE。

**易错**：TD(λ) 和 GAE 的关系：GAE 用一段轨迹上的 TD 残差估计优势，轨迹可以来自刚采样的当前策略。TD(λ) 则用多步信息更新价值估计；计算方法不同，但在正向累积 δ 的公式上等价。

</details>

---

## PPO / TRPO

<details class="qa" id="q09">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×18</span> <b>Q09</b> · PPO 的 Clip 机制是什么？为什么 ε 通常取 0.2？</summary>

**答**：**PPO（Proximal Policy Optimization, Schulman 2017）**的核心是 Clip 目标：

$$L^{\text{CLIP}}(\theta) = \mathbb{E}_t\!\left[\min\!\left(r_t\hat{A}_t,\ \text{clip}(r_t, 1-\varepsilon, 1+\varepsilon)\hat{A}_t\right)\right]$$

其中 $r_t = \pi_\theta / \pi_{\theta_\text{old}}$。

**直觉**：advantage 为正时想升高 $r_t$，但若 $r_t > 1+\varepsilon$ 已涨太多，clip 截断梯度，防止过激更新；advantage 为负时同理，$r_t < 1-\varepsilon$ 则截断。先设上下限、再取 min确保保守更新。

**ε = 0.2**：原论文实验采用的一个取值；太小更新保守、样本浪费；太大接近无约束 PG。RLHF 常用 0.1-0.2。

**易错**：概率比超过阈值后，只有落在截断分支的那部分目标不再提供更新动力。PPO 不会把新策略的所有动作概率强行限制在区间内。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×14</span> <b>Q10</b> · TRPO 和 PPO 的联系与区别？为什么 PPO 更流行？</summary>

**答**：**TRPO（Trust Region PO, Schulman 2015）**：用二阶优化（共轭梯度 + Hessian-vector 乘积）在**KL 约束** $D_\text{KL}(\pi_{\theta_\text{old}} \| \pi_\theta) \le \delta$（旧策略到新策略的 KL）下求最优更新；理论保证单调策略改进。

**PPO**：TRPO 的轻量化替代，用 clip 机制隐式限制策略变化，**不需要共轭梯度**，一阶优化（Adam）即可；代码量从数百行降到数十行。

| | TRPO | PPO-Clip |
|---|---|---|
| 约束方式 | 显式 KL 约束 | Clip ratio |
| 优化器 | 二阶（CG+线搜） | 一阶（Adam） |
| 代码复杂度 | 高 | 低 |
| 效果 | 理论保证单调 | 实务近似等效 |
| 分布式 | 难 | 容易 |

**实现上的取舍**：TRPO 近似求解带 KL 约束的更新。PPO 的裁剪目标可直接用一阶优化器和小批量数据训练。两者的回报仍取决于任务与超参数。

**易错**：TRPO 的单调改进在神经网络参数化下只是近似保证（Fisher 矩阵近似），并非绝对。

</details>

<details class="qa" id="q11">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q11</b> · PPO 的 entropy bonus 是什么？什么时候需要加？</summary>

**答**：**Entropy bonus**：在 PPO 目标里加 $\beta \cdot \mathcal{H}[\pi_\theta(\cdot|s)]$（策略熵），鼓励策略保持随机性。

**直觉**：若策略过早收敛（熵趋 0），actor 只会走一条路，探索停止，这在稀疏奖励 / 多峰任务中灾难性。熵 bonus 提供额外梯度驱动策略多尝试几种动作。

**什么时候用**：① 奖励稀疏（初期没信号，需探索维持）；② 离散动作空间（熵易计算 $-\sum p \log p$）；③ 任务有多条最优路径（不想早期锁死一条）。

**什么时候不加**：连续控制精细任务（机械臂插针）。过多探索引入噪声反而有害；SAC 已内置熵最大化，不需要额外加。

**超参 $\beta$ 建议**：通常 0.01-0.05；RLHF 场景有时用 0.001 以下（微调阶段需保守）。

**易错**：熵奖励的作用是维持探索。策略变得更随机不代表任务完成得更好，系数要结合实际成功率和动作波动选择。

</details>

<details class="qa" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q12</b> · PPO 训练的完整流程是什么（采样 → 优势估计 → 多轮更新 → 截断）？</summary>

**答**：**PPO 一个迭代周期**：

1. **Rollout**：用 $\pi_{\theta_\text{old}}$ 交互 T 步，存 $(s_t, a_t, r_t, s_{t+1}, \log\pi_\text{old})$。
2. **GAE**：计算 $\hat{A}_t$ + target value $\hat{V}_t = \hat{A}_t + V_\phi(s_t)$。
3. **多 epoch 更新**：mini-batch 采样 K 次（K=3-10），计算 Actor $L^{\text{CLIP}}$ + Critic MSE + entropy bonus（可选）。
4. **Early stopping**：KL 超阈值时提前退出 epoch。
5. 更新 $\theta_\text{old} \leftarrow \theta$，重复。

**关键超参**：T（256-2048）、batch（32-256）、K（3-10）、ε（0.2）、λ（0.95）。

**易错**：这里的多轮更新使用同一批近期轨迹。若策略已经偏离采样时的版本，继续反复训练这批数据可能适得其反。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>Q13</b> · PPO 在机器人连续控制中常见的失败模式有哪些？如何诊断？</summary>

**答**：先把成功率、奖励和执行录像放在一起看。奖励高但任务失败，优先查成功判据和奖励漏洞。回报突然下降时，再检查策略变化幅度、动作熵和价值估计误差。始终没有成功轨迹时，应先改善探索或从简单任务起步。仿真表现好、真机表现差，则分别检查视觉、动作单位和控制延迟。不同失败原因需要不同干预。

**易错**：训练早期若策略熵迅速下降，说明动作选择可能过早集中。先检查奖励是否偏向某个动作，以及采样是否充分，再判断是否要改裁剪范围。

</details>

---

## SAC / TD3 / DDPG

<details class="qa" id="q14">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×14</span> <b>Q14</b> · SAC 是什么？max-entropy 框架的直觉是什么？temperature α 怎么自动调？</summary>

**答**：**SAC（Soft Actor-Critic, Haarnoja 2018）**：最大熵 RL 框架下的 off-policy Actor-Critic，目标不是最大化期望回报，而是：

$$J(\pi) = \mathbb{E}\!\left[\sum_t r(s_t, a_t) + \alpha \cdot \mathcal{H}[\pi(\cdot|s_t)]\right]$$

**Max-entropy 直觉**：最大化奖励 + 策略熵 → 策略在等效动作间均匀分布。好处：探索强、多峰奖励自然处理、扰动后鲁棒恢复。

**Temperature α 自动调节**（SAC v2）：设目标熵 $\bar{\mathcal{H}} = -|\mathcal{A}|$，优化 $\min_\alpha \mathbb{E}[-\alpha(\log\pi_\theta + \bar{\mathcal{H}})]$。熵低 → α 升（多探索）；熵高 → α 降（多利用）。初始 α ≈ 0.2，之后自适应。

**易错**：α 不是探索率，是正则权重；SAC 无 ε-greedy，策略随机性即探索来源；自动调温和固定温度都是有效配置，实际选择取决于目标熵和验证结果。

</details>

<details class="qa" id="q15">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×12</span> <b>Q15</b> · TD3 相比 DDPG 做了哪三点改进？分别解决什么问题？</summary>

**答**：**TD3（Twin Delayed DDPG, Fujimoto 2018）**针对 DDPG，做了 3 点改进：

1. **双 Q 网络**：维护 $Q_{\phi_1}, Q_{\phi_2}$，取 min：$y = r + \gamma \min_i Q_{\phi_i}(s', \pi(s'))$ → 解决过估计。

2. **Actor 延迟更新**：Actor 每 d 步更新一次（d=2），Critic 每步更新 → 防止 Actor 过快追高估 Q 值。

3. **Target Policy Smoothing**：target action 加裁剪高斯噪声 $\tilde{a} = \pi(s') + \text{clip}(\mathcal{N}(0,\sigma), -c, c)$ → 平滑 Q 面，防止在 Q 峰值上过拟合。

**易错**：探索时给执行动作加噪声，是为了收集不同经验；计算训练目标时给目标动作加噪声，是为了平滑价值估计。两种噪声不应混用。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×9</span> <b>Q16</b> · DDPG 是什么？为什么在实务中不稳定？</summary>

**答**：**DDPG（Deep Deterministic Policy Gradient, Lillicrap 2016）**：off-policy Actor-Critic，专为连续动作设计：
- Actor 输出**确定性动作** $\mu_\theta(s)$（不是概率分布）
- Critic 用 Q-learning 更新：$y = r + \gamma Q_{\phi'}(s', \mu_{\theta'}(s'))$
- 使用**经验回放 + target 网络**（从 DQN 借来）

**实务不稳定的原因**：
1. **Q 值过估计**：actor 持续追最大 Q，估计误差可能被策略放大，但并不必然单调增长或出现 NaN；
2. **超参极度敏感**：batch size / lr / 噪声 σ 调错就崩；
3. **探索困难**：确定性策略靠人为加 Ornstein-Uhlenbeck 噪声，效果有限；
4. **Critic 和 Actor 互相污染**：Q 估计不准 → 策略更新方向错 → Q 更不准（恶性循环）。

**TD3 / SAC 的出现**基本淘汰了裸 DDPG 的实际使用。

**易错**：确定性策略指给定状态后输出一个动作。训练时仍可在这个动作上叠加噪声，以便收集不同经验。

</details>

<details class="qa" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q17</b> · replay buffer（经验回放）的作用？uniform 采样有什么缺陷？PER 怎么改进？</summary>

**答**：**Replay buffer**：存储历史 $(s, a, r, s', \text{done})$ 元组，off-policy 算法随机采样训练。

**作用**：① **去相关**：相邻时间步高度相关，随机采样打破 temporal correlation；② **数据复用**：每条数据可被多次学习，提升 sample efficiency；③ **稳定分布**：避免 online 数据分布漂移太快导致不稳定。

**均匀采样缺陷**：TD 误差大的（难学、重要的）样本和 TD 误差小的（已学好的）样本同等概率采到 → 训练低效。

**PER（Prioritized Experience Replay, Schaul 2016）**：用 $|\delta_t|^\alpha$（TD 误差绝对值的 α 次方）设优先级，高 TD 误差样本更频繁采样；同时用**重要性采样权重** $w_i = (1/N \cdot 1/p_i)^\beta$ 纠正采样 bias（$\beta$ 从 0.4 退火到 1.0）。

**易错**：优先级高的样本只是更容易被抽到。若希望估计仍对应均匀采样目标，还要用重要性权重修正抽样偏差。

</details>

<details class="qa" id="q18">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q18</b> · target network 是什么？为什么不直接用当前网络做 TD 目标？</summary>

**答**：**Target network**：维护一份主网络的**软拷贝** $\phi'$，用于计算 TD 目标 $y = r + \gamma Q_{\phi'}(s', a')$；通过指数移动平均（EMA）缓慢更新：$\phi' \leftarrow \tau \phi + (1-\tau)\phi'$，通常 $\tau = 0.005$。

**为什么需要**：若 TD 目标用当前网络 $Q_\phi$ 计算，损失为：
$$L = (Q_\phi(s,a) - (r + \gamma Q_\phi(s',a')))^2$$
被拟合的目标 $r + \gamma Q_\phi$ **随着 $\phi$ 更新而移动**，形成追逐运动目标的循环。网络调一步，目标跟着变，容易发散（自举问题）。

**EMA 更新 vs 硬拷贝**：DQN 原版每 C 步硬拷贝；DDPG/TD3/SAC 用 EMA，更平滑、实务更稳定。

**易错**：目标网络更新得慢，目标更平稳，但也更滞后。原版 DQN 周期性复制参数，DDPG 等方法则常用移动平均。

</details>

---

## DQN 与离散动作

<details class="qa" id="q19">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×10</span> <b>Q19</b> · DQN 在 Q-learning 基础上做了哪两大改进？分别解决什么问题？</summary>

**答**：**DQN（Deep Q-Network, Mnih 2015）**在朴素 Q-learning（表格/线性）基础上：

**改进 1：经验回放（Experience Replay）**
- 问题：online 样本时间相关 → 神经网络训练不稳定
- 解法：随机从 buffer 采样，打破 temporal correlation + 重复使用数据

**改进 2：Target Network**
- 问题：TD 目标 $r + \gamma \max_{a'} Q_\phi(s',a')$ 与被拟合的 $Q_\phi(s,a)$ 用同一网络，移动目标 → 发散
- 解法：单独维护 $\phi'$（每 C 步从 $\phi$ 硬拷贝），让目标在短期内固定

**关键数字**：Atari 实验中 replay buffer 大小 10^6，target 更新频率 10^4 步，batch 32，epsilon-greedy 从 1.0 线性退火到 0.1。

**易错**：DQN 通常为每个离散候选动作输出一个价值。若动作是连续的，就不能再通过枚举所有输出直接选最大值。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q20</b> · Double DQN / Dueling DQN / Noisy Nets：各自解决什么问题？</summary>

**答**：
- **Double DQN（van Hasselt 2016）**：解决 Q 值**过估计**（max 操作对估计误差有正偏差）。改法：选动作用当前网络 $\phi$，计算 Q 值用 target 网络 $\phi'$：$y = r + \gamma Q_{\phi'}(s', \arg\max_{a'} Q_\phi(s', a'))$。解耦选哪个动作与评估这个动作。

- **Dueling DQN（Wang 2016）**：解决 Q 值的**状态无关冗余**。把 Q 分解为：$Q(s,a) = V(s) + A(s,a)$（state value + advantage）。好处：能同时更新所有动作的 V 值（即使该 step 没采到某个动作），更新效率高。

- **Noisy Nets（Fortunato 2018）**：解决 $\varepsilon$-greedy **探索低效**问题（均匀随机探索浪费）。把网络权重换成带可学噪声的参数 $\mu + \sigma \cdot \varepsilon$（参数化探索），探索自适应地集中在不确定动作上。

**易错**：三者可叠加（Rainbow DQN = 六种改进叠加）；Dueling 的标准归一化为减**均值**：$Q(s,a) = V(s) + A(s,a) - \frac{1}{|A|}\sum_{a'} A(s,a')$，保证 V/A 分解唯一且梯度覆盖所有动作；不减任何量 → V/A 分解不唯一、不稳定。

</details>

<details class="qa" id="q21">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q21</b> · HER（Hindsight Experience Replay）是什么？为什么对稀疏奖励机器人任务特别有效？</summary>

**答**：**HER（Andrychowicz 2017）**：将失败的轨迹回头重写目标为实际达到的结果，从而产生有效学习信号。

**流程**：机械臂试图把方块推到位置 $g$ 但失败（最终停在 $g'$），HER 将该 episode 的目标 $g$ 替换为 $g'$，**逐 transition 重新计算奖励**（$r = \mathbb{1}[\|s - g'\| < \delta]$，仅最后几步为 +1）→ 这段失败轨迹变成成功到达 $g'$的有效经验加入 buffer。

**为什么有效**：① 稀疏奖励下 agent 几乎得不到任何正信号，HER 把每次失败都变成成功到达某个地方的经验，信号密度大幅提升；② 不需要改奖励函数；③ 与任何 off-policy 算法（DDPG/TD3/SAC）无缝组合。

**适用场景**：目标条件策略（Goal-conditioned RL），如机器人 pick-and-place、推物体到目标位置等。

**易错**：重标目标后，奖励也要按新目标逐步重算。只把整条失败轨迹的标签改成成功，会告诉策略错误的动作也值得鼓励。

</details>

---

## Offline RL

<details class="qa" id="q22">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×11</span> <b>Q22</b> · Offline RL 和 Online RL 的核心区别？为什么不能直接用 off-policy 算法跑 offline 数据？</summary>

**答**：在线强化学习能用新策略继续采样，离线强化学习只能使用已有轨迹。离策略算法允许复用旧数据，但没有保证数据覆盖了它选出的动作。某个罕见动作若被 Q 网络高估，策略就可能偏向它，后续价值更新还会传播这个误差。在线时可尝试该动作来纠正估计，离线时则要限制策略偏离数据，或对缺少证据的高价值估计加以惩罚。

**易错**：Offline RL 不等于 Behavior Cloning（BC）。BC 直接模仿数据动作，不显式学 Q；Offline RL 尝试从数据中推断最优策略（可能比数据 policy 更好），难度更高。

</details>

<details class="qa" id="q23">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q23</b> · CQL（Conservative Q-Learning）的核心思想是什么？如何防止 OOD 过估计？</summary>

**答**：**CQL（Kumar 2020）**在 Q 值目标里加一个**保守惩罚**：

$$\min_\phi \mathbb{E}_{(s,a)\sim\mathcal{D}}[(Q-y)^2] + \alpha\!\left(\mathbb{E}_{s\sim\mathcal{D}, a\sim\mu(s)}\!\left[Q(s,a)\right] - \mathbb{E}_{(s,a)\sim\mathcal{D}}\!\left[Q(s,a)\right]\right)$$

**直觉**：第二项**压低** OOD（随机/当前策略 μ 采样）的 Q；第三项**抬高**数据集中动作的 Q → 数据内高、数据外低 → 策略不走 OOD。

**理论保证**：论文在采样覆盖、正则强度等假设下给出保守估计结果；部分版本约束的是策略下的期望值，不能据此保证任意状态动作的下界或真机安全。

**超参 α**：α 大 → 过保守（性能跌破 BC）；α 小 → 退化为普通 Q-learning（OOD 复现）。实务用 Lagrangian 自动调。

**易错**：CQL 不是纯 BC，它仍尝试找比 behavior policy 更好的策略，只是用保守 Q 防 OOD。

</details>

<details class="qa" id="q24">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q24</b> · IQL（Implicit Q-Learning）如何在不查询 OOD 动作的情况下做 offline RL？</summary>

**答**：**IQL（Kostrikov 2021）**的关键创新是**完全避免**评估 OOD 动作：

**三个组件**：
1. **V(s)**：expectile 回归（τ≈0.9）近似最优 V 值，完全在数据动作上计算；
2. **Q(s,a)**：用 $Q = r + \gamma V(s')$ TD 更新，**不查询 $\max_{a'}$**；
3. **策略提取**：advantage-weighted 回归：$\exp(\beta A(s,a))\cdot\log\pi_\theta(a|s)$

**优势**：无 OOD 动作查询，训练稳定；在 locomotion 基准上优于或接近 CQL。

**易错**：expectile 回归 ≠ quantile 回归。前者是不对称加权期望，后者是精确分位点估计；τ 越大越激进（越接近最优 Q），不是百分位。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q25</b> · BCQ（Batch-Constrained Q-learning）和行为克隆的区别？为什么叫batch-constrained？</summary>

**答**：**BCQ（Fujimoto 2019）**：在做 Q 最大化时，**只在与数据集分布相近的动作上做 max**，而不是全动作空间 max。

**核心机制**：训练一个生成模型 $G_\omega$（通常 VAE）来建模数据集的动作分布 $\beta(a|s)$，推理时：
- 从 $G_\omega$ 采样 N 个候选动作 $a_1, \ldots, a_N$
- 每个动作通过扰动网络 $\xi_\phi$ 微调（有限范围内）
- 选 $Q$ 值最大的候选 → 这些候选都在数据支持范围内

**与 BC 的区别**：BC 只克隆 $\pi_{\text{data}}$（学 $P(a|s)$），不优化 Q；BCQ 仍在优化 Q 值，只是把 max 操作限制在数据支持集内，**可以超越 behavior policy 的性能**（若 behavior policy 本身次优）。

**Batch-Constrained含义**：策略受到 batch 数据的约束。选动作受限于 batch 中见过的动作分布。

**易错**：扰动幅度设为零时，BCQ 仍能从多个行为模型样本中选出估值最高的动作。取消这一步择优，才相当于直接从行为模型抽样。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q26</b> · Decision Transformer（DT）如何把 Offline RL 变成序列建模？有什么局限？</summary>

**答**：**DT（Chen 2021）**：把 Offline RL 重构为**条件序列预测**，用 GPT 风格 Transformer 自回归建模 $(R^g_1, s_1, a_1, R^g_2, s_2, a_2, \ldots)$，条件是 Return-to-Go（RTG）$R^g_t = \sum_{t'\geq t} r_{t'}$。

**训练**：给定历史 RTG + 状态，预测当前动作（监督学习）。**推理**：设定期望 RTG（如“我想得 1000 分”），模型自回归生成动作序列。

**优势**：① 不需要 Bellman 方程，无 OOD 过估计问题；② 直接复用 Transformer 预训练能力；③ 长程依赖建模好。

**局限**：
1. **依赖 RTG 设置**：测试时必须知道目标 RTG，稀疏/未知回报场景难设置；
2. **不能 stitch**：无法组合数据集中不同片段找出最优路径（Bellman 方程做的事）；
3. 在简单 D4RL benchmark 上不如 IQL/CQL，但在长序列 / 自然语言条件任务上有优势。

**易错**：DT 不做 Q 值优化，是纯监督学习；不能从次优数据提升到远超 behavior policy 的性能（这是值函数方法的优势）。

</details>

<details class="qa" id="q27">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×5</span> <b>Q27</b> · AWAC / IQL offline-to-online 的流程是什么？为什么在具身机器人里受关注？</summary>

**答**：**Offline-to-Online RL**：先用大量离线数据（人工演示 / 历史轨迹）做 offline 预训练，再通过少量 online 交互精调，避免从零开始 online 探索的高昂成本。

**AWAC（Nair 2021）**：actor 更新用 $\exp(\lambda A)$ 权重（advantage-weighted 回归），offline 预训练后 online 阶段直接续跑 off-policy，无需特殊切换。

**IQL offline-to-online**：offline 用 IQL 训 V/Q/policy；online 直接继续采集 + IQL 更新；无 OOD 查询，稳定性优于 AWAC。

**具身场景价值**：已有遥操作轨迹时，可以先利用离线数据，再用受控的真实交互弥补覆盖不足。RLPD 和 Cal-QL 是两种不同做法。

**易错**：进入在线阶段后，先检查新采集状态是否偏离离线数据，以及价值估计是否仍可靠。切换训练阶段本身并不能消除分布偏移。

</details>

---

## RLHF / DPO / GRPO

<details class="qa" id="q28">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×13</span> <b>Q28</b> · RLHF 的三阶段是什么？每阶段目标是什么？</summary>

**答**：RLHF 利用人类反馈学习或构造奖励，再用该奖励改进策略。一种语言模型训练流程如下。

**阶段 1：监督微调（SFT）**
- 目标：在高质量示范数据上做监督学习，让模型有基础能力
- 输出：SFT 模型（同时作为 PPO 阶段的参考模型）

**阶段 2：奖励模型训练（Reward Model）**
- 目标：学一个 $R_\phi(s, a)$，使人类对输出 A 比 B 好的偏好得分一致
- 数据：同一提示下多个输出 → 人类排序 → Bradley-Terry 模型训练 RM
- 关键：RM 是对齐信号的代理，质量决定 PPO 阶段的方向

**阶段 3：PPO 精调（RL fine-tuning）**
- 目标：最大化 RM 打分同时限制与 SFT 模型的 KL 散度：$r' = R_\phi(s, a) - \beta \cdot D_\text{KL}(\pi_\theta \| \pi_\text{SFT})$
- 四模型：Actor（被训）、Critic（价值估计）、Reference（SFT，冻结）、RM（冻结）

**易错**：RLHF 的 PPO 阶段不是普通 RL。Reward 来自 RM 而非环境；相对参考模型的 KL 惩罚可抑制过度偏离，但不能保证消除奖励模型的漏洞。

</details>

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×10</span> <b>Q29</b> · RLHF 中 KL 散度约束的作用是什么？β 过大 / 过小各有什么问题？</summary>

**答**：**KL 约束目标**：$r' = R_\phi(x, y) - \beta \cdot D_\text{KL}(\pi_\theta(y|x) \| \pi_\text{ref}(y|x))$

KL 项的作用：防止 actor 策略偏离参考模型（SFT 初始化）太远，避免奖励黑客（reward hacking）。模型找到 RM 的漏洞，产生高分但无意义 / 有害输出。

**β 过大（过度约束）**：
- KL 项主导，策略几乎不动，等效于仍是 SFT 模型
- RM 信号对训练影响极小，对齐效果差
- 训练效率低下

**β 过小（约束不足）**：
- 策略过度优化 RM，产生 reward hacking（如输出全是特定格式的高分废话）
- 与 SFT 模型偏离太远，语言质量下降（重复 / 无意义）
- 模型通用能力退化（catastrophic forgetting）

**实务 β 选择**：InstructGPT 原文 β = 0.02-0.04；实务中通常从 0.1 开始，监控 KL divergence 曲线决定调整方向。

**易错**：KL 不是 PPO clip 机制：clip 是限制策略比值 $r_t$，KL 约束是限制策略输出分布距离；两者都是防止策略更新过大，但机制不同。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>Q30</b> · DPO（Direct Preference Optimization）和 RLHF+PPO 的核心区别？DPO 为什么不需要显式 RM？</summary>

**答**：**DPO（Rafailov 2023）**：通过数学推导将 RLHF 的 RL 目标化简为纯监督学习，**绕过了显式 RM 训练和 PPO**。

**推导**：RLHF 最优策略满足 $\pi^*(y|x) \propto \pi_\text{ref}(y|x)\exp(R/\beta)$；代回 Bradley-Terry 模型后 R 消掉：

$$L_\text{DPO} = -\mathbb{E}\!\left[\log\sigma\!\left(\beta\log\frac{\pi_\theta(y_w|x)}{\pi_\text{ref}(y_w|x)} - \beta\log\frac{\pi_\theta(y_l|x)}{\pi_\text{ref}(y_l|x)}\right)\right]$$

$y_w$ 偏好输出，$y_l$ 非偏好输出。RM 被消掉，所有信号来自偏好对 + 参考模型。

**DPO vs PPO**：DPO 简单、无在线采样、稳定；PPO 可在线探索、处理新场景。DPO 用固定偏好数据，无法自适应更新。

**易错**：DPO 仍源于 RL 推导，不是去掉了 RL；它是 RLHF 最优解的解析等价，不是启发式简化。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q31</b> · GRPO（Group Relative Policy Optimization）是什么？与 PPO 有何不同？</summary>

**答**：**GRPO（DeepSeekMath / DeepSeek-R1 使用的算法）**：PPO 的变体，**消去了 Critic 网络**，用组内相对奖励估计 advantage。

**核心机制**：同一问题采样 G 个输出，用组内奖励计算 advantage：
$$A_i = \frac{r_i - \text{mean}(r_{1..G})}{\text{std}(r_{1..G})}$$
更新 loss（最小化）：$L = -L_\text{CLIP} + \beta D_\text{KL}(\pi_\theta \| \pi_\text{ref})$（KL 直接加入 loss，而非加入奖励）

| | PPO | GRPO |
|---|---|---|
| Critic | 需要（GAE） | 无 |
| Advantage | GAE(TD) | 组内相对奖励 |
| 显存 | 4 模型 | 3 模型 |

**DeepSeek-R1 用 GRPO**：数学题可验证对错，组内对比清晰，无需 Critic；省去 critic 的参数、激活与优化器状态，实测节省比例取决于实现与模型大小。

**易错**：GRPO 需要能在组内区分输出的标量奖励，可来自规则、环境或学习得到的奖励模型；纯 RM 打分场景组内方差大，advantage 估计噪声增加。

</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×5</span> <b>Q32</b> · VLA 微调中用 PPO 还是 BC？RLHF 和行为克隆的结合方式？</summary>

**答**：先按数据、奖励和动作表示选方法。有示教时可用 BC，具体损失依离散动作、连续回归或 flow/diffusion 参数化而定；能获得可靠任务反馈时，再考虑 RL 后训练。PPO 需要定义可计算的动作概率和轨迹采样流程。RECAP 使用示教、自主执行及人工纠正，学习优势条件策略，推理时条件化生成较好动作。

**易错**：任务成功奖励不等于人类偏好 RLHF；RECAP 不是 PPO 或简单好样本加权，也不能把 LLM token 的概率比值直接套到任意 flow 动作头。

**参考资料**：[RECAP 原论文](https://arxiv.org/abs/2511.14759)、[OpenVLA 原论文](https://arxiv.org/html/2406.09246)。

</details>

---

## 工程 tricks 与机器人 RL

<details class="qa" id="q33">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×10</span> <b>Q33</b> · 稀疏奖励（Sparse Reward）有什么危害？有哪些解法？</summary>

**答**：**危害**：agent 几乎无法在合理时间内碰到正奖励，梯度信号几乎为零，策略无法学习（尤其在机械臂 pick-and-place 等任务中）。

**主要解法**：

1. **Reward Shaping**：加中间奖励（如 $-\|p_\text{ee} - p_\text{goal}\|$）；用势能函数形式 $F = \gamma\Phi(s') - \Phi(s)$ 保证最优策略不变。
2. **HER**：如果能根据已到达的目标重新计算奖励，可以给失败轨迹换一个目标再利用。
3. **Curriculum**：从易到难，避免 agent 从零面对全难版本。
4. **探索增强**：RND（随机网络蒸馏）给新奇状态额外内在奖励。
5. **Demos + RL**：BC 预训练初始化 → RL 精调（AWAC/RLPD）。

**易错**：随意增加的中间奖励可能改变最优策略；必须验证诱导最优与原始目标一致。

</details>

<details class="qa" id="q34">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>Q34</b> · Curriculum Learning 在机器人 RL 中怎么设计？可以从哪些方面逐步提高难度？</summary>

**答**：先找出策略在完整任务中最容易失败的一步，再选择能单独调节的难度。例如抓放任务可以先把物体放在夹爪附近，再逐渐扩大初始距离，也可以先固定物体，再加入形状、摩擦和光照变化。每隔一段时间用成功率或学习进展决定是否加难，同时保留一部分简单任务，检查已学技能是否退化。

**易错**：不要只提高难度而停止测试简单任务。若困难场景有所进步，原来会做的动作却频繁失败，课程安排还需要调整。

</details>

<details class="qa" id="q35">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q35</b> · Domain Randomization（DR）是什么？为什么有助于 Sim2Real 迁移？</summary>

**答**：在仿真训练中随机化外观、动力学、传感器噪声和延迟，降低策略对单一仿真条件的依赖。范围应由真实测量和失效分析指导，并用保留场景检验迁移。可从较窄范围逐步扩展，或用真实数据估计随机化分布；同时核查接触模型、观测与控制接口是否匹配。

**易错**：真实参数落在随机化区间内不保证泛化；模型结构失配、未覆盖的组合、尾部事件和训练不足仍会导致失败。

**参考资料**：[动力学随机化原论文](https://arxiv.org/abs/1710.06537)、[DROPO 原论文](https://arxiv.org/abs/2201.08434)。

</details>

<details class="qa" id="q36">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q36</b> · Reward Shaping 的势能函数条件是什么？为什么违反会导致最优策略偏移？</summary>

**答**：**Ng 等 1999 提出**：shaped reward $r'(s,a,s') = r(s,a,s') + F(s,s')$，若 $F$ 为**势能函数**形式：
$$F(s, s') = \gamma \Phi(s') - \Phi(s)$$
在无限折扣且势函数有界，或有限回合终止处的剩余势项与策略无关（通常令终止势为零）等条件下，最优策略保持不变（策略不变性）。

**为什么违反导致偏移**：若 $F$ 不是势能函数（如加一个任意中间奖励），等效于改变了原始奖励结构，agent 会被引导走向中间奖励高的路径，而非原始目标最优路径。

**典型违反例子**：在迷宫中给靠近墙壁加 +1（因为人觉得这样探索多），结果 agent 学会在墙壁反复徘徊而不去目标。

**实务建议**：取 $\Phi(s) = -\|s - g\|$（负距离），则 $F = \gamma(-\|s' - g\|) - (-\|s - g\|)$ 满足势能条件，是典型安全 shaping；success bonus（+1 on reach goal）属于原始奖励，不是 shaping，不在此约束范围内；避免用依赖子目标顺序的、多路径不一致的中间奖励。

**易错**：势能函数条件只保证策略不变性，不保证收敛速度 / 样本效率不变；好的 shaping 仍可加速训练，关键是不要偏移最优。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q37</b> · 机器人 RL 选算法的基本原则？PPO vs SAC 怎么选？</summary>

**答**：仿真能并行生成大量轨迹时，可先试 PPO。它用当前一批数据做有限轮更新，采样和训练流程较直接。真机交互昂贵、动作连续时，可考虑 SAC，用经验回放重复利用已有轨迹。选择时应分别记录达到目标成功率所需的交互次数与实际训练时间，并检查探索成本、动作接口和现有数据的覆盖范围。

**易错**：真机上从零训练前，应估计可承担的交互次数、复位时间和安全成本，再选算法。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q38</b> · 梯度裁剪（Gradient Clipping）在 RL 里为什么比在 SL 里更重要？</summary>

**答**：策略梯度会被少数高回报轨迹放大，价值网络训练初期也可能出现很大的 TD 误差。先记录梯度范数，若偶发尖峰造成更新过大，可按总范数裁剪，超过阈值时按同一比例缩小各参数的梯度。PPO 的概率比截断与梯度裁剪管的是不同环节，前者并不直接限制梯度大小。裁剪阈值应结合实测分布选择。

**易错**：梯度裁剪是裁剪 L2 范数（整体缩放），不是截断每个参数梯度（那是 clip by value，效果差得多）。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q39</b> · Intrinsic Motivation（内在动机 / 好奇心驱动）是什么？RND 怎么实现？</summary>

**答**：**内在动机（IM）**：给 agent 额外的内在奖励（intrinsic reward）$r^i$，奖励新颖或信息量大的状态，解决稀疏/无外部奖励场景下的探索。

$$r_t = r_t^e + \beta \cdot r_t^i, \quad r_t^i = \text{novelty}(s_t)$$

**RND（Burda 2019）**：
- 固定随机目标网络 $f$（冻结）+ 可训练预测网络 $\hat{f}$
- 内在奖励 $r^i = \|f(s) - \hat{f}(s)\|^2$：未见状态误差大 → 高奖励；已访问状态误差小 → 低奖励

**优点**：简单有效，无需建动力学模型；用于 Montezuma's Revenge 达超人类水平。

**易错**：RND 对观测归一化极敏感（状态非平稳时 $r^i$ 会漂移）；$\beta$ 需随训练 annealing，后期逐步减小内在奖励权重。

</details>

<details class="qa" id="q40">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q40</b> · Hierarchical RL（层级强化学习）的基本思路？在机器人长程任务中的优势？</summary>

**答**：**层级 RL（HRL）**：把复杂长程任务分解为 high-level（HL）策略 + low-level（LL）策略的两层（或多层）结构：
- **HL 策略**：在粗粒度时间步 $(t, t+k, t+2k, \ldots)$ 做决策，输出子目标 $g_t$（如“移动到箱子旁边”）；
- **LL 策略**：在每步执行，接收子目标 $g_t$ 作为条件，输出底层控制命令（关节力矩）。

**代表框架**：HIRO（Data-efficient HRL）。HL 每 c 步发一次子目标，LL 在 c 步内追子目标；子目标用相对状态表示。

**长程任务优势**：
1. 时间尺度分离：HL 不需要管每步细节，学大方向；LL 专注精细控制；
2. 缓解信用分配（credit assignment）问题：LL 的任务有明确子目标，短期奖励密集；
3. 复用性：LL抓取策略可被多个 HL 任务复用（如“开门后放物体 → 两个任务共享抓取 LL”）。

**易错**：若上层一直提出底层无法完成的目标，失败未必出在底层控制。应检查目标空间、允许执行的时间，以及底层能否达到这些目标。

</details>

---

## 备选题

<details class="qa" id="n1">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N1</b> · Distributional RL（C51 / QR-DQN）是什么？为什么比期望 Q 更强？</summary>

**答**：**回报分布强化学习（Distributional RL）**：不仅学期望 $\mathbb{E}[G_t]$，而是学**回报的完整分布** $Z(s,a)$（随机变量）。

**C51（Bellemare 2017）**：把回报分布离散为 51 个 atom，学 $P(Z(s,a) = z_i)$；Bellman 更新也在分布空间做（投影 Bellman）。

**QR-DQN（Dabney 2018）**：用分位数回归估计回报分布的分位点 $\tau_1, \ldots, \tau_N$。

**为什么更强**：① 分布提供更丰富的学习信号（不仅最优期望，还有方差/风险）；② 在优化 Critic 时更稳定（减少过估计）；③ 在 Atari 多游戏上 C51 显著超越 DQN。

**易错**：这里的分布指回报可能取哪些值、各有多大概率。它不同于策略在多个候选动作之间的概率分配。

</details>

<details class="qa" id="n2">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N2</b> · RLPD（Reinforcement Learning with Prior Data）和纯 SAC 有何不同？</summary>

**答**：RLPD 把已有离线轨迹与新采集的轨迹分开存放。论文的对称采样从两者各取半个批次，避免在线数据增加后把先验样本挤出训练。方法还研究了给价值网络加层归一化、使用多个价值网络，以及每采一条新数据进行多次梯度更新。

**易错**：多个价值网络本身不保证估计保守。目标值取决于选几个网络以及怎样组合预测。更频繁地更新既可能节省真机采样，也可能放大外推误差，应根据任务检查价值估计与实际回报。

</details>

<details class="qa" id="n3">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N3</b> · Multi-step PPO / APPO（Asynchronous PPO）在大规模分布式训练中怎么用？</summary>

**答**：**APPO（Sample Factory, PureJaxRL 等）**：将 PPO 的数据收集与策略更新解耦，多个 actor 进程异步采集数据，learner 进程持续更新策略。

**关键设计**：
- Actor 进程运行旧版本策略收集数据（略微 off-policy）；
- Learner 不等所有 actor 完成，收到足够 batch 就更新；
- 用 IS ratio 或 V-trace（IMPALA）纠正 off-policy 误差。

**Scale 优势**：可以在数千 CPU 核 / 数十 GPU 上线性扩展吞吐；具身 sim 训练（IsaacGym 4096 环境并行）配合 APPO 达到极高样本吞吐量。

**与同步 PPO 区别**：同步等所有 worker 完成后再更新（木桶效应）；APPO 不等待慢 worker，吞吐量提升显著但引入略多 off-policy bias。

**易错**：异步采样会让部分轨迹来自较旧的策略。应记录采样时使用的策略版本，监测滞后程度，再决定是否需要校正。

</details>

---

## 手撕代码

<details class="qa qa-handcoding" id="h01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>✍ H01</b> · 手撕 Q-learning 更新（TD(0) 表格版）</summary>

**考察点**：`Q[s,a] += α·(r + γ·max_a' Q[s',a'] - Q[s,a])`；off-policy 因为 target 用 max 而非实际所采动作。

**实现**：

```python
import numpy as np

def q_learning_step(Q, s, a, r, s2, done, alpha=0.1, gamma=0.99):
    # 终止时 V(s_T)=0：用 (1-done) 截断，避免跨 episode bootstrap
    td_target = r + gamma * Q[s2].max() * (1.0 - done)
    Q[s, a] += alpha * (td_target - Q[s, a])
    return Q

def eps_greedy(Q, s, eps, n_actions, rng):
    # 探索-利用平衡；ε 通常从 1.0 退到 0.05
    if rng.random() < eps:
        return rng.integers(n_actions)
    return int(Q[s].argmax())  # argmax 平 tie 时取索引最小
```

**易错**：α 太大不收敛、太小爬太慢；终止还加 `γ·max Q(s')` 导致跨 episode bootstrap；连续动作不能 max → 换 DDPG/SAC。

</details>

<details class="qa qa-handcoding" id="h02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>✍ H02</b> · 手撕 DQN（含 target net + replay buffer）</summary>

**考察点**：replay buffer 打破时序相关性；target net 稳定 bootstrap；target 上必须 `detach`。

**实现**：

```python
import random
from collections import deque
import torch
import torch.nn.functional as F

class ReplayBuffer:
    def __init__(self, cap): self.buf = deque(maxlen=cap)
    def push(self, *t): self.buf.append(t)
    def sample(self, n):
        s, a, r, s2, d = zip(*random.sample(self.buf, n))
        # 一次性堆叠为 batch tensor
        return [torch.as_tensor(x).float() if i != 1 else torch.as_tensor(x).long()
                for i, x in enumerate([s, a, r, s2, d])]

def dqn_loss(q_net, q_target_net, batch, gamma=0.99):
    s, a, r, s2, d = batch
    q_sa = q_net(s).gather(1, a.unsqueeze(1)).squeeze(1)
    with torch.no_grad():  # target net 不回传梯度
        target = r + gamma * q_target_net(s2).max(1).values * (1.0 - d)
    return F.smooth_l1_loss(q_sa, target)  # Huber 比 MSE 更稳
```

**易错**：target 未 detach 导致梯度回灌；done=True 还加 `γV(s')`；replay 容量太小样本相关性高。

</details>

<details class="qa qa-handcoding" id="h03">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×14</span> <b>✍ H03</b> · 手撕 PPO clipped objective（含 value loss + entropy）</summary>

**考察点**：`min(r·A, clip(r,1-ε,1+ε)·A)`；为何用 min（取悲观下界）；多 epoch 更新 ratio 偏离。

**实现**：

```python
import torch
import torch.nn.functional as F

def ppo_loss(logp_new, logp_old, adv, value, ret, entropy,
             clip=0.2, c1=0.5, c2=0.01):
    # logp_old 来自采样时旧策略，必须已 detach；adv 已做 GAE+归一化
    ratio = torch.exp(logp_new - logp_old)
    # advantage 标准化降方差；unbiased=False 防 batch=1 时 NaN
    adv = (adv - adv.mean()) / (adv.std(unbiased=False) + 1e-8)
    # min 取悲观下界：A>0 时上裁、A<0 时下裁
    unclipped = ratio * adv
    clipped = torch.clamp(ratio, 1 - clip, 1 + clip) * adv
    policy_loss = -torch.min(unclipped, clipped).mean()
    value_loss = F.mse_loss(value, ret)  # 或 clipped value loss
    # entropy 鼓励探索，整体 loss 取负 entropy
    return policy_loss + c1 * value_loss - c2 * entropy.mean()
```

**易错**：`logp_old` 没 detach → 重复梯度；entropy 符号错（loss 里应 -c2·H）；多 epoch 不监控 KL，ratio 漂太远。

</details>

<details class="qa qa-handcoding" id="h04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>✍ H04</b> · 手撕 GAE 优势估计</summary>

**考察点**：λ 在 0/1 之间权衡 bias/variance；必须从后向前递归；真正终止时停止 bootstrap；外部时限截断时用末次观测估值，但须截断跨回合的 GAE 递推。

**实现**：

```python
import torch

@torch.no_grad()
def compute_gae(rewards, values, next_values, terminated, truncated,
                gamma=0.99, lam=0.95):
    # 每项形状 [T]。next_values 必须用实际后继观测估计，
    # 即使环境已自动重置，也要取重置前的最终观测。
    terminated, truncated = terminated.bool(), truncated.bool()
    adv = torch.zeros_like(values)
    carry = torch.zeros_like(values[0])
    for t in reversed(range(len(rewards))):
        bootstrap = (~terminated[t]).to(values.dtype)
        same_episode = (~(terminated[t] | truncated[t])).to(values.dtype)
        delta = rewards[t] + gamma * bootstrap * next_values[t] - values[t]
        carry = delta + gamma * lam * same_episode * carry
        adv[t] = carry
    return adv, adv + values
```

**易错**：正向遍历；注意自动重置的环境返回的新回合首帧不能充当旧回合的最后观测；`V_target` 用当前 critic 输出而非 `V_old` 导致训练抖。

</details>

<details class="qa qa-handcoding" id="h05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>✍ H05</b> · 手撕 DDPG / TD3 critic update</summary>

**考察点**：DDPG = 连续动作 Q-learning；TD3 三大改进：双 Q、actor 延迟、target policy smoothing。

**实现**：

```python
import torch
import torch.nn.functional as F

def td3_critic_loss(q1, q2, q1_tgt, q2_tgt, mu_tgt, batch,
                    gamma=0.99, sigma=0.2, c=0.5):
    s, a, r, s2, d = batch
    with torch.no_grad():  # target 必须 detach
        # target policy smoothing：给 target 动作加 clipped noise
        noise = (torch.randn_like(a) * sigma).clamp(-c, c)
        a2 = (mu_tgt(s2) + noise).clamp(-1.0, 1.0)
        # 双 Q 取 min 抑制高估
        y = r + gamma * torch.min(q1_tgt(s2, a2), q2_tgt(s2, a2)) * (1.0 - d)
    return F.mse_loss(q1(s, a), y) + F.mse_loss(q2(s, a), y)

def td3_actor_loss(q1, mu, s):
    # actor 只用 Q1 上升（用 min 反而抑制学习）；每 2 个 critic step 调一次
    return -q1(s, mu(s)).mean()
```

**易错**：target 未 detach；actor 用 `min(Q1,Q2)` 抑制学习；探索 noise 与 target smoothing noise 混淆（两件事）。

</details>

<details class="qa qa-handcoding" id="h06">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>✍ H06</b> · 手撕 SAC（reparameterize + 可学温度 α）</summary>

**考察点**：max-entropy RL 目标；reparam 让梯度穿过采样；tanh 雅可比修正保证 `log π` 归一化。

**实现**：

```python
import torch
import torch.nn.functional as F
from torch.distributions import Normal

def sample_action(mu, log_std):
    # reparameterize：u = μ + σ·ε，ε 与策略参数独立
    std = log_std.exp()
    normal = Normal(mu, std)
    u = normal.rsample()  # rsample 走 reparam path，sample 会断梯度
    a = torch.tanh(u)
    # tanh 雅可比修正：log π(a) = log p(u) - Σ log(1 - tanh(u)²)
    log_p = normal.log_prob(u) - torch.log(1 - a.pow(2) + 1e-6)
    return a, log_p.sum(-1, keepdim=True)

def sac_critic_target(r, s2, mu_t, logstd_t, q1_t, q2_t, log_alpha,
                      gamma=0.99, done=0.0):
    with torch.no_grad():
        a2, logp2 = sample_action(mu_t(s2), logstd_t(s2))
        # 双 Q min 抑制高估；减 α·log π 体现 max-entropy 目标
        q_next = torch.min(q1_t(s2, a2), q2_t(s2, a2)) - log_alpha.exp() * logp2
        return r + gamma * q_next * (1.0 - done)

def alpha_loss(log_alpha, log_pi, target_ent):
    # target_ent 一般 -|A|；log π 须 detach
    return -(log_alpha * (log_pi.detach() + target_ent)).mean()
```

**易错**：用 `sample()` 而非 `rsample()` 断梯度；忘 tanh 雅可比 → π 不归一；温度可以固定或自动调节，使用自动调节时须核对目标熵的符号；`target_ent` 设错。

</details>

<details class="qa qa-handcoding" id="h07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×8</span> <b>✍ H07</b> · 手撕 DPO loss</summary>

**考察点**：从 RLHF 推导；只需 ref + policy 两个模型（无 reward model）；β 控制 KL 强度。

**实现**：

```python
import torch
import torch.nn.functional as F

def dpo_loss(policy, ref, batch, beta=0.1):
    # batch: prompt + chosen/rejected response token ids + mask（标记 response 段）
    # 只在 response token 上累加 log_prob，prompt 段必须屏蔽
    def logp_seq(model, ids, resp_mask):
        logits = model(ids).logits[:, :-1]  # 预测下一 token
        tgt = ids[:, 1:]
        m = resp_mask[:, 1:].float()  # 与 tgt 对齐
        # gather token-level log_prob，再按 response mask 求和
        lp = F.log_softmax(logits, -1).gather(-1, tgt.unsqueeze(-1)).squeeze(-1)
        return (lp * m).sum(-1)

    lp_w_pi = logp_seq(policy, batch['ids_w'], batch['mask_w'])
    lp_l_pi = logp_seq(policy, batch['ids_l'], batch['mask_l'])
    with torch.no_grad():  # ref 必须 freeze
        lp_w_ref = logp_seq(ref, batch['ids_w'], batch['mask_w'])
        lp_l_ref = logp_seq(ref, batch['ids_l'], batch['mask_l'])
    # 隐式 reward 差：β·[(logπ-logπ_ref)_w - (logπ-logπ_ref)_l]
    logits = beta * ((lp_w_pi - lp_w_ref) - (lp_l_pi - lp_l_ref))
    return -F.logsigmoid(logits).mean()
```

**易错**：ref 未 freeze 协同漂移；β 跟温度混淆；prompt token 的 log_prob 未屏蔽；padding token 也累加。

</details>

<details class="qa qa-handcoding" id="h08">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×5</span> <b>✍ H08</b> · 手撕 GRPO loss（group relative policy opt）</summary>

**考察点**：DeepSeek-R1 用的 RL；group baseline 替代 critic（省一份 value 模型显存）；在线 RL（vs DPO 离线）。

**实现**：

```python
import torch

def grpo_advantage(rewards):
    # rewards: [B, G]，每 prompt 采 G 个 response
    # baseline=组内均值；除组内 std 做 z-score；unbiased=False 防 G=1 NaN
    mean = rewards.mean(dim=-1, keepdim=True)
    std = rewards.std(dim=-1, keepdim=True, unbiased=False) + 1e-8
    return (rewards - mean) / std

def grpo_loss(logp_new, logp_old, logp_ref, rewards, resp_mask,
              clip=0.2, kl_coef=0.04):
    # logp_*: [B, G, T]；resp_mask: [B, G, T] 标记 response token（屏蔽 prompt/padding）
    adv = grpo_advantage(rewards).unsqueeze(-1)            # [B, G, 1]
    ratio = torch.exp(logp_new - logp_old.detach())
    unclipped = ratio * adv
    clipped = torch.clamp(ratio, 1 - clip, 1 + clip) * adv
    pg = -torch.min(unclipped, clipped)                    # token-level
    # k3 KL 估计（DeepSeekMath 用法）：log(p/q)+(q/p)-1，对 ref 做正则
    log_r = logp_ref.detach() - logp_new
    kl = log_r.exp() - log_r - 1
    loss = (pg + kl_coef * kl) * resp_mask                 # 只在 response 段计 loss
    return (loss.sum(-1) / resp_mask.sum(-1).clamp_min(1)).mean()  # 原版 GRPO 先按各回答长度归一，再对回答求均值
```

**易错**：把 GRPO 当 DPO（GRPO 在线 RL）；忘 response mask 把 prompt/padding 也算进 loss；漏 KL/ref 正则；`std` 用 `unbiased=True` 在 G=1 时 NaN。

</details>

<details class="qa qa-handcoding" id="h09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>✍ H09</b> · 手撕 importance sampling 比率</summary>

**考察点**：`E_p[f]=E_q[f·p/q]`；显式校正行为分布与目标分布时可用；Q-learning 等离策略算法不必显式计算动作概率比；多步累乘 IS 方差指数爆炸 → PPO clip / V-trace 截断。

**实现**：

```python
import torch

def is_ratio(logp_new, logp_old):
    # 用 log_prob 之差再 exp，避免概率小数下溢
    # logp_old 必须来自采样时旧策略（detach），不可用当前网络重算
    return torch.exp(logp_new - logp_old.detach())

def vtrace_truncated(logp_new, logp_old, rho_bar=1.0, c_bar=1.0):
    # V-trace 双截断：ρ 控 target、c 控 trace 传播
    log_r = logp_new - logp_old.detach()
    rho = torch.exp(log_r).clamp(max=rho_bar)
    c = torch.exp(log_r).clamp(max=c_bar)
    return rho, c
```

**易错**：用 `probs` 比例而非 `log_prob` 之差 → 数值不稳；忘 detach old；多步累乘不截断方差爆炸。

</details>

<details class="qa qa-handcoding" id="h10">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>✍ H10</b> · 手撕 Categorical 采样 + log_prob</summary>

**考察点**：多项式采样；为何 `logits` 比 `probs` 数值稳（避免 `log(0)`）；与 `multinomial` 区别。

**实现**：

```python
import torch
import torch.nn.functional as F
from torch.distributions import Categorical

def categorical_sample(logits):
    # logits: [B, n_actions]；推荐用 logits 入参，内部做 log_softmax
    dist = Categorical(logits=logits)
    a = dist.sample()                # [B]
    log_prob = dist.log_prob(a)      # [B]，等价于下方 gather 公式
    entropy = dist.entropy()         # [B]，policy 正则常用
    return a, log_prob, entropy

def manual_log_prob(logits, a):
    # 等价于 Categorical.log_prob，但展示底层
    # F.log_softmax 比 log(softmax) 数值稳（用 LogSumExp）
    return F.log_softmax(logits, -1).gather(-1, a.unsqueeze(-1)).squeeze(-1)
```

**易错**：用 `probs` 输入但概率为 0 时 `log(0)`；`torch.multinomial` 不直接返回 log_prob；gather 维度未 unsqueeze。

</details>
