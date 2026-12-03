# 卷六 · 运动控制与遥操作

介绍人形和四足机器人的运动控制、全身协调与遥操作。

共 58 道问答，其中 10 道手撕题。

[返回主册](../index.html)

---

## 浮动基座 / 动力学 / 接触建模

<details class="qa" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q01</b> · 什么是浮动基座（floating base）？腿足机器人为什么不能直接用固定基座机器人的运动学 / 动力学公式？</summary>

**答**：**浮动基座**：躯干在世界坐标系无固定连接，姿态由 6 自由度自由变量描述（3 平动 + 3 旋转），靠脚-地接触约束被动维持位置。

**与固定基座区别**：
- 固定机械臂：广义坐标 $q \in \mathbb{R}^n$；动力学 $M\ddot q + C\dot q + g = \tau$
- 浮动基座：$q = [q_b, q_j]$，前 6 维基座**无主动驱动**，需接触力驱动基座

**实务建模**：base 作 6-DoF 虚拟关节挂到 world，用 Featherstone 浮动基 RNEA / ABA 求解。Pinocchio / Drake / RBDL 都这么做。

**易错**：不要把浮动基座和欠驱动混为一谈。浮动基座说的是建模方式，欠驱动说的是控制特性。是否欠驱动取决于接触模型 / 约束秩：飞行相、点足接触、动态步态通常欠驱动；平足刚性支撑可近似为受约束全驱动。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q02</b> · 雅可比矩阵在腿足机器人里的作用？接触雅可比和任务空间雅可比的区别？</summary>

**答**：雅可比 $J(q)$ 把广义速度映射到笛卡尔速度。腿足里两类雅可比：

| | 接触雅可比 $J_c$ | 任务雅可比 $J_t$ |
|---|---|---|
| 作用 | 把接触力反向映射到广义力 $\tau_c = J_c^\top \lambda$ | 描述足端 / 质心 / 躯干姿态速度 |
| 用途 | 浮动基座动力学约束 / MPC 摩擦锥 | WBC / OSC 跟踪目标 |

**关键约束**：脚不滑时 $J_c \dot{q} = 0$；微分得 $J_c \ddot{q} + \dot{J}_c \dot{q} = 0$，是 WBC 等式约束的标准形式。

**易错**：浮动基座的雅可比形状是 $J \in \mathbb{R}^{m \times (6+n_j)}$，前 6 列对应 base。不要只对关节求导；两类雅可比都必须包含 base 部分才能在浮动基座下成立。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q03</b> · 摩擦锥 friction cone 是什么？为什么在 MPC / WBC 里通常做成线性化金字塔约束？</summary>

**答**：**摩擦锥**：地面接触力的物理可行域，约束法向力 $f_n \ge 0$（不能拉脚）和切向力 $|f_t| \le \mu f_n$（库伦摩擦不滑）。几何上是一个以法向为轴、半角 $\arctan\mu$ 的圆锥。

**为什么线性化**：库仑摩擦锥可表示为二阶锥约束。用多面体近似后，接触力满足一组线性不等式。如果代价为凸二次函数且其他约束也为仿射条件，就可写成凸二次规划。

**线性化代价**：4 边**内接**金字塔保守（切平面面积比圆锥小约 36%）但**安全**。不会让机器人违反真实摩擦；8 边内接更贴近圆锥；**外接矩形**（$|f_x|, |f_y| \le \mu f_z$）反而**不保守**，角点会超出圆锥。生产里 4 / 8 边内接是常见取舍。

**易错**：摩擦锥约束 $|f_t| \le \mu f_n$ 是非线性的，不是简单 $|f_t| \le \mu f_{n,\max}$；不要在写 QP 时把 $f_n$ 当常数。MIT Cheetah Convex MPC 通过同时把法向力和切向力作为决策变量、配合金字塔近似，把整个问题变 QP。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q04</b> · 质心动力学（centroidal dynamics）和单刚体模型（SRBM）有什么区别？为什么 MPC 常用 SRBM？</summary>

**答**：两者都是**简化模型**，但抽象层次不同：

| | 单刚体模型 SRBM | 质心动力学 |
|---|---|---|
| 假设 | 把整机当一个刚体，惯量矩阵常数 | 用整机的质心动量 $h_G$ 描述系统状态 |
| 状态 | 质心位置 / 姿态 / 速度 / 角速度 | 线动量 + 角动量 + 质心位置 |
| 输入 | 各支撑足的接触力 $f_i$ | 同上（接触力直接产生动量变化率） |
| 用途 | MIT Cheetah 凸 MPC、Convex MPC | 更精细的 NMPC / WBC 内的质心任务 |

**为什么 MPC 偏爱 SRBM**：① 假设腿质量小 + 惯量近似常数仍不足以使动力学线性；凸 MPC 还需处理姿态、陀螺项和质心到接触点的力臂等非线性；② 加上摩擦锥金字塔近似后整个问题是 QP，可 100-500 Hz 解；③ 实测在四足上效果已经够好。

**易错**：SRBM **忽略了腿的惯量**。快速摆腿时会有几个百分点的建模误差；高动态任务（跳跃、奔跑）需要全身动力学或质心动力学补偿。质心动力学不等同于 SRBM，前者是更通用的降阶表达。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q05</b> · 什么是 ZMP（零力矩点）？和 CoP、Capture Point、DCM 是什么关系？</summary>

**答**：**ZMP（Zero Moment Point）**：地面上一个虚拟点，绕该点地面反力对水平面的力矩为零。**当 ZMP 严格落在支撑多边形内**，机器人不会绕支撑边沿翻倒；到达边缘表示相应方向的支撑力矩裕度耗尽，机器人仍可能通过迈步等方式恢复。

**几个概念对比**：
- **CoP（压力中心）**：实际地面反力的加权重心。**ZMP = CoP 当 ZMP 落在支撑多边形内**；落出去 ZMP 不再有物理意义，CoP 仍在边界上
- **Capture Point**：机器人当前状态下，若立即把脚踩到该点上，就能在不再迈步的情况下回到静止
- **DCM（Divergent Component of Motion）**：质心动量的发散分量，是 Capture Point 的通用化连续形式；DCM 轨迹规划可以反推质心 + 落脚点

**应用**：传统人形（ASIMO/HRP）用 ZMP 离线规划质心轨迹；现代人形多用 DCM / Capture Point 做在线规划，对扰动响应更快。

**易错**：ZMP 反映有支撑时的动态接触可行性，单次位于支撑多边形内不保证后续动态稳定，对快速动态（如跑步飞行相）失效。飞行相没有 ZMP，需要质心动量守恒分析。

</details>

<details class="qa" id="q06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q06</b> · Pinocchio / Drake / RBDL 这几个动力学库各自的定位？Pinocchio 的哪些功能适合腿足机器人？</summary>

**答**：Pinocchio 提供正逆动力学、质量矩阵和解析导数，方便把浮动基座模型接入运动优化。Drake 还提供仿真、系统建模和数学优化工具，适合在同一框架中搭建多个模块。RBDL 较轻量，适合直接调用刚体动力学算法。选库时核对机器人模型格式、需要的导数、现有控制器接口，以及目标硬件上的求解时间。

**易错**：能计算机械臂运动学，不一定能直接建立所需的浮动基座动力学。应核对库对基座、接触约束和所需坐标表示的支持。

</details>

<details class="qa" id="q07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q07</b> · RNEA、CRBA、ABA 三种动力学算法各自解决什么问题？复杂度怎么样？</summary>

**答**：刚体动力学三大经典算法（Featherstone）：

| 算法 | 问题 | 复杂度 | 用途 |
|---|---|---|---|
| **RNEA** | 逆动力学 $\tau = f(q, \dot{q}, \ddot{q})$ | $O(n)$ | WBC 控制律 |
| **CRBA** | 求质量矩阵 $M(q)$ | $O(n^2)$ | KKT 系统 / 解析微分 |
| **ABA** | 正动力学 $\ddot{q} = f(q, \dot{q}, \tau)$ | $O(n)$ | 仿真器内核 |

**控制中怎样选用**：WBC 需要 $M$（CRBA）+ 逆动力学算力矩（RNEA）；仿真器要正推状态（ABA）。

**易错**：逆动力学由给定运动求所需力矩，正动力学由已知力矩求加速度。比较运行时间时还要说明连杆数量、模型结构和硬件。

</details>

## MPC 系列

<details class="qa" id="q08">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q08</b> · MIT Cheetah 提出的 Convex MPC 怎么把腿足运动控制问题做成凸优化？</summary>

**答**：MIT Carlo & Wensing 2018 的 Convex MPC（应用于 Cheetah 3）做了几个关键近似把非凸 NMPC 化简到 QP：

1. **单刚体模型 SRBM**：忽略腿质量，整机当一个固定惯量的刚体
2. **小角度假设**：在 hover frame 里把 roll/pitch 当小量，旋转动力学 $I\dot{\omega} = \tau - \omega \times I\omega$ 中的 $\omega \times I\omega$ 项忽略（线性化）
3. **接触序列预先给定**：哪只脚什么时间落地由 gait scheduler 输出，不作为决策变量，避免组合优化
4. **摩擦锥金字塔近似**：4-边线性化（见 Q03）

如果离散动力学和约束都是仿射的，代价为凸二次函数，就得到凸二次规划。能否实时取决于预测长度、问题结构、求解容差和硬件。

**易错**：原论文 30 Hz 是 MPC 重规划频率，**底层关节力矩控制器跑 1 kHz 甚至更高**。别把 MPC 频率和电机控制频率混为一谈。

</details>

<details class="qa" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q09</b> · MPC 的预测时域 / 控制时域怎么选？为什么腿足 MPC 一般 0.3-0.5 s、10-20 个时步？</summary>

**答**：选时域的两个权衡：

- **太短**：看不到未来一个完整步态周期，控制器决策短视（脚还没落地就结束）
- **太长**：模型误差可能累积。增加离散步数也会增加决策变量或约束，求解时间应在目标硬件上测量。

**预测时域怎么选**：时域要看得到接下来影响平衡的支撑切换，也要让求解器在控制周期内返回。对不同长度比较步态误差、约束违反和超时率。

**控制时域 vs 预测时域**：MPC 标准定义中控制时域 ≤ 预测时域。预测时域看远，控制时域内的控制变量做决策变量；腿足里通常**两者相等**简化实现。

**易错**：不要假设时域越长越好，长时域要求模型在 0.5 s 内仍准确，超过这个时间 SRBM 误差会显著上升。NMPC（非线性 MPC）可以用更长时域（1 s+），但算力代价大。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q10</b> · MPC 求解器对比：OSQP vs qpOASES vs HPIPM，腿足实时控制怎么选？</summary>

**答**：OSQP 用 ADMM 求解，适合利用稀疏矩阵和上一拍的解。qpOASES 采用主动集方法，当相邻时刻的有效约束变化较小时可利用热启动。HPIPM 的结构化内点法可利用预测时域中的分块结构。选型时在目标硬件上使用同一批实际问题，比较尾延迟、最坏迭代数、可行性误差，以及超时后能否及时退回已有控制方案。

**易错**：OSQP 是一阶方法，对 ill-conditioned 问题收敛慢。MPC 代价矩阵尺度差异大时要先做预处理 / 缩放。

</details>

<details class="qa" id="q11">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q11</b> · PID、LQR、MPC 与 RL 在腿足控制中的定位和取舍是什么？</summary>

**答**：PID 以误差反馈实现局部跟踪；LQR 在给定线性模型和二次代价下计算反馈增益；MPC 滚动优化有限时域，可显式处理接触力、摩擦与状态约束。腿足也广泛研究 RL 策略，既可输出关节目标，也可与模型控制结合。选型要看模型误差、算力、接触变化、训练覆盖及安全要求。

**易错**：不能说四足都用 MPC或PID 只能用于最低层。MPC 的约束优势不代表所有问题都能在固定 1 ms 内求解，LQR 也有有限时域形式。

**参考资料**：[MIT Convex MPC 论文](https://dspace.mit.edu/entities/publication/bc8c7e1e-5830-443f-a879-787947111fcf)、[大规模并行腿足 RL 论文](https://proceedings.mlr.press/v164/rudin22a/rudin22a.pdf)。

</details>

<details class="qa" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q12</b> · 接触时序（contact schedule / gait scheduler）在 MPC 里是怎么编码进去的？热切换怎么避免抖动？</summary>

**答**：**接触时序**：一个 0/1 矩阵 $s_i^k$，表示第 $k$ 个 MPC 时步、第 $i$ 只脚是否接触地面。Convex MPC 把它**预先给定**（gait scheduler 输出），不作为优化变量，这才能保持凸性。

**怎么用**：
- $s_i^k = 1$（支撑相）：摩擦锥 + 力上限约束生效；摆动相约束变为 $f_i^k = 0$
- 与 swing-leg 控制器协作：摆动期 $f_i^k = 0$，足端轨迹由独立的 swing leg 控制器（如五次多项式插值）执行

**避免抖动**：① 落地 / 离地切换瞬间，QP 解会有跳变 → **力的差分项**加入代价（$\| f^{k+1} - f^k \|^2$）；② 接触序列由 finite state machine 维护，不允许中途修改；③ 接触检测用低通滤波 + 滞回。

**易错**：如果脚提前触地或原本的支撑脚打滑，旧接触计划可能已经无效。更新当前状态后，应让规划器与摆动腿控制器同时看到新的接触安排。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q13</b> · 摆动腿（swing leg）轨迹一般怎么设计？为什么常用五次多项式或 Bezier？</summary>

**答**：摆动腿轨迹要求：① 起飞点与落地点匹配；② 起飞 / 落地速度 = 0（避免冲击）；③ 中间有抬腿高度（避障）。

**为什么五次多项式（quintic / minimum-jerk）**：六个边界条件（起 / 落各一对 位置 / 速度 / 加速度）刚好对应五次多项式的 6 个系数，解析可求；jerk 最小 ⇒ 加速度平滑 ⇒ 电机受力舒缓。MIT Cheetah 用五次 + 可调最高点（apex height）。

**Bezier 曲线**：通过控制点直观调形，常用于希望前快后慢或避开高障碍的轨迹；ANYmal 系列也常用。

**落脚点怎么算**：常用 Raibert heuristic $p_{foot} = p_{hip} + \frac{v T_{st}}{2} + k(v - v_{des})$，其中 $T_{st}$ 是支撑相时长、$k$ 是反馈增益。RL 训练的策略可以学到更精细的落脚点选择。

**易错**：摆动期不能假设质心匀速，MPC 给的质心轨迹是变速的，落脚点要用 MPC 输出的预测质心位置而不是当前位置。

</details>

<details class="qa" id="q14">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q14</b> · NMPC（非线性 MPC）和 Convex MPC 比，哪些场景值得为额外算力换更优解？</summary>

**答**：如果接触时序已知，而且工作点附近的线性模型足够准确，可把预测控制写成凸优化问题，便于热启动。大角度转身或接触力与姿态强耦合时，线性近似可能改变可行轨迹，非线性 MPC 可以直接表达相应动力学。

**易错**：模型更精细不等于每次都能算出更好的动作。还要比较求解是否及时、初值不好时能否收敛，以及超时后的控制方式。

</details>

## 全身控制 WBC

<details class="qa" id="q15">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q15</b> · WBC（whole-body controller）的核心思想是什么？为什么需要任务优先级？</summary>

**答**：全身控制要同时处理多个目标。例如人形机器人伸手取物时，既要让手靠近杯子，又要维持支撑并遵守关节限位。加权优化把不同目标的误差放进同一个代价函数，计算较直接，但权重只能表达折中。严格分层优化先满足高优先级任务，再利用剩余自由度完成次要任务。硬件和接触限制可作为单独的约束处理。

**易错**：任务优先级不能创造新的自由度。若平衡和关节限位已经占用了可用运动空间，末端目标就可能暂时达不到。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q16</b> · TSID 和 HQP（hierarchical QP）的区别？weighted QP 和 strict hierarchy 各自的取舍？</summary>

**答**：TSID 是 Task-Space Inverse Dynamics 框架（Saab 2013 + stack-of-tasks/tsid 库），内部 solver 实际做 HQP 严格分层，但**同一层可用权重软化**多个任务；HQP 特指严格层级。常用对比 weighted vs strict hierarchy：

| | 加权 QP（单层） | 严格 HQP（多层） |
|---|---|---|
| 结构 | 任务加权，单 QP | 多层，高层零空间传给低层 |
| 调参 | 通过权重折中各任务的误差 | 严格不冲突，但难实现 |
| 计算 | 单 QP（毫秒） | k 层 QP（更慢） |
| 代表实现 | OpenSoT 加权 / Pink IK QP | tsid SolverHQP、OpenSoT 严格 |

**取舍**：加权简单快、调参直观，但极端配置下低优先级可能增大高优先级任务的误差；严格 HQP 理论严格但实现复杂。

**实务**：调试时可构造两个互相冲突的任务，检查高优先级任务能否保持原有精度。

**易错**：同一层可以给不同任务设置权重，用于折中误差。跨层的严格优先级要求下层不能降低上层已经达到的最优程度。

</details>

<details class="qa" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q17</b> · OSC（operational space control）vs TSID：本质区别在哪？</summary>

**答**：两者都把任务空间映射到关节力矩，但范式不同：

| | OSC（Khatib 1987） | TSID（Saab 2013） |
|---|---|---|
| 形式 | 闭式 $\tau = J^\top (\Lambda \ddot{x}_{des} + \mu + p)$ | QP 优化 |
| 不等式约束 | 不自然支持 | 原生支持（摩擦锥 / 关节限位） |
| 速度 | 矩阵运算，超快 | QP 求解，几毫秒 |
| 浮动基座 | 需额外处理 | 原生支持 |

**OSC 本质**：把动力学投影到任务空间 $\Lambda \ddot{x} + \mu + p = F$ 反解力矩；固定基机械臂上单层任务优于 TSID。

**TSID 优势**：统一处理浮动基座 + 接触约束 + 多任务，是腿足/人形的天然选择。

**实务**：需要比较两种实现时，可以固定接触和任务，分别检查任务跟踪误差及约束是否得到满足。

**易错**：OSC 不是过时，单任务 + 已知接触状态时仍更快；TSID 的优势在多任务 + 不等式约束。

</details>

<details class="qa" id="q18">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q18</b> · WBC 和 MPC 一般怎么配合？层次频率怎么分？</summary>

**答**：MPC 根据当前状态和未来接触时序，规划一段质心运动或支撑力。WBC 在每个跟踪周期结合实测姿态、足端接触和关节限制，把参考转换为可执行的关节目标或力矩。电机驱动器再闭环跟踪。频率要根据求解耗时、传感器更新和硬件带宽确定，接口应传递坐标系、时间戳与参考轨迹的有效期。

**易错**：采用单刚体模型的 MPC 通常只给出质心运动或足端力，仍需把它们转换成关节指令。使用全身动力学并直接输出关节命令的方案，接口会不同。

</details>

<details class="qa" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q19</b> · 零空间投影（null-space projection）在 WBC 里怎么用？为什么这样能保任务优先级？</summary>

**答**：**零空间投影**：把低优先级任务的控制信号投影到高优先级任务的零空间（不会改变高优先级任务的输出），从而实现低优先级不干扰高优先级。

**数学形式**：若高优先级任务雅可比 $J_1$，则零空间投影矩阵 $N_1 = I - J_1^+ J_1$。低优先级 $\ddot{q}_2$ 控制律变为：
$$\ddot{q} = J_1^+ (\ddot{x}_{1,des}-\dot{J}_1\dot{q}) + N_1 \ddot{q}_2$$
左边任意 $\ddot{q}_2$ 都不影响 $\ddot{x}_1$，因为 $J_1 N_1 = 0$。

**HQP 中的用法**：每一层解完后，把它的零空间作为下一层的可用动作空间，递归到底。等价于多层 QP，每层在前层零空间内优化。

**易错**：**零空间维度可能不够**。高优先级任务用了 $k$ 个自由度，只剩 $n-k$ 个给低优先级；机械臂 7 关节时只剩 1 维，几乎没法干次要任务。这是 redundancy（冗余度）不足的根本限制，加任务前要算清楚自由度账。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q20</b> · 阻抗控制、导纳控制、力位混合控制在腿足里的应用场景对比？</summary>

**答**：三者都是含柔顺性的控制策略，关键区别在输入-输出因果方向：

| | 阻抗 Impedance | 导纳 Admittance | 力位混合 Hybrid |
|---|---|---|---|
| 输入→输出 | 运动偏差 → 力 | 力偏差 → 运动 | 分方向：力 / 位置正交 |
| 适用机器人 | 力矩控制电机 | 位置控制电机 + 外置 F/T | 两者皆可 |
| 接触稳定性 | 接触刚硬环境也稳 | 刚硬环境易振 | 力方向稳，位置方向精确 |

**腿足应用**：
- **支撑腿** = 阻抗控制：虚拟弹簧-阻尼吸收着地冲击；摆动腿 = 位置控制
- **loco-manipulation** = 阻抗 + 力位混合：抓物方向位置，接触方向力
- **早期人形（ASIMO 等位置控电机）** = 导纳控制：F/T 外环算位置参考、内环 PID 跟踪

**易错**：阻抗控制可以表现得很柔顺，导纳控制也不等于自动稳定。两者都要结合控制周期、反馈带宽、增益和接触环境验证。

</details>

## RL-based locomotion

<details class="qa" id="q21">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>Q21</b> · 用 PPO 训腿足 locomotion，为什么 IsaacGym / IsaacLab 这种 GPU 并行仿真是事实标准？</summary>

**答**：PPO 每轮都要采集较新的轨迹。让多个独立机器人在 GPU 上同时仿真，可批量生成观测并运行策略。如果物理引擎和策略共享显存，还能少搬运一次数据。并行数应结合显存、传感器负载、每段轨迹长度和优化批大小选择，分别看每秒环境步数以及训练到同一成功率的实际时间。

**易错**：envs 不是越多越好，同样的并行数在不同场景和硬件上可能遇到完全不同的瓶颈，应实际测量。

</details>

<details class="qa" id="q22">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q22</b> · 腿足 locomotion 的 reward 一般怎么设计？为什么常拆 task / style / regularization 三类？</summary>

**答**：先用任务奖励说明机器人要做什么，例如跟踪给定前进速度。若只看速度，策略可能拖脚或用很大的力矩达到目标，可以再用步态项描述抬脚和支撑节奏，用正则项限制能耗、动作突变或关节越界。每加一项都要回看步态和任务结果，防止机器人为了少耗能干脆不走。

**易错**：**不要直接奖励前进距离**，会鼓励冲刺然后摔倒；用速度命令跟踪误差作为 task reward 更稳。

</details>

<details class="qa" id="q23">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q23</b> · 课程学习（curriculum）在腿足 RL 里怎么搭？常见做法有哪些？</summary>

**答**：如果策略在复杂地形上总是刚起步就摔倒，可以先降低速度或地形难度，让它取得足够的成功经验。

**常见类型**：
1. **速度命令**：从 ±0.5 m/s 开始按成功率扩到 ±2 m/s
2. **地形**：平地 → 斜坡 → 阶梯 → 碎石，game-style 关卡进阶
3. **扰动**：早期不推、后期加大随机外力 / 质量随机化
4. **机器人姿态**（人形特有）：上身先固定、下身学走，再放开上身

**实务**：按 episode return 或成功率触发难度提升；停滞太久回退一级。IsaacLab / Newton 内置 progress-based terrain curriculum 模板。

**易错**：curriculum 不是越激进越好。过快进阶会催化策略遗忘早期能力（catastrophic forgetting）；通常保留旧难度环境做经验回放。

</details>

<details class="qa" id="q24">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q24</b> · RMA（Rapid Motor Adaptation）的核心思想是什么？两阶段训练分别学什么？</summary>

**答**：RMA（Kumar et al, RSS 2021, UC Berkeley + CMU + FAIR）解决训练时有特权信息（摩擦、质量、扰动力），部署时只有本体感觉的 gap。

**两阶段**：
- **阶段一**：策略输入 = 本体感觉 + privileged info 的 latent $z$，PPO 训到收敛
- **阶段二 · Adaptation Module**：从近 N 步本体感觉历史**监督预测** $z$；部署时 adaptation module 替代特权编码器

**部署**：原始 RMA 的适应模块运行于约 10 Hz，基础策略约 100 Hz，几百毫秒内适应新环境（不同摩擦、负载）。原论文 A1 在沙地、草地、徒步路径上零 fine-tune 走过。

**为什么有效**：本体感觉历史**隐含**环境信息（打滑、扭矩异常对应低摩擦），encoder 学的就是从隐含信号恢复 latent。

**易错**：不同地形可能留下相似的本体感觉信号，适应模块未必能分辨。应在未见地面、负载与扰动下分别验证。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q25</b> · 教师-学生（teacher-student）蒸馏在腿足 RL 里为什么经常使用？privileged info 一般有哪些？</summary>

**答**：仿真教师可以读取摩擦、负载、外力和完整地形，先学会在这些条件下行走。部署时学生通常只能看到关节、IMU，以及实际装有的相机或深度传感器。训练学生时可模仿教师动作，也可根据历史观测估计教师使用的环境表示。关键在于学生能否从自己的观测中区分不同情况。

**易错**：教师不能太强，privileged info 让教师拿到超人类信号，学生本体感觉就是恢复不出来时，蒸馏永远失败；要保证 privileged info 与本体感觉有可学习的映射关系。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q26</b> · Walk These Ways 提出的 MoB（Multiplicity of Behavior）想解决什么问题？</summary>

**答**：传统 locomotion 策略一个模型只学一种步态/速度风格，调速度命令仍是同一步态。**新任务（爬阶、推门）就要重新训**。

**MoB 的洞察**：让单个策略学一个**结构化的行为族**（family），通过外部参数（步态周期、抬腿高、躯干姿态）切换行为；新任务时**不重训，只调参数**。

**做法**：
- Reward 里加入 gait-encoding 项，强制策略在不同周期/相位下都能跟踪
- 训练时随机抽样所有行为参数（速度、步态周期、抬腿高、躯干俯仰）
- 部署时人 / 高层 / 脚本动态指定参数

**结果**：Margolis & Agrawal 在 Unitree Go1 上展示一个策略可以做：跑、跳、爬阶、蹲下、舞蹈、抗推。**全是同一个网络权重**。CoRL 2022 (arXiv 2212.03238) 开源 walk-these-ways 仓库被广泛复用。

**易错**：控制参数可调，不代表任意新动作都能通过调参得到。要说明策略训练时覆盖了哪些速度、步态和姿态组合。

</details>

<details class="qa" id="q27">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>Q27</b> · ASAP 通过什么机制对齐仿真和真机？delta action model 起什么作用？</summary>

**答**：ASAP（CMU + NVIDIA, 2025-02, arXiv 2502.01143）解决人形 sim-to-real 剩余 gap。IsaacGym 训得好的策略到 Unitree G1 上仍会摔。

**两阶段**：① 仿真预训练，retargeted 人体动作 + PPO 训运动跟踪；② 实机收集 (state, sim_action, real_outcome)，学习动作修正，使仿真中复现同一指令下的真机运动轨迹，无需把两个已知动作逐项做差作为标签，装进仿真器后 fine-tune 原策略。

**为什么是 action**：相比改 dynamics（actuator net），改 action 更简单。少量真机数据、小 MLP 即可。

**关键贡献**：IsaacGym → IsaacSim / Genesis / Unitree G1 三套迁移都验证；与 RMA / actuator net **互补**可叠加。

**易错**：ASAP 不是纯零样本 sim2real，需真机数据；零样本场景仍要回到 actuator network + 域随机化。

</details>

<details class="qa" id="q28">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q28</b> · HIM（Hybrid Internal Model）/ belief encoder 在 RL locomotion 里起什么作用？</summary>

**答**：HIM 从近期本体观测和动作历史估计显式基座速度与隐式稳定性表征。速度支路学习预测速度，隐式支路通过对比学习对齐下一时刻的表征。策略部署时用可测信号；训练的价值网络还使用仿真提供的外力和周围地面高度。

**易错**：不要把部署时不用地形真值，说成整个训练过程没有特权信息。

</details>

## 人形遥操作 Teleop

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q29</b> · OPEN-TeleVision 这套系统的核心组件是什么？为什么要用 Apple Vision Pro？</summary>

**答**：OPEN-TeleVision 让操作者通过头显看到机器人双目相机的画面，系统同时追踪操作者的头部、手腕和手指，把姿态映射为机器人可以跟踪的目标。头显的价值在于让观察视角与手部控制配合起来。选择设备时要实测遮挡下的跟踪稳定性、图像回传延迟和持续操作的舒适度，不能只看标称精度。

**易错**：主要解决上身teleop，腿部仍由 RL/MPC 自主控制，操作员不直接控腿；这是与 Mobile ALOHA 全身遥操的关键差别。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q30</b> · 人形 teleop 的 motion retargeting 怎么做？SMPL 到机器人骨架的尺寸校准为什么麻烦？</summary>

**答**：先对齐人体与机器人关节的对应关系、坐标轴和比例，再用逆运动学或学习模型匹配手、脚等关键部位的轨迹。即使两者肩部转过相同角度，手臂长度不同也会让手停在不同位置。重定向还要检查关节限位、足底接触、自碰撞和平衡，否则几何上像人的动作也可能无法执行。

**易错**：忽略骨长差异直接 retarget 会让摸鼻子变成机器人手在面前 30 cm，这是 H2O / HumanPlus 强调先做体型对齐的原因。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q31</b> · 主从双臂遥操作和 VR 手部跟踪，分别适合哪些操作任务？</summary>

**答**：主臂与从臂结构相近时，可以直接建立关节对应关系。操作员握住主臂完成动作，从臂跟踪并记录双臂示教，适合固定工作台上的重复精细操作。Mobile ALOHA 还把底盘运动与双臂动作一起记录。VR 设备不要求有一套对应的主臂，活动范围更灵活，但要解决人体手部与机器人结构之间的映射。

**易错**：Mobile ALOHA 低成本是相对工业级。开源套件仍约 $32K，不是几千块业余项目。

</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q32</b> · H2O / OmniH2O 的训练流程：人体动作怎么变成机器人能执行的可行轨迹？</summary>

**答**：H2O / OmniH2O（CMU LeCAR Lab, arXiv 2403.04436）从大规模人类动作（AMASS / Motion-X）训人形模仿任意动作的策略。

**流程**：先把人体动作映射到机器人的关节和末端，再测试示范是否满足关节范围、接触和平衡约束。根据教师策略对参考动作的跟踪情况筛选训练数据，最后训练部署使用的策略。

**部署**：实时输入操作员 SMPL keypoints（VR / 视觉 pose），策略出关节动作。

**OmniH2O 升级**（CoRL 2024, arXiv 2406.08858）：通用接口（VR / RGB / 语言）+ dexterous 全身 teleop + 自主策略 + OmniH2O-6 数据集。

**易错**：H2O 不是零样本 retargeting。先要大量人类动作训策略；罕见动作仍需重训。与 Mobile ALOHA 的 demo→BC 路径完全不同。

</details>

<details class="qa" id="q33">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q33</b> · teleop 数据采集为什么对模仿学习这么关键？数据飞轮里它处于什么位置？</summary>

**答**：真机遥操作能同时记录机器人看到的场景、当时的关节状态和操作者给出的动作，适合用行为克隆训练初始策略。人类视频覆盖广，但通常缺少对应的机器人动作。策略部署后，可专门收集夹爪偏离、物体滑落等失败状态，并记录人如何接管和恢复。记录时要对齐时间戳，区分策略动作与人工动作，再决定哪些片段用于下一轮训练。

**易错**：teleop 不能涵盖机器人自遇失败状态。DAgger / 真机 RL 在飞轮后期仍不可或缺。

</details>

<details class="qa" id="q34">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q34</b> · 闭环 teleop 中的延迟（视觉反馈 + 控制下行）一般多少？怎么补偿？</summary>

**答**：分开测两条链路：从相机曝光到头显显示，以及从手柄采样到机器人实际响应。人的反应时间另算，平均值和尾延迟都应记录。图像排队时可丢弃过期帧，运动命令应带时间戳。让机器人本地负责平衡和快速反馈，操作者给较慢的任务目标。预测显示可以改善操作体验，但画面应能区分预测状态和实测状态。

**易错**：先区分通信延迟和操作者本身的反应时间。机器人在本地处理快速反馈，可以减少等待远程指令的影响，但操作者看到的画面仍有延迟。

</details>

## Loco-manipulation / 上下身解耦

<details class="qa" id="q35">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q35</b> · HumanPlus 的 shadowing + imitation 两阶段方案是怎么走的？</summary>

**答**：HumanPlus（Stanford, arXiv 2406.10454）目标是机器人实时跟一个人的动作，再从这些 shadowing 数据学自主执行任务。

**两阶段**：① **Shadowing**：操作员做动作 → RGB pose estimation → retarget → 机器人模仿（10 Hz）。底层 Humanoid Shadowing Transformer 接 32 维姿态出 19 维关节命令；② **Imitation**：shadowing 演示当 demo，训 HIT（类 ACT）出动作 chunk，机器人自主执行。

**为什么这样设计**：① shadowing 只要 RGB 门槛低；② 同时拿到人体动作 + 机器人本体感觉对齐数据；③ 跑跳拳击抓物都验证过。

**真机**：Unitree H1，几十 demo 后自主穿鞋、写字、抓物。

**易错**：shadowing 不等同 OPEN-TeleVision。前者机器人跟人模仿（无 VR），后者沉浸式控机器人（有 VR）；用途不同。

</details>

<details class="qa" id="q36">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q36</b> · ExBody 为什么解耦上下身控制？上身跟模仿、下身只跟踪速度有什么取舍？</summary>

**答**：ExBody 用一个全身策略输出关节目标。训练时要求上身跟踪重定向的人体动作，腿部放松逐关节模仿，主要跟踪机身运动目标，让策略自行选择能维持平衡的步态。这样可以保留上身动作的表现力，也减少了严格复制人体步法的困难。

**易错**：分开定义上下身的训练目标，并不意味着两部分在物理上彼此独立。伸手或搬运负载仍会改变整机平衡，必须检查下肢能否补偿。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q37</b> · Loco-manipulation 任务里，腿的运动会扰动臂的精度。主流怎么处理这种耦合？</summary>

**答**：机器人迈步时，躯干运动会改变手的位置；手臂伸出或搬起重物，也会改变支撑腿需要承担的力。在分层方案中，可把躯干姿态和预计运动传给手臂控制器做补偿。要求更紧的协调时，可在全身优化中同时加入末端轨迹、接触和关节限制，或训练联合策略。比较方案时要同时测走路稳定性、末端误差和扰动后的恢复能力。

**易错**：即使各臂关节都跟上了自己的目标，躯干晃动仍会使手偏离世界坐标中的目标。要同时检查躯干位姿和末端轨迹。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q38</b> · 人形 stand-up 起立 policy（HoST）和 walking policy 为什么分开训？</summary>

**答**：HoST（SJTU + Shanghai AI Lab + HKU, arXiv 2502.08378）是首个让人形在多姿态下自主起立的工作（Unitree G1 上验证）。

**为什么不和 walking 一起训**：
1. **状态空间不同**：起立从 lying / kneeling / leaning 等极端姿态，walking 从直立。一个策略两边都做难度爆炸
2. **奖励冲突**：起立要低→高渐进奖励，walking 要维持高姿态，混训不收敛
3. **课程顺序**：先训 walking（基础），起立训练时 walking 已稳，可以当结束条件用

**HoST 核心技巧**：
- 把起立分阶段（lying → kneeling → squat → stand），各阶段单独奖励 + 自动 curriculum
- 训练时随机化跌倒姿态（不只平躺）
- 部署时跌倒检测 → 切起立 policy → 站起后切回 walking

**易错**：独立训练是可选的工程方案。两种策略一起部署时，尤其要验证跌倒检测、起立结束判定，以及切回行走时的姿态与速度。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q39</b> · 全身 VLA 与分层控制怎样结合？从像素到动作是否等于一个模型直接输出力矩？</summary>

**答**：全身视觉运动策略已有公开系统案例，但端到端并不自动意味着同一个大模型每周期直接输出力矩。Figure 的 Helix 02 官方说明中，S2 处理语义，S1 生成全身关节目标，S0 在更快时标跟踪并处理全身协调。讨论方案要明确输出是目标位姿、关节目标还是执行器命令，以及闭环反馈和约束由谁负责。

**易错**：不要沿用VLA 只能管上身或只能做高层规划的结论；厂商演示说明其架构与特定任务表现，不证明所有人形任务已解决。

**参考资料**：[Figure Helix 02 官方架构](https://www.figure.ai/news/helix-02)。

</details>

## Sim-to-Real for legged

<details class="qa" id="q40">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q40</b> · 域随机化 domain randomization 在腿足 sim2real 里怎么用？哪些参数必须随机？</summary>

**答**：**域随机化（DR）**：训练时随机化仿真器参数，让策略学到对参数分布鲁棒的特征。部署到真机时把真机当作分布中的一个样本。

**腿足必须随机化的参数（高优先级）**：
1. **质量 / 惯量**：可根据实际搭载的电池型号、负载重量及其位置确定范围；电量变化本身不造成可观的整机质量改变
2. **摩擦系数**：脚 - 地接触摩擦 0.4-1.2（不同地面）
3. **电机参数**：扭矩限制、PD 增益（actuator delay）
4. **观测噪声**：IMU 漂移、关节编码器抖动
5. **外部扰动力**：随机推力 50-100 N，持续 0.1-0.3 s

**次优先级**：
- 关节摩擦 / 阻尼、连杆质心偏移
- 地面接触刚度（软泥 / 硬地）
- 地形高度噪声（凹凸不平）

**范围怎么定**：先测实际设备的参数波动和辨识误差，据此设置初始范围。若策略失败，分别检查任务是否仍可行，以及训练数据是否覆盖真实边界。

**易错**：过宽的随机化范围可能让多数场景偏离真实设备，过窄又容易漏掉真实变化。先测参数与失败情况，再逐步调整范围。

</details>

<details class="qa" id="q41">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q41</b> · Hwangbo 等人的 actuator network 解决了什么问题？为什么单纯随机化电机参数不够？</summary>

**答**：Hwangbo et al, Science Robotics 2019（ANYmal 上验证），是腿足 sim2real 奠基工作之一。

**问题**：仿真器电机简化为指令 → 力矩线性模型，真实电机有：① 谐波减速器非线性摩擦 / 间隙；② 电流环动态（ms 级低通）；③ 编码器延迟；④ 高速扭矩-速度耦合。单纯随机化 PD 增益 + 力矩限制抓不到这些。sim 中走得好的策略到真机抖。

**Actuator Network**：在真机记录大量 (位置/速度/指令 → 实际力矩) 数据，训 MLP 拟合，然后**换掉仿真器的电机模型**。

**效果**：ANYmal 学到敏捷动态技能（如跑跳、从倒地起身），sim 训练后直接零样本部署到真机，2019 年的标杆结果之一。

**与 DR 关系**：互补。actuator net 抓**确定性**非线性，DR 抓**随机性**变化（样机差异、温度漂移）；可先拟合执行器的响应，再随机化仍不确定的参数，分别验证两步对迁移的作用。

**易错**：更换电机、减速器或驱动参数后，应重新测量实际响应。旧执行器模型若仍能解释新数据，不必仅因硬件型号变化就从头训练。

</details>

<details class="qa" id="q42">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q42</b> · Isaac Gym、Isaac Lab、MJX 和 MuJoCo Playground 有什么关系，各适合哪些任务？</summary>

**答**：

| 仿真器 | 解决了什么 |
|---|---|
| **IsaacGym**（2021-2024 EOL） | GPU 并行（数千 envs），RL 训腿足从天降到小时 |
| **IsaacLab**（2024-） | 接班 IsaacGym；物理后端可换 Newton；统一 IsaacSim 渲染 |
| **MJX / MuJoCo Playground**（2024-） | JAX-MuJoCo，**全 GPU + 全开源**，不绑 NVIDIA |

**痛点演进**：IsaacGym 解算力但视觉弱 + 接触粗糙 + 私有 PhysX；IsaacLab 解视觉 + 资产但仍绑 NVIDIA；MJX 解开源但工业级视觉仍弱。

**实务选择**：腿足本体感觉 RL → MJX；视觉 + 多机器人 + 工业部署 → IsaacLab；老项目 → IsaacGym（新项目不建议，已 EOL）。

**易错**：把 legged_gym 等旧项目迁到 Isaac Lab 时，需要检查机器人资产格式和训练接口。即使代码能运行，也要核对仿真中的关节和控制参数。

</details>

<details class="qa" id="q43">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q43</b> · 仿真到真机一般会先做 sim-to-sim（如 IsaacGym → MuJoCo）验证，为什么这一步很关键？</summary>

**答**：sim-to-sim（在第二个不同仿真器里跑同一策略）可以在上真机之前发现策略对特定接触模型或控制接口的依赖。

**为什么有用**：① 接触模型差异，IsaacGym（PhysX）和 MuJoCo（软接触）对接触建模不同，策略只在一个仿真器 work 说明对仿真细节过拟合；② 零成本验证，先发现问题；③ 跨仿真器表现是 sim2real readiness 的代理指标。

**Humanoid-Gym 等流程**：训练 IsaacGym（4096 envs 快）→ 验证 MuJoCo（接触模型不同）→ 真机 Unitree H1/G1。

**典型失败模式**：在第二个仿真器失败提示模型或接口存在差异，应核对哪套配置更接近真机，不能据此断定实机会失败。常见原因：接触延迟假设不一致；学到特定接触模型的 trick（利用 PhysX 不准做能量回收）；关节限位边界处理不同。

**易错**：sim-to-sim 不能替代 actuator network / DR。它只验证策略对仿真细节的鲁棒性，不能补偿真机的非建模动力学。

</details>

<details class="qa" id="q44">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q44</b> · 腿足机器人感知 locomotion（perceptive）里 height map / elevation map / depth camera 各自的取舍？</summary>

**答**：

| 表示 | 优势 | 劣势 |
|---|---|---|
| **Height map** | 紧凑（16×16）、维度低 | 离散化误差、遮挡需 inpaint |
| **Elevation map** | 历史融合、抗短时遮挡 | 计算 / 内存开销大 |
| **Depth 原始** | 最丰富、保留 3D | 数据量大、样本需求高 |

**选型依据**：高度图便于快速查询落脚点，但同一平面坐标可能对应多个高度。楼梯下方、有悬空障碍或遮挡严重时，要考虑更完整的三维表示和观测不确定性。

**为什么不用 RGB**：腿足策略对几何（高度）敏感，对颜色不敏感。depth 信息密度匹配需求。

**易错**：一帧深度图给出的是沿相机视线的距离。生成地形高度图还需要相机标定与位姿，并处理遮挡和未观测区域。

</details>

<details class="qa" id="q45">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q45</b> · 触地接触瞬间的非连续性怎么处理？仿真器里软接触 vs 硬接触的取舍？</summary>

**答**：硬接触模型常用冲量和不穿透条件近似很短的碰撞过程，触地时速度可以跳变。柔顺接触模型允许有限变形，用力与形变、相对速度的关系近似接触。选型要同时看时间步长、求解容差、足垫材料和落脚速度。用相同的落脚动作对照实测冲量、反弹与滑移，再决定怎样调接触参数。只调高刚度可能增加数值求解难度。

**易错**：MuJoCo 默认软接触对快速跑跳偏弹。训练后策略会利用弹力；要主动调硬或加阻尼，否则真机零样本失败。

</details>

---

## 备选题

<details class="qa" id="n1">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N1</b> · 谐波减速器 vs 行星减速器：人形哪些关节用哪种？为什么？</summary>

**答**：人形关节的两类主流减速器：

| | 谐波减速器（harmonic） | 行星减速器（planetary） |
|---|---|---|
| 减速比 | 高（30-200:1） | 低-中（3-30:1） |
| 体积 / 重量 | 紧凑、轻 | 体积大 |
| 反向间隙 | 几乎无 | 有（约 5-15 弧分） |
| 精度 | 高 | 中 |
| 成本 | 高（哈默纳科 / 绿的等） | 低 |
| 寿命 | 5000-10000 小时 | 较短，依赖润滑 |

**人形典型选型**：
- **小臂 / 腕 / 手**：谐波减速器（精度高、轻量）。特斯拉 Optimus 旋转关节用谐波 + 框架电机
- **大腿 / 髋部**：常用大功率行星 + QDD（quasi-direct drive）方案，要承载高动态冲击
- **膝盖**：两种都见，力大用行星，对精度要求高用谐波

**易错**：减速器类别不能单独决定关节精度和寿命。要结合传动比、载荷、冲击、润滑、温升和实际工作周期比较具体型号。

</details>

<details class="qa" id="n2">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N2</b> · 串联弹性致动器（SEA）和直驱（QDD）在腿足里各有什么优劣？</summary>

**答**：

| | SEA（串联弹性） | QDD（准直驱） |
|---|---|---|
| 结构 | 电机 + 减速器 + 弹簧 | 大扭矩电机 + 小减速比（5-10:1） |
| 力控 | 测弹簧形变得力矩 | 反推电流估力矩 |
| 抗冲击 | 弹簧吸收 | 电机本身被动柔顺 |
| 控制带宽 | 受弹簧动态限制 | 高带宽（直接控） |
| 代表 | NASA Valkyrie、IIT COMAN、ANYmal 腿部 | MIT Mini-Cheetah、宇树 Go / G1、Solo |

**串联弹性执行器**在传动链上串入弹性元件，可利用形变量估计传递力矩，也能缓冲碰撞；弹性带来的额外动态会影响可达到的控制带宽。

**QDD 接管原因**：① 永磁同步电机 + 高磁链让小减速比也能给足扭矩；② 无串联动力学、控制直接、带宽高；③ Mini-Cheetah 2018 证明跑跳可行；④ 维护简单。

**易错**：带关节扭矩传感器不能单独证明采用了串联弹性执行器。应查看弹性元件在传动链中的位置，以及其变形是否用于估计传递力矩。

</details>

<details class="qa" id="n3">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N3</b> · 为什么轮足机器人控制器主流是 LQR，而四足是 MPC？两者的本质区别是什么？</summary>

**答**：两轮轮足机器人在持续接触、接近直立的工作点附近，可以用倒立摆近似并设计 LQR，在线计算量小。四足行走时支撑脚会变化，MPC 便于加入接触时序、摩擦与力矩限制，并根据新状态重新规划。轮足也可能跳跃或越障，四足也能用局部线性反馈；应看具体步态、约束和可用算力。

**易错**：LQR 的稳定性结论有模型和可稳定化等前提。约束频繁激活时，MPC 可在优化中显式处理这些约束，也需要保障可行性和及时求解。

</details>

---

## 手撕代码

<span id="ch01"></span>

<details class="qa qa-handcoding" id="h01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×9</span> <b>✍ H01</b> · 手撕位置型 / 增量型 PID</summary>

**考察点**：PID 三项物理意义；位置型 vs 增量型公式差异；离散化 dt 处理；D 项放反馈避免设定值阶跃尖峰。

**实现**：

```python
class PID:
    def __init__(self, Kp, Ki, Kd, dt):
        self.Kp, self.Ki, self.Kd, self.dt = Kp, Ki, Kd, dt
        self.integral = 0.0
        self.prev_err = 0.0      # e(k-1)
        self.prev_prev_err = 0.0 # e(k-2)，增量型 D 项要
        self.prev_meas = 0.0     # 位置型 D 项放反馈量

    def position(self, sp, y):
        # 位置型：u(k) = Kp·e + Ki·Σe·dt + Kd·(-Δy/dt)
        e = sp - y
        self.integral += e * self.dt
        d = -(y - self.prev_meas) / self.dt   # 反馈微分，避免设定值阶跃尖峰
        self.prev_meas = y
        return self.Kp * e + self.Ki * self.integral + self.Kd * d

    def incremental(self, sp, y):
        # 增量型：Δu = Kp·(e-e₁) + Ki·e·dt + Kd·(e-2e₁+e₂)/dt
        e = sp - y
        du = (self.Kp * (e - self.prev_err)
              + self.Ki * e * self.dt
              + self.Kd * (e - 2 * self.prev_err + self.prev_prev_err) / self.dt)
        self.prev_prev_err, self.prev_err = self.prev_err, e
        return du   # 累加到上一步 u 上由调用方负责
```

**易错**：位置型必须配 anti-windup（→ H02）；增量型需保存 e(k-2) 才能算 D；D 项放误差时 setpoint 阶跃 → 微分尖峰，工程上一律放反馈量。

</details>

<span id="ch02"></span>

<details class="qa qa-handcoding" id="h02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>✍ H02</b> · 手撕 PID 抗积分饱和（anti-windup）</summary>

**考察点**：饱和来自执行器限幅 + 积分持续累加；clamping / back-calculation 两种主流做法；只限输出不限积分仍会 windup。

**实现**：

```python
class PIDAW:
    def __init__(self, Kp, Ki, Kd, dt, u_min, u_max, Kb=None):
        self.Kp, self.Ki, self.Kd, self.dt = Kp, Ki, Kd, dt
        self.u_min, self.u_max = u_min, u_max
        # 反算增益典型 Kb = 1/T_t，T_t≈T_i=Kp/Ki → Kb≈Ki/Kp（Åström 经验）
        self.Kb = Kb if Kb is not None else Ki / max(Kp, 1e-6)
        self.integral = 0.0
        self.prev_err = 0.0

    def step_backcalc(self, sp, y):
        # back-calculation：用 (u_sat - u_unsat) 反推压制积分
        e = sp - y
        d = (e - self.prev_err) / self.dt
        u_unsat = self.Kp * e + self.Ki * self.integral + self.Kd * d
        u_sat = max(self.u_min, min(self.u_max, u_unsat))
        # 积分更新含饱和反馈项；若未饱和该项为 0，退化为普通 PID
        if self.Ki != 0:
            self.integral += (e + self.Kb * (u_sat - u_unsat) / self.Ki) * self.dt
        self.prev_err = e
        return u_sat

    def step_clamp(self, sp, y):
        # clamping：积分项与误差同号且输出已饱和 → 暂停积分
        e = sp - y
        d = (e - self.prev_err) / self.dt
        u_unsat = self.Kp * e + self.Ki * self.integral + self.Kd * d
        saturated = (u_unsat >= self.u_max) or (u_unsat <= self.u_min)
        if not ((u_unsat >= self.u_max and self.Ki * e > 0) or (u_unsat <= self.u_min and self.Ki * e < 0)):
            self.integral += e * self.dt
        self.prev_err = e
        return max(self.u_min, min(self.u_max, u_unsat))
```

**易错**：只限 u 不限 integral → 仍 windup；Kb 过大过度补偿 → 欠调；双向饱和需上下限都判。

</details>

<span id="ch03"></span>

<details class="qa qa-handcoding" id="h03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>✍ H03</b> · 手撕一维 / 多维卡尔曼滤波（KF）</summary>

**考察点**：预测 + 更新两步；Kalman gain 在 prior 与 measurement 间权衡；Joseph form 协方差更新数值稳定；Q / R 物理含义。

**实现**：

```python
import numpy as np

class KF:
    def __init__(self, A, B, H, Q, R, x0, P0):
        # x_{k+1} = A x + B u + w,  z = H x + v;  w~N(0,Q), v~N(0,R)
        self.A, self.B, self.H = A, B, H
        self.Q, self.R = Q, R
        self.x, self.P = x0.copy(), P0.copy()

    def predict(self, u):
        self.x = self.A @ self.x + self.B @ u
        self.P = self.A @ self.P @ self.A.T + self.Q

    def update(self, z):
        S = self.H @ self.P @ self.H.T + self.R                  # 创新协方差
        K = self.P @ self.H.T @ np.linalg.inv(S)                 # Kalman gain
        y = z - self.H @ self.x                                  # innovation
        self.x = self.x + K @ y
        # Joseph form：对 K 任意值都保证 P 对称半正定，比 (I-KH)P 稳
        I = np.eye(self.P.shape[0])
        IKH = I - K @ self.H
        self.P = IKH @ self.P @ IKH.T + K @ self.R @ K.T

# 一维退化：A=B=H=1，所有矩阵 → 标量，K = P_pred / (P_pred + R)
```

**易错**：Q（过程噪声）与 R（测量噪声）颠倒；用 `(I-KH)P` 朴素式数值上易破坏对称性；初始 P₀ 过小 → 滤波器过度自信、收敛慢甚至发散。

</details>

<span id="ch04"></span>

<details class="qa qa-handcoding" id="h04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>✍ H04</b> · 手撕 EKF 预测 + 更新步</summary>

**考察点**：非线性 → 工作点 Jacobian 线性化；innovation 用 h(x) 而非 H·x；F、H 必须在最新状态处重算。

**实现**：

```python
import numpy as np

def ekf_step(x, P, u, z, f, h, F_jac, H_jac, Q, R):
    # f(x,u), h(x) 是非线性函数；F_jac/H_jac 返回相应 Jacobian
    # —— 预测 ——
    x_pred = f(x, u)
    F = F_jac(x, u)              # ∂f/∂x 在 (x,u) 处
    P_pred = F @ P @ F.T + Q
    # —— 更新 ——
    H = H_jac(x_pred)            # ∂h/∂x 在 x_pred 处（务必重算）
    S = H @ P_pred @ H.T + R
    K = P_pred @ H.T @ np.linalg.inv(S)
    y = z - h(x_pred)            # 均值用非线性 h，不要用 H·x_pred
    x_new = x_pred + K @ y
    I = np.eye(P.shape[0])
    IKH = I - K @ H
    P_new = IKH @ P_pred @ IKH.T + K @ R @ K.T   # Joseph form
    return x_new, P_new
```

**易错**：innovation 写成 `z - H·x_pred`（线性化只用于协方差传递，均值预测仍用 h）；F / H 在旧 x 处算未更新；强非线性下不切 UKF / IEKF 会发散。

</details>

<span id="ch05"></span>

<details class="qa qa-handcoding" id="h05">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>✍ H05</b> · 手撕 LQR 离散 Riccati 迭代</summary>

**考察点**：离散代数 Riccati 方程（DARE）不动点迭代；反馈律 u = -K x；与 KF 对偶（LQG）；Q 半正定 / R 正定要求。

**实现**：

```python
import numpy as np

def dlqr(A, B, Q, R, eps=1e-9, max_iter=2000):
    # 离散系统 x_{k+1} = A x + B u，二次代价 J = Σ(x'Qx + u'Ru)
    # 反向迭代 DARE：P_{k+1} = A'P A - A'P B (R + B'P B)^{-1} B'P A + Q
    P = Q.copy()
    for _ in range(max_iter):
        BtPB = B.T @ P @ B
        K = np.linalg.solve(R + BtPB, B.T @ P @ A)          # 暂存当前 K
        P_next = A.T @ P @ A - A.T @ P @ B @ K + Q
        if np.max(np.abs(P_next - P)) < eps:
            P = P_next
            break
        P = P_next
    else:
        raise RuntimeError('Riccati 迭代在给定步数内未收敛')
    # 稳定化解还需系统可稳定、状态代价对应的输出可检测
    K = np.linalg.solve(R + B.T @ P @ B, B.T @ P @ A)
    return K, P   # 控制律 u = -K @ x
```

**易错**：连续 / 离散 Riccati 公式弄混；R 必须正定（否则 R+B'PB 可能奇异）；用 `inv()` 而非 `solve()` 数值不稳；这里是固定工作点的调节问题；沿时变轨迹也可线性化，但应使用相应的时变模型和参考输入。

</details>

<span id="ch06"></span>

<details class="qa qa-handcoding" id="h06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>✍ H06</b> · 手撕四元数 ↔ 旋转矩阵互转</summary>

**考察点**：q = (w, x, y, z)；q → R 闭式；R → q 按 trace 分支避数值不稳；Hamilton vs JPL 约定；ROS / Eigen 顺序差。

**实现**：

```python
import numpy as np

def quat_to_rot(q):
    # q = (w, x, y, z)，单位四元数
    w, x, y, z = q
    return np.array([
        [1 - 2*(y*y + z*z), 2*(x*y - w*z),     2*(x*z + w*y)],
        [2*(x*y + w*z),     1 - 2*(x*x + z*z), 2*(y*z - w*x)],
        [2*(x*z - w*y),     2*(y*z + w*x),     1 - 2*(x*x + y*y)],
    ])

def rot_to_quat(R):
    # Shepperd 法：先看 trace，再按对角最大分量分支以避免 0 除
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = 2.0 * np.sqrt(1.0 + tr)        # s = 4w
        w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s
        y = (R[0, 2] - R[2, 0]) / s
        z = (R[1, 0] - R[0, 1]) / s
    else:
        i = np.argmax(np.diag(R))          # 选最大对角分量分支
        j, k = (i + 1) % 3, (i + 2) % 3
        s = 2.0 * np.sqrt(1.0 + R[i, i] - R[j, j] - R[k, k])
        q = [0.0] * 4
        q[0] = (R[k, j] - R[j, k]) / s     # w
        q[i + 1] = 0.25 * s
        q[j + 1] = (R[j, i] + R[i, j]) / s
        q[k + 1] = (R[k, i] + R[i, k]) / s
        w, x, y, z = q
    q = np.array([w, x, y, z])
    return q / np.linalg.norm(q)           # 浮点漂移后归一化
```

**易错**：(x,y,z,w) vs (w,x,y,z) 顺序弄反；R → q 不分支 trace 接近 -1 时 sqrt 内值 → 0 数值爆炸；忘记 q 与 -q 双覆盖（插值 / loss 要 disambiguate）。

</details>

<span id="ch07"></span>

<details class="qa qa-handcoding" id="h07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>✍ H07</b> · 手撕数值 IK（Jacobian 伪逆 / DLS）</summary>

**考察点**：循环 残差→Jacobian→Δq→更新；伪逆奇异处发散；DLS 加阻尼防爆炸；步长 clamp。

**实现**：

```python
import numpy as np

def ik_dls(fk, jac, q0, x_target, lam=0.05, alpha=0.5,
           tol=1e-4, max_iter=200, dq_max=0.2):
    # 示例仅处理可直接相减的欧氏任务量，如末端位置；含姿态时应使用与雅可比表达坐标一致的旋转误差；jac(q) → 雅可比 (m×n)
    q = q0.copy()
    for _ in range(max_iter):
        e = x_target - fk(q)
        if np.linalg.norm(e) < tol:
            return q, True
        J = jac(q)
        # Damped Least Squares：J⁺_DLS = J'·(J·J' + λ²·I)^{-1}，奇异处仍数值稳
        JJt = J @ J.T
        damp = (lam ** 2) * np.eye(JJt.shape[0])
        dq = J.T @ np.linalg.solve(JJt + damp, e)
        # 步长 clamp 防单步过大震荡 / 跨越奇异
        n = np.linalg.norm(dq)
        if n > dq_max:
            dq *= dq_max / n
        q = q + alpha * dq
    return q, False
```

**易错**：奇异附近用纯伪逆 → 关节速度爆炸；α 过大震荡发散、过小收敛慢；忽略关节限位（重活岗会追问 weighted clamping / null-space）。

</details>

<span id="ch08"></span>

<details class="qa qa-handcoding" id="h08">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>✍ H08</b> · 手撕互补滤波（IMU 姿态估计）</summary>

**考察点**：陀螺仪短期准但漂移、加速度计长期稳但噪声大；互补 = 高/低通组合；yaw 仅 acc + gyro 不可观要靠磁力计。

**实现**：

```python
import numpy as np

class CompFilter:
    def __init__(self, alpha=0.98, dt=0.005):
        # alpha 大 → 更信陀螺（短期）；alpha 小 → 更信加速度（长期）
        self.alpha, self.dt = alpha, dt
        self.roll = 0.0
        self.pitch = 0.0

    def step(self, gyro, acc):
        # gyro = (gx, gy, gz) rad/s；acc = (ax, ay, az) m/s²
        gx, gy, _ = gyro
        ax, ay, az = acc
        # 加速度反算静态 roll / pitch（去重力分量）
        roll_acc = np.arctan2(ay, az)
        pitch_acc = np.arctan2(-ax, np.sqrt(ay * ay + az * az))
        # 此处假设小倾角、水平附近的缓慢运动；一般情况下机体系角速度不等于欧拉角变化率，应在 SO(3) 或四元数上积分
        self.roll = self.alpha * (self.roll + gx * self.dt) + (1 - self.alpha) * roll_acc
        self.pitch = self.alpha * (self.pitch + gy * self.dt) + (1 - self.alpha) * pitch_acc
        return self.roll, self.pitch   # yaw 不可观，需 mag / 视觉补
```

**易错**：α 取反（应陀螺权重大）；单位 deg/s 与 rad/s 混；忘记 yaw 不可观；角度跨 ±π 跳变没 unwrap。

</details>

<span id="ch09"></span>

<details class="qa qa-handcoding" id="h09">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>✍ H09</b> · 手撕齐次变换 / DH 正向运动学</summary>

**考察点**：齐次矩阵 T = [R, p; 0, 1]；DH 4 参数 (a, α, d, θ)；本实现用改进 DH（Craig），与标准 DH（Spong）矩阵形式不同；FK 由 T 连乘。

**实现**：

```python
import numpy as np

def dh_link(a, alpha, d, theta):
    # 改进 DH（Craig）：T_i^{i-1} = Rot_x(α_{i-1})·Trans_x(a_{i-1})·Rot_z(θ_i)·Trans_z(d_i)
    ct, st = np.cos(theta), np.sin(theta)
    ca, sa = np.cos(alpha), np.sin(alpha)
    return np.array([
        [ct,       -st,       0.0,   a],
        [st * ca,  ct * ca,  -sa,   -sa * d],
        [st * sa,  ct * sa,   ca,    ca * d],
        [0.0,      0.0,       0.0,   1.0],
    ])

def fk(dh_params, q):
    # dh_params: [(a, alpha, d, theta_offset), ...]；q: 关节角向量
    T = np.eye(4)
    for (a, alpha, d, theta_off), qi in zip(dh_params, q):
        T = T @ dh_link(a, alpha, d, theta_off + qi)
    # 末端位姿：左上 3×3 为 R，右上 3×1 为 p
    return T   # T[:3,:3] = R_end, T[:3,3] = p_end
```

**易错**：Craig 与 Spong 不可整链混用（前者坐标系固定在近端、Rot_x 先做；后者固定在远端、Rot_z 先做）；连乘顺序应 base → end。

</details>

<span id="ch10"></span>

<details class="qa qa-handcoding" id="h10">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×4</span> <b>✍ H10</b> · 手撕 MPC 的 QP 矩阵构造</summary>

**考察点**：N 步预测视域展开 X = Â·x₀ + B̂·U；二次代价整理为 0.5·U'HU + g'U；不等式约束写成 A·U ≤ b；H 对称化 + 正则。

**实现**：

```python
import numpy as np

def build_mpc_qp(A, B, Q, R, Qf, x0, N, u_min, u_max):
    # x_{k+1} = A x + B u；预测 X = [x_1; ...; x_N] = Ahat·x0 + Bhat·U
    n, m = A.shape[0], B.shape[1]
    Ahat = np.zeros((N * n, n))
    Bhat = np.zeros((N * n, N * m))
    Ai = np.eye(n)
    for i in range(N):
        Ai = A @ Ai                                  # A^{i+1}
        Ahat[i * n:(i + 1) * n] = Ai
        for j in range(i + 1):
            # 第 i 行第 j 列块 = A^{i-j} · B
            Bhat[i * n:(i + 1) * n, j * m:(j + 1) * m] = np.linalg.matrix_power(A, i - j) @ B
    # 堆叠权重：terminal cost 用 Qf，否则 Q
    Qbar = np.kron(np.eye(N), Q); Qbar[-n:, -n:] = Qf
    Rbar = np.kron(np.eye(N), R)
    H = Bhat.T @ Qbar @ Bhat + Rbar
    H = 0.5 * (H + H.T) + 1e-8 * np.eye(H.shape[0])  # 对称化 + 正则保证 PSD
    g = Bhat.T @ Qbar @ Ahat @ x0                    # 线性项依赖初始状态
    # 输入约束 u_min ≤ U ≤ u_max（broadcast 到长度 m 向量后再堆叠 N 次）
    u_lo = np.broadcast_to(u_min, (m,)).ravel()
    u_hi = np.broadcast_to(u_max, (m,)).ravel()
    G = np.vstack([np.eye(N * m), -np.eye(N * m)])
    h = np.hstack([np.tile(u_hi, N), -np.tile(u_lo, N)])
    return H, g, G, h   # 交给 OSQP / quadprog；取 U[:m] 作为本步控制
```

**易错**：H 不强制对称正定数值上不收敛；漏 terminal Qf 短视域不稳定；friction cone 直接二次约束变 SOCP（必须线性化为金字塔）；预测 dt 与控制 dt 不一致。

</details>

---
