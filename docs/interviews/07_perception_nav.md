# 卷七 · 感知、定位与导航

复习三维感知、定位建图和视觉语言导航，理解机器人如何定位和寻找目标。

共 70 道问答，其中 7 道手撕题。

[返回主册](../index.html)

---

## 3D 感知基础

<details class="qa" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q01</b> · 打乱点的顺序，为什么 PointNet 的分类结果不变？它和体素方法有何不同？</summary>

**答**：把一把椅子的点云倒序输入，椅子的形状没有变化，分类结果也应相同。PointNet 让每个点经过同一个多层感知机（MLP），再对每个特征通道取所有点中的最大值。换个顺序，最大值仍然相同。它直接处理点坐标，无须先把空间划成立方格。T-Net 则学习对齐点坐标或中间特征。

**易错**：对输入顺序不敏感，并不保证旋转椅子后结果也相同。最大池化还可能受个别激活很强的异常点影响。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q02</b> · PointNet++ 怎样利用相邻点的几何关系？点云疏密不均时怎么办？</summary>

**答**：PointNet 先处理每个点，再把整片点云汇总，因此很难判断哪些点共同构成桌沿。PointNet++ 先用最远点采样（FPS）选出分布较开的中心点，再收集每个中心附近的点，用一个小型 PointNet 提取局部特征。重复几层，模型就能从桌沿这样的细节逐步看到整张桌子。点稀疏时可以扩大邻域，或联合使用不同尺度的特征。

**易错**：按半径找邻居时，稀疏区域可能只有少数点，密集区域则可能包含多种结构。选半径要同时看点的密度和目标尺寸。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q03</b> · Point Transformer、PointMLP 和 PVCNN 怎样提取点云特征？为什么仍用 PointNet++ 作对照？</summary>

**答**：Point Transformer 用注意力为邻居分配不同权重，让模型学习哪些点更重要。PointMLP 用局部几何归一化和多层感知机提取特征。PVCNN 同时利用逐点特征与体素卷积，兼顾位置细节和邻域计算效率。PointNet++ 的采样、分组和局部聚合步骤明确，容易复现，适合比较新方法究竟改进了哪一环。

**易错**：不同输入点数、采样密度和训练方法都会改变速度与精度。比较网络结构时，要把这些条件对齐。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q04</b> · 单目深度估计：metric depth 和 relative depth 的区别？什么时候必须用 metric？</summary>

**答**：相对深度能比较远近，数值可能还差一个未知尺度，某些模型的逆深度还带有偏移。米制深度则要能回答物体离相机多少米。背景虚化只需分出前后，抓取时若要向前移动指定距离，就需要米制几何。尺度可来自有标定的训练数据、双目或其他传感器，也可用现场参考物估计。换相机后应先验证误差。

**易错**：MiDaS 的相对深度不能直接当米数输入避障器。即使使用米制模型，也要验证它在当前镜头和工作距离内的误差。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q05</b> · Depth Anything v2 vs MiDaS vs ZoeDepth 怎么选？室内 / 室外有差别吗？</summary>

**答**：先看下游需要什么。若只需判断哪个物体更近，可以选 MiDaS 或 Depth Anything V2 的相对深度版本。若要给抓手或规划器提供以米为单位的距离，可考虑 ZoeDepth、Metric3D 或专门做过米制微调的 Depth Anything V2。室内桌面的近距离精度和室外道路的远距离精度，应分别用目标相机的实测数据验证。

**易错**：同一系列的不同权重可能输出不同类型的深度。相对逆深度即使取了倒数，也不会自动变成米数。

</details>

<details class="qa" id="q06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q06</b> · occupancy network 和 2D occupancy grid map 的本质区别？BEV 和 voxel 各自适用什么场景？</summary>

**答**：占用栅格把空间划成格子，记录每格是否被障碍物占据。二维地图常把激光观测随时间累积到地面栅格中，方便规划行走路线。占用网络则是预测占用情况的方法，它既可以预测各体素，也可以回答某个三维位置是否被占据。俯视图便于规划，但若只存一层高度，桌面和桌下的通行空间就难以区分；三维体素能保留这种差别，代价是内存更多。

**易错**：地图表示和估计方法是两个问题。栅格可以存放网络的预测，也可以存放传统传感器融合得到的结果。

</details>

## NeRF / 3DGS 在机器人里

<details class="qa" id="q07">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>Q07</b> · NeRF 和 3D Gaussian Splatting 的核心区别？两者分别适合哪些机器人任务？</summary>

**答**：NeRF 用网络表示场景中的密度和颜色。生成一个像素时，要沿相机视线在多个位置取样并累积颜色。3D Gaussian Splatting（3DGS）把场景表示为带位置、形状、颜色和透明度的高斯，再将它们投影到图像平面。后者便于快速渲染已有地图，也便于局部修改。实际速度还受分辨率、场景规模和具体实现影响。

**易错**：高斯中心是为了还原图像而学习的位置，不一定落在物体的真实表面。抓取或避障还要验证几何误差。

</details>

<details class="qa" id="q08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q08</b> · F3RM（Feature Fields for Robotic Manipulation）是怎么把 CLIP 特征蒸馏到 NeRF 里的？为什么操作场景 view 少是个大问题？</summary>

**答**：F3RM（Shen 等 CoRL 2023）思路：

1. 用 **DINO + CLIP** 对每帧图像抽 patch 级特征
2. NeRF 学一个**额外的特征通道** $f(x)$：把多视角特征提升到 3D 空间
3. 推理时给文本 query（如“红色杯子”），用 CLIP 文本编码器算 cosine similarity 选最相关 3D 区域
4. 用少数示教提取夹爪附近的三维特征模板，在新场景比较候选夹爪位姿与模板的匹配程度，求取可执行位姿。

**为什么 view 少是大问题**：原版 NeRF 需要 ~30 个视角才能 converge；操作任务里相机机位往往**只能从机械臂第三视角扫几个角度**（5-10 view），稀疏视角下 NeRF 会出现漂浮云空洞伪影。F3RM 用 50 view 已经算比较奢侈。

**易错**：F3RM 蒸馏的是 **patch 级**特征，不是 pixel 级。细节上的对象边界仍模糊；后续 GaussianGrasper / LERF-TOGO 都改进了这一点。F3RM 不是 zero-shot，每个新场景**仍需要重训 NeRF**（虽然 patch encoder 是预训练的）。

</details>

<details class="qa" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q09</b> · GaussianGrasper 相对 F3RM 的优势是什么？怎么做 open-vocabulary grasping？</summary>

**答**：GaussianGrasper（Zheng 等 IEEE RA-L 2024，arXiv 2403.09637）三大改进：

1. **用三维高斯表示场景**：可以用光栅化合成视图，同时把语义特征与空间位置关联。速度取决于高斯数量、特征维度、分辨率和硬件。
2. **少视角友好**：原文用 ~10 view RGB-D 就能重建（F3RM 需 50 view）
3. **EFD 蒸馏 + 对比学习**：把 SAM 分割 + CLIP 特征在 GS 上做对比学习蒸馏，特征更精确

**open-vocabulary grasping 流程**：
- 文本 query → CLIP 编码 → 与每个高斯的特征 cos similarity → 阈值得 mask → 该 mask 区域作为抓取候选 region → 经典 GraspNet 或 AnyGrasp 在该 region 生成 6-DoF 抓取

**易错**：GaussianGrasper 仍**每场景重训**，不是 zero-shot 部署。其优势更多在**特征蒸馏 + GS 几何**联合，而不仅是换了 GS 就快。真正实时 zero-shot grasping 还得靠 RGB-D 端到端模型（如 AnyGrasp）。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q10</b> · NeRF / 3DGS 实时性瓶颈在哪？怎样分别衡量建图、渲染和编辑的耗时？</summary>

**答**：NeRF 渲染时要沿视线采样并累积颜色，3DGS 则把可见高斯投影到图像，再排序和混合。渲染只需查询已有场景；建图还要估计参数，在线系统往往只做有限次更新。编辑也要区分移动已有物体和重新拟合受遮挡区域。比较时固定画面分辨率、场景规模和硬件，分别测首张地图耗时、每帧更新耗时和渲染帧率。

**易错**：若目标是 30 Hz，每帧的时间预算约为 33 毫秒。静态地图渲染达到这个速度，不能说明采集、跟踪、更新地图和控制都能在同一预算内完成。



</details>

<details class="qa" id="q11">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q11</b> · 端到端 NeRF / GS-based policy（如 SplatRL / GaussianActor）相比传统 BC + RGB-D 输入有什么收益和代价？</summary>

**答**：用三维场景表示作输入，可以把不同视角观察到的同一物体放到统一坐标系中，也能把目标语义和几何信息一起交给策略。代价是增加了相机位姿估计、重建和地图更新环节。若新物体进入后地图没有及时更新，策略可能仍对旧位置执行抓取。应同时比较任务成功率、准备新场景的时间，以及观测到动作的延迟。

**易错**：不要把GS-based policy等同于GS 重建后查询。前者是**联合学习**，后者是**两阶段**；只有联合学习才有端到端含义。

</details>

## SLAM 与状态估计

<details class="qa" id="q12">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q12</b> · ORB-SLAM3 和 VINS-Fusion 的核心区别？工程上一般怎么选？</summary>

**答**：ORB-SLAM3 用 ORB 特征做匹配，支持多种相机配置、回环和多地图管理。VINS-Fusion 常用光流跟踪图像特征，在滑动窗口中联合优化视觉与惯性约束。选择时先核对相机、IMU 和标定条件，再用本机采集的快速运动、低纹理与回访路线比较跟踪失败、定位误差、恢复能力和资源占用。

**易错**：两者都用 **GPLv3** copyleft 协议。开源但商用闭源产品要谨慎（衍生必须同 GPL）；OpenVINS 的官方仓库也标为 GPL-3.0；对闭源部署应核对实际使用版本和依赖的许可。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q13</b> · VIO 相比纯视觉里程计的优势？IMU 预积分解决了什么核心问题？</summary>

**答**：

**VIO 优势**：
- **绝对尺度**：单目纯视觉**只能恢复相对尺度**（5 倍小或大都对），IMU 给出加速度积分提供米单位真尺度
- **快速运动鲁棒**：相机在快速旋转 / 模糊时跟踪失败，IMU 在毫秒级仍稳定
- **退化恢复**：低纹理 / 黑屋子里相机失效时 IMU 可以撑过
- **频率高**：IMU 100-1000 Hz，能给控制器更频繁的位姿

**IMU 预积分（Forster 2017）**：
- **问题**：每次优化变量（位姿）更新，都要把窗口内全部 IMU 测量重新积分，计算爆炸
- **解决**：用**相对量** $\Delta R, \Delta v, \Delta p$代替绝对积分，把窗口的 IMU 测量预积分到一个**与状态无关**的常量。状态更新时只需对常量做一阶修正，不必重积分

**易错**：预积分是**离散 SO(3) 流形上的积分**，不能直接用欧氏空间公式；常用 Lie group exp/log 处理旋转。预积分**仍受 IMU 零偏 / 噪声**影响，零偏估计是 VIO 收敛关键。

</details>

<details class="qa" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q14</b> · 回环检测的两条主流路线：词袋（BoW）vs 学习型（NetVLAD / EigenPlaces）。优劣势？</summary>

**答**：词袋法先把局部视觉特征归入词典中的视觉词，再按词频检索相似的历史图像。NetVLAD、EigenPlaces 等学习方法把整幅图像编码成向量，比较向量即可找到候选地点。光照和季节变化大时，学习到的特征可能更稳，但仍要在目标路线验证。两类方法找出的都只是候选回环，还应检查局部特征是否满足几何关系。

**易错**：回环**检测**和回环**校正**是两件事。检测告诉你这里来过，校正用 pose graph 优化把累积漂移摊平；BoW 只解决检测。学习型方法可与几何验证（如 RANSAC + PnP）级联，避免 false positive。

</details>

<details class="qa" id="q15">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q15</b> · 因子图优化和滤波（EKF）的区别？因子图为什么适合带回环约束的 SLAM？</summary>

**答**：EKF 按时间递推状态和协方差，算出每次观测的修正后，通常不再回头重算旧观测。因子图把位姿、路标和测量约束分别表示出来，优化时可以重新线性化，也容易加入回环。滑动窗口通过边缘化旧变量限制规模。选型时要看状态维数、图的稀疏性、允许的延迟，以及是否需要修正历史轨迹。

**易错**：EKF 在**算力极小**场景仍在用（小型微控制器）。现代 SLAM 用因子图通常是**滑动窗口优化**，保留最近 N 帧因子老的 marginalize，不是真正全局 BA。GTSAM 的 iSAM2 是增量因子图，复杂度接近 EKF 但精度逼近批 BA。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q16</b> · Bundle Adjustment 在 SLAM 后端的角色？滑动窗口 BA 怎么控制规模？</summary>

**答**：**BA**：以**重投影误差**为代价，联合优化关键帧位姿 $\{T_i\}$ 和路标点 $\{P_j\}$：

$$\min \sum_{i,j} \rho\left( \| u_{ij} - \pi(T_i, P_j) \|^2 \right)$$

求解器：Levenberg-Marquardt + Schur complement 利用稀疏性消除路标点。

**滑动窗口 BA 控制规模**：① 关键帧选择（旋转/平移阈值）；② 窗口大小（最近 10-20 关键帧 + 共视帧，老帧 marginalize）；③ 共视图 covisibility graph（local BA，全局 BA 仅回环触发）。

**易错**：滑动窗口边缘化老变量时**信息矩阵 fill-in**（变稠密），FEJ 主要维护估计一致性，不能消除边缘化填充；填充与变量消元顺序、图结构及近似稀疏化有关。路标点数 >> 位姿数，BA 计算量主要被路标点 dominated，必须 Schur 消元。

</details>

<details class="qa" id="q17">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>Q17</b> · sparse SLAM（ORB-SLAM）和 dense SLAM（KinectFusion / NICE-SLAM）的取舍？</summary>

**答**：稀疏 SLAM 只保存一部分可重复识别的路标点，适合实时定位。稠密 SLAM 尝试恢复更完整的表面，适合检查障碍、重建房间或估计物体几何，通常要付出更多计算与内存。两种地图可以并用，例如高频更新位姿，低频融合深度补全表面。

**易错**：定位误差和地图完整度要分开评价。地图看起来更细，不代表位姿更准确；稀疏路标之间的空白也不代表可以通行。

</details>

## 经典导航栈与地图表征

<details class="qa" id="q18">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q18</b> · A* / Dijkstra / RRT / RRT* 怎么选？哪个能找最优？哪个能高维？</summary>

**答**：

| 算法 | 类型 | 最优性 | 维度 | 适用 |
|---|---|---|---|---|
| **Dijkstra** | 图搜索 | 全局最优 | 低（2D） | 已知静态地图、规模小 |
| **A\*** | 图搜索 + 启发 | 启发可采纳时最优 | 低 | 加速版 Dijkstra |
| **RRT** | 采样 | 概率完备**非**最优 | 高 | 高维状态空间 / 复杂约束 |
| **RRT\*** | 采样 + rewire | **渐近最优** | 高 | RRT 但允许迭代到最优 |

**选择**：2D 平面 / 栅格 → A\*（最常用）；机械臂 7-DoF → RRT-Connect / RRT\*；移动机器人已知地图要最优 → A\*；动态环境 → A\* 全局 + DWA/MPC 局部。

**易错**：A\* 启发函数必须**可采纳**（不高估真实代价）才保证最优。曼哈顿距离对 4-邻接可采纳，8-邻接要用欧氏。RRT 不能保证最优解（可能绕大圈），必须 RRT\* 的 rewire 才能逼近最优。

</details>

<details class="qa" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q19</b> · Nav2 vs ROS1 move_base：behavior tree + lifecycle 解决了什么痛点？</summary>

**答**：在 Nav2 中，路径规划、轨迹跟踪和恢复动作可由不同服务负责。行为树决定这些服务怎样组合，例如局部通道暂时被挡住时先等待，再重新规划。生命周期节点规定何时配置、启用和关闭服务，便于检查启动顺序与故障恢复。ROS 1 的 move_base 也有插件机制，不能把插件本身当成 Nav2 才有的功能。

**易错**：排查 Nav2 故障时，要分别检查行为树当前节点、各服务的生命周期状态和插件配置。导航停下后，先找最早失败的一环。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q20</b> · 全局规划 vs 局部规划（DWA / TEB）：分工和接口是什么？</summary>

**答**：

| | **全局 Planner** | **局部 Controller** |
|---|---|---|
| 目的 | 起点到终点长程最优路径 | 沿全局路径短程避障 |
| 输入 | 全局 costmap | 局部 costmap（实时传感器） |
| 输出 | path 路径点 | cmd_vel ($v, \omega$) |
| 算法 | A* / Dijkstra / NavFn / Smac | DWA / TEB / MPC / Pure Pursuit |
| 频率 | 1-5 Hz | 10-30 Hz |

**接口**：全局发 `Path`，局部订阅 path + odom + scan 输出 `Twist`。两者解耦可独立替换。

**DWA vs TEB**：DWA 速度空间采样 + 评分（路径偏离、目标距离、速度），评估可达速度对应的一段短时轨迹，并下发当前速度；TEB 轨迹建成弹性带 + 时间维度优化整段，能处理倒车 / 复杂动态约束，但慢。

**易错**：局部受阻时先判断障碍是临时出现还是已经堵死通道。前者可等待或局部绕行，后者可由导航任务管理器触发全局重规划。

</details>

<details class="qa" id="q21">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q21</b> · 占用栅格地图：log-odds 更新、未知/空闲/占用三态怎么编码？</summary>

**答**：栅格地图本质：每个 cell 维护占用概率 $p \in [0,1]$，0 空闲 / 1 占用 / 0.5 未知。

**为什么用 log-odds**：直接用 $p$ 更新数值不稳（接近 0/1 时溢出）；log-odds $l = \log \frac{p}{1-p}$ 无界，更新变加法 $l_t = l_{t-1} + l_\text{sensor}$。

**典型实现**：三个常量 $l_\text{free} = -0.4$、$l_\text{occ} = +0.85$、$l_0 = 0$；ray casting 从机器人到激光击中点，沿途 cell 减 $|l_\text{free}|$，击中点加 $l_\text{occ}$；加 clamp 防饱和。

**三态查询**：$p < 0.3$ free / $p > 0.7$ occupied / 否则 unknown。

**易错**：cell 独立假设其实不成立（邻居相关），但工程够用。激光 ray casting $O(L)$/ray，LiDAR 一帧 1000+ 线量大，gmapping / Cartographer 用 Bresenham 加速。

</details>

<details class="qa" id="q22">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q22</b> · 拓扑地图 vs 度量地图 vs 语义地图 各自适用于什么任务？</summary>

**答**：

| | **度量地图** | **拓扑地图** | **语义地图** |
|---|---|---|---|
| 表征 | 占用栅格 / 点云 / mesh | 节点（场所）+ 边（连通） | 度量 + 物体类别 / 关系 |
| 精度 | 厘米级 | 房间级 | 厘米 + 类别 |
| 内存 | 大 | 极小 | 中-大 |
| 适合查询 | 距离墙 0.5 m | 客厅到厨房怎么走 | 找冰箱 |
| 代表 | gmapping / Cartographer | 老式 NavGraph、Hyam | VLMaps / ConceptFusion / SemExp 语义图 |

**实务组合**：
- 长程 VLN / ObjectNav → **语义图**（VLMaps）+ 度量底图（占用栅格）
- 多楼层导航 → **拓扑图**（楼层节点）+ 每层度量图
- 局部避障 → 纯度量栅格

**易错**：语义地图不等于在度量图上贴标签。更现代的做法是**特征场**（VLMaps / ConceptFusion）：每个体素存 CLIP / SigLIP 特征向量，查询时用文本编码做 cos similarity，**零样本**支持任意类别。

</details>

## VLN 视觉语言导航

<details class="qa" id="q23">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q23</b> · R2R / RxR / REVERIE / SOON 这几个 VLN 数据集的差别？指令复杂度和任务定义</summary>

**答**：R2R 给出逐步路线指令，要求机器人到达目的地。RxR 提供多语言指令，并把描述与沿途位置关联起来，适合检验机器人是否按指令走过相应路径。REVERIE 和 SOON 更强调寻找目标物体：机器人既要导航，还要利用目标描述完成指认。比较成绩前，应核对成功是否只要求到达，还是还要求找对具体物体。

**易错**：REVERIE 是**找物体 + 指认**，最后必须输出 **bbox ID**，是指代消解 + 导航联合任务，不要等同于 ObjectNav 的接近物体。

</details>

<details class="qa" id="q24">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q24</b> · VLN-CE 相比离散 VLN 的核心区别？waypoint predictor 解决了什么问题？</summary>

**答**：原版 R2R 在预建连通图上移动，选择相邻节点即可到达下一个观察点。VLN-CE 中机器人在连续空间里行走，即使接口只有前进、转向和停止，也要实际绕开障碍。航点预测器先根据当前观测提出若干可能走到的位置，语言策略选出合适航点，再由局部控制器负责走过去。

**易错**：连续环境描述的是状态空间。动作仍可以是固定距离的前进和固定角度的转向。比较成功率时应写清环境和动作接口。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q25</b> · VLN-BERT / HAMT / DUET 的演进路线？history memory / panorama / cross-modal attention</summary>

**答**：VLN-BERT 用递归状态概括走过的路，并结合当前全景和指令选动作。HAMT 把沿途全景和动作编码成一段可查询的历史。DUET 进一步建立不断更新的拓扑图，把已访问地点之间的联系与当前视野中的局部细节结合起来。三者的差别在于机器人以什么方式记住过去，以及能否显式回到某个地点。

**易错**：DUET topology graph **在线构建**。agent 走过自动加，不需要先验地图。HAMT history token 不是无限增长。窗口 K 是超参，过长 token 数太多。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q26</b> · NaVid 怎么做到无地图、无深度、无里程计也能做 VLN-CE？</summary>

**答**：NaVid 用视频 VLM 将单目 RGB 历史与语言指令映射为导航动作，不显式输入深度、里程计或地图。作者架构以 Vicuna-7B 为语言主干：历史帧压缩为每帧 4 个 token，当前帧保留 64 个 token，以兼顾长历史与当前细节。其导航训练集规模按 samples 统计，不能写成相同数量的独立完整轨迹。

**易错**：不显式使用地图不等于没有空间表征，也不等于 zero-shot；任务、训练数据和评测划分必须说明，不能混用导航样本数与 trajectory 数。

**参考资料**：[NaVid 作者项目页](https://pku-epic.github.io/NaVid/)。

</details>

<details class="qa" id="q27">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q27</b> · Uni-NaVid 怎么统一 VLN / ObjectNav / EQA / 人物跟随四类任务？token merging 起什么作用？</summary>

**答**：Uni-NaVid（Zhang RSS 2025，arXiv 2412.06224）三大设计：

1. **统一任务模板**：四类任务都改写为指令 + 视频流 → 文本动作。VLN（自然语言指令）/ ObjectNav（`find a chair`）/ EQA（`Q: where is the bed?`）/ Tracking（`follow the person in red`）
2. **3.6M 多任务联合训练**：4 类任务轨迹混合微调
3. **在线 token merging**：类似 ToMe 逐帧合并相似 token，把单帧 4 token 压到全程 < 100 token

**token merging 作用**：推理加速（单 A100 5 Hz）+ 长程记忆（100+ 帧不爆显存）+ 隐式去冗余（相似帧合并 = 自动 keyframe）。

**易错**：Uni-NaVid 是 **NaVid 统一升级版**。四个任务都跑赢专门 baseline 但通常不及最强专家。task synergy 中等收益（+2-5pt）不是涌现。

</details>

<details class="qa" id="q28">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q28</b> · NaVILA 的两级框架：VLM 出 mid-level action + RL low-level locomotion，分层为什么必要？</summary>

**答**：NaVILA 让高层视觉语言模型根据指令和图像给出中层命令，例如向右转或向前走一段。底层运动策略结合地形和本体反馈来跟踪命令，负责落足和平衡。这样，高层可以按较慢的语义决策节奏运行，底层仍及时响应身体运动。比较两层时要说清命令单位、执行状态和失败反馈。

**易错**：在导航基准上预测出正确方向，并不能保证腿足机器人走得过去。部署时还要检查地形可通行性和底层实际执行结果。

</details>

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q29</b> · VLN 评估指标 SR / SPL / nDTW 各自衡量什么？SR 高但 SPL 低说明什么？</summary>

**答**：

- **SR（Success Rate）**：最终停止时距目标 < 3 m（R2R 阈值）的轨迹占比。**只关心是否到达**
- **SPL（Success weighted by Path Length）**：$\mathrm{SPL}=\frac1N\sum_{i=1}^N S_i\,\ell_i^*/\max(\ell_i^*,p_i)$，其中 $S_i$ 是第 $i$ 回合的成功标记，$p_i$ 是实际路径长。**惩罚绕路**。agent 走的越远 SPL 越低
- **nDTW（normalized Dynamic Time Warping）**：把 agent 轨迹和参考轨迹做 DTW 对齐，归一化到 $[0, 1]$。**衡量轨迹形状是否贴近参考**。更适合 RxR 这种按指令走任务
- **NE（Navigation Error）**：终点距目标的距离，越小越好
- **OSR（Oracle SR）**：路径中**任一点**离目标 < 3 m 就算成功。衡量轨迹是否曾经进入成功距离；是否看到目标要另看视野和遮挡

**SR 高 SPL 低意味着**：到达目标但**绕了一大圈**。典型如随机探索 + 偶然撞上。reward 设计偏向 SR 时（如 IL）会出现此情况；reward 加入路径长度惩罚后 SPL 提升。

**易错**：R2R 的成功阈值 3 m 是**任务约定**，不是物理意义。agent 可能看到了目标但没靠近也算失败。SR 是 SPL 的上界，两者可以相等（$\text{SPL} \le \text{SR}$），看到 SPL > SR 就是 bug。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q30</b> · low-level action space vs high-level action space 在 VLN 里的取舍？</summary>

**答**：

| | **low-level**（VLN-CE 默认） | **high-level**（waypoint） |
|---|---|---|
| 动作 | 前进 0.25 m / 转 15° / 停 | 选 N 个候选 waypoint 之一 |
| 决策频率 | 每米 ~4 步 | 每路口 1 步 |
| 序列长度 | 长（30-100 步） | 短（5-15 步） |
| 真机迁移 | 接近真实控制 | 需 PointNav controller 落地 |
| 长程规划 | 容易迷路（短视） | 容易（macro 决策） |

**实务**：学术 R2R 离散 benchmark → high-level；VLN-CE / 真机 → 多数论文用 **waypoint predictor 折中**（high-level 决策 + low-level 跟踪）；端到端 VLM（NaVid / VLN-R1）→ 直接 low-level，靠大模型容量克服短视。

**易错**：high-level action ≠ 真机可部署。你仍需 PointNav 控制器把去那个 waypoint落到 cmd_vel。真正的 sim2real gap 在 PointNav，不在 VLN 上层决策。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q31</b> · VLN-R1：RFT（reinforcement fine-tuning）解决了 SFT 的什么短板？</summary>

**答**：VLN-R1（Qi 等 2025，arXiv 2506.17221）针对 SFT 核心问题：**仅模仿专家无法处理 OOD**，没见过的环境就崩。

SFT 用标注动作序列做监督。RFT 用 GRPO 按各步预测是否命中专家动作给奖励，并按预测步数衰减，近期动作权重更高。论文 v1 表1中，7B 模型在 R2R-CE Val-Unseen 的成功率从 24.9% 升至 30.2%。

**易错**：使用任务成功等环境反馈属于强化学习微调。若要称作 RLHF，还需交代人类偏好如何进入训练。



</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q32</b> · panorama 全景输入 vs 单目 RGB 输入：哪种更接近真实部署？SmartWay / Fast-SmartWay 怎么取舍？</summary>

**答**：全景输入能一次观察多个方向，便于提出航点，但需要相应的设备、标定和处理预算。单个前向相机成本较低，机器人可能需要转身或利用历史图像才能找全线索。SmartWay 与 Fast-SmartWay 的比较应注明前向图像数量和是否使用深度。减少全景输入不等于系统只看一张单目 RGB 图。

**易错**：单目 ≠ 无空间感，agent 可转身获等效信息，只是多几步。真正取舍在训练时是否给 panorama，给了再单目蒸馏比直接单目训练好。

</details>

## 零样本 ObjectNav

<details class="qa" id="q33">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q33</b> · ObjectNav 任务定义？success / SPL 在 HM3D-Sem / MP3D 上的标准评测设定</summary>

**答**：

**任务**：给定一个**类别名**（如 `chair` / `bed` / `tv`），agent 从随机起点开始探索房屋，最终停在目标类物体附近视野内。

**成功条件**（Habitat ObjectNav Challenge 标准）：
- 停止时距任意目标类物体实例 < 1 m
- 按 Habitat 2022 协议，原地转身或改变俯仰后能看到目标即可，不要求 STOP 时正看着它
- 不超过 500 步

**指标**：
- **Success**：满足上述三条件
- **SPL**：成功率 × 最短路径占比
- **SoftSPL**：用到目标的距离相对于起点减少的比例作为软成功分数，再按路径效率加权

**数据集**：
- **HM3D-Sem**（Yadav 2022，1000+ 真实扫描场景）：当前 Challenge 主数据集
- **MP3D**：90 场景，更老
- **Gibson**：早期室内数据集

**易错**：ObjectNav 的目标是**类别**而不是具体实例。房间里有 3 把椅子都行，只要走到任意一把视野内。这与 InstanceNav（找特定实例）和 ImageNav（找特定图像目标）不同。

</details>

<details class="qa" id="q34">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q34</b> · SemExp 怎样根据语义地图选择探索方向？</summary>

**答**：SemExp 先把图像中的物体识别结果结合深度投影到地图上。找椅子时，策略可根据已见家具和房间布局，在尚未探索的区域中选出更值得前往的方向。局部规划器再根据障碍分布走向选定目标。这样，误检、探索方向错误和局部规划失败可以分开排查。

**易错**：SemExp 使用的 Mask R-CNN 只能检测训练时定义的类别。如果目标不在这个类别表里，就不能指望检测器直接认出它。与开放类别方法比较时，要说明训练阶段见过哪些目标。

</details>

<details class="qa" id="q35">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q35</b> · ZSON 怎么实现 zero-shot？image-goal pretraining + text/image goal embedding 共享</summary>

**答**：ZSON 先用目标图像训练导航策略，例如让机器人走到拍摄某张照片的位置。训练时目标图由 CLIP 图像编码器表示。做类别导航时，改用 CLIP 文本编码器表示椅子等目标词，将其送进同一策略。图像和文本的表征已经对齐，因此可以尝试迁移到目标类别任务，而无需为这个任务重新微调。

**易错**：零样本指目标任务没有额外训练。视觉语言模型和图像目标导航策略都经过训练，不能把整个系统算作从未学习过。

</details>

<details class="qa" id="q36">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q36</b> · L3MVN：LLM 怎么参与 frontier 选择？相比 SemExp 的核心收益？</summary>

**答**：L3MVN（Yu IROS 2023）思路：**用 LLM 作 frontier 选择的语义打分器**。

**做法**：① 维护 semantic map；② 在边界 cell 提取 frontier 候选；③ 对每个 frontier 拼接 prompt：`"I want to find {goal}. Around frontier-i, I see {nearby_objects}. Score 0-10."`；④ LLM 输出分数选最高分作 long-term goal。

**相比 SemExp 收益**：零样本类别支持（LLM 知道 toaster 在 kitchen 常识）；解释性强（每步有 LLM 解释）；数据效率（不需要海量 ObjectNav 训练轨迹）。

**评估**：应在同一场景划分与传感器设置下比较成功率，并说明目标检测和可通行地图各自造成了哪些失败。

**易错**：L3MVN 仍需**闭集语义分割**（COCO/LVIS）填 semantic map，只是 LLM 替代 goal policy，不是端到端零样本。完全开放词汇要等 VLFM/OpenFMNav。LLM 推理延迟（每步调一次）也是工程瓶颈。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q37</b> · VLFM 的 value map 是什么？怎么把 BLIP-2 cos similarity 灌到 frontier 选择？</summary>

**答**：VLFM（Yokoyama ICRA 2024，arXiv 2312.03275）三步：

1. **occupancy map**：深度反投影 → 2D 占用栅格 + frontier
2. **value map**：每帧 RGB 用 BLIP-2 算 `"a photo of {goal}"` cos similarity → 投到对应 BEV cell（前向 cone 内），多帧累积取 max
3. **frontier 选择**：选 value map 最大的 frontier 作 long-term goal，作者实现以预训练 PointNav 策略向所选前沿导航

**核心创新**：把 VLM 图文 similarity 当**密集的目标存在性 prior**，不是闭集类别，而是任意 prompt。可以用新的文本目标查询已观察区域；零样本是相对目标导航任务而言，系统仍会使用预训练模型。

**评估**：检查价值图是否把探索引向相关房间，再区分目标没被看到、检测器漏检和接近后停止失败。

**易错**：prompt 工程敏感，`"a photo of {goal}"` 比裸 `"{goal}"` 显著更好。value map 投影是前向 cone，假设目标在视野中央方向，侧向目标会丢。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q38</b> · OpenFMNav 相比 VLFM 的优势？open-set 怎么做？</summary>

**答**：OpenFMNav（Kuang NAACL 2024）针对 VLFM 两问题：① BLIP-2 query 粗粒度（全图 cos sim）不精确；② 自由形式指令（“找绿色马克杯”）效果差。

**改造**：① **PNP**（Prompt-based Navigation Planner）：LLM 解析指令拆出关键物体 + 属性；② **Open-Set Detector**：GLIP / Grounding DINO 替代 BLIP-2 cos sim 给 bbox；③ **VSSM**（Versatile Semantic Score Map）：聚合 open-set 检测分数到地图，支持 PNP 引导下的目标 / 中间物体打分。

**核心区别**：VLFM 用图文匹配为探索方向赋值；开放词汇目标检测还可给出候选物体的位置。比较前要对齐目标描述、成功判据与测试划分。

**易错**：OpenFMNav 调用链长（LLM + Grounding DINO + LLM scoring）单步 1-3 s；VLFM BLIP-2 单步 300-500 ms 更接近实时。工程上 VLFM 仍是首选 baseline。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q39</b> · CoW 怎样结合预训练视觉模型和前沿探索？它在零样本导航中有什么优势？</summary>

**答**：CoW 把两个问题分开。还没发现目标时，探索算法选择已知区域和未知区域的边界。看到疑似目标后，用预训练视觉语言模型把类别词与图像区域匹配，再根据深度定位。它可作为无需目标任务训练的对照，用来检查更复杂的导航策略究竟改进了搜索还是识别。

**易错**：零样本指没有专门用该导航任务的数据更新模型，不等于视觉编码器从未见过目标类别。

</details>

<details class="qa" id="q40">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q40</b> · Frontier + LLM 评分 vs 端到端 RL：哪种更适合零样本泛化？训练-推理代价对比</summary>

**答**：按前沿探索的方法先找出地图上已知与未知区域的交界，再结合图像和目标词给候选位置打分。即使没有目标任务的示教，也能借助预训练特征选择探索方向。端到端强化学习则利用交互回报学习动作，效果取决于训练环境和目标表示；采用开放词汇表示的策略也可能迁移到新类别。比较时要核对目标类别是否见过、传感器是否相同，并实测每段路径的成功率、耗时和额外模型调用成本。

**易错**：零样本要明确未见的是类别、环境还是任务。规划式和强化学习策略都要在同一划分、同一传感器配置下比较。

</details>

<details class="qa" id="q41">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q41</b> · PIRLNav 为什么先用示范训练，再用强化学习微调？</summary>

**答**：PIRLNav（Ramrakhya CVPR 2023）针对纯 RL 在 ObjectNav 上不收敛。**reward 稀疏**（只在终点给）+ 探索空间大。

**两阶段**：① **IL warm-up**：在 70k 人类演示上 behavior cloning，先学基础行走 + 看到物体停下；② **RL fine-tune**：PPO 在 IL 检查点继续 1B steps，reward = 成功 + 接近 + 探索。

**为什么必须两阶段**：纯 IL 模仿专家但 OOD 崩；纯 RL reward 太稀疏（500 步 episode 通常 0 reward）；IL 提供可执行 baseline，RL 扩张优化效率。

**评估**：闭集导航可以针对已知目标类别学习表示。报告成功率时列出目标类别、场景划分和训练交互预算。

**易错**：PIRLNav 在训练中见过目标类别。与 VLFM 等零样本方法比较成功率时，要说明两者在训练阶段可以利用哪些信息。

</details>

<details class="qa" id="q42">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q42</b> · 零样本物体导航从仿真转到真实机器人，容易在哪些环节失效？</summary>

**答**：先找出第一次偏离预期的环节。目标检测错，检查相机视角、光照与物体遮挡；目标认对但在地图上位置错，检查深度、外参和位姿漂移；方向选对却到不了，检查局部规划、打滑、动态障碍与控制延迟。用同一段真机录制数据分别回放各模块，再用少量闭环试验验证修复，避免把所有误差都归给视觉模型。

**易错**：即使策略没有用目标场景的数据训练，视觉模型仍受预训练数据影响。机器人相机的视角、光照和画质都可能与网上的图片不同。

</details>

## Embodied VLM

<details class="qa" id="q43">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>Q43</b> · CLIP 和 SigLIP 在 embodied 里的角色？为什么 SigLIP 在小 batch 下更好？</summary>

**答**：CLIP 比较一批图像和文字的相似度，让匹配的图文对在同批候选中得分更高。SigLIP 把每一对图文作为独立的匹配判断，不需要对整批候选统一做 softmax。这样对大批量归一化的依赖较小。在机器人中，两者都可用于按文字检索目标。部署速度应看所选编码器与输入分辨率，不能由训练损失直接推断。

**易错**：SigLIP **不是 CLIP 升级版**。大 batch 充足时 CLIP 仍持平；embodied 圈用 CLIP 多是因生态成熟，不是 SigLIP 更弱。

</details>

<details class="qa" id="q44">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q44</b> · Grounding DINO 是怎么做开放词汇检测的？vs OWL-ViT 区别？</summary>

**答**：两者都根据文本描述在图中寻找物体框。Grounding DINO 在多个阶段交换图像与文本信息，利用描述引导检测。OWL-ViT 先编码图像和文字，再用区域特征与文本的相似度为候选框打分。选型时可用相同的一批目标，比较是否框对物体、是否认对属性，以及在目标设备上的延迟。

**易错**：开放词汇检测 ≠ zero-shot 分类。前者要 bbox。Grounding DINO 也不是任意 prompt 都行，长 phrase / 抽象概念（舒适的椅子）效果差。

</details>

<details class="qa" id="q45">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q45</b> · SAM 2 相比 SAM v1 的核心进步？视频 / 流式怎么做？</summary>

**答**：

**SAM v1**（Kirillov Meta 2023）：单图像分割，prompt（点/框/mask）→ mask；1B+ mask 训练。

**SAM 2**（Ravi Meta 2024，SA-V 数据集 5 万视频 + 60 万 masklets）加 **memory bank + streaming attention**：
- 前帧 mask + features 入 memory，下一帧 decoder 通过 cross-attention 访问 → **时序一致**
- 首帧给出提示后，可将已有目标传播到后续帧。为评估部署速度，应分别测首帧初始化时间和逐帧更新时间。

**embodied 应用**：物体跟踪（teleop / VLN 长程记忆）、地面分割（locomotion controller 输入）。

**易错**：SAM 2 仍**需要 prompt**，不主动检测。要 open-vocab 自动分割得配 Grounding DINO（Grounded-SAM 2 组合）。memory bank 是隐式特征 cache，不是显式物体级 ID，多个相似物体易 mask 混淆。

</details>

<details class="qa" id="q46">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q46</b> · VLMaps 是怎么构建的？landmark indexing 怎么做？</summary>

**答**：VLMaps（Huang ICRA 2023）核心：**把 LSeg/CLIP 的 pixel-level 特征反投影到 BEV 体素地图**。

**构建步骤**：
1. agent 走过环境采 RGB-D
2. 每帧 RGB 过 **LSeg**（CLIP 像素级版本）得 pixel-level 特征图
3. depth + camera pose 反投影 3D → 压到 BEV grid
4. 多帧累积：同一 cell 多帧特征加权平均（按视角置信度）

**landmark indexing**：给文本 query（“go to the sofa”），CLIP 文本编码 → BEV map 每个 cell 算 cos similarity → top-K cell 作 landmark，规划器走到 max 处。

**强项**：零样本开放词汇 + 空间结构化（BEV 可直接规划） + 跨任务通用（landmark / region / spatial relation 都能查）。

**易错**：VLMaps 特征聚合是**简单平均**，不分前/背景。天花板地板会污染同一 cell；ConceptFusion / OpenScene 用 mask-aware 聚合改进。LSeg 训练数据小，long-tail 物体仍弱。

</details>

<details class="qa" id="q47">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q47</b> · ConceptFusion：open-set 3D map 怎么把多模态特征融合进去？</summary>

**答**：ConceptFusion（Jatavallabhula RSS 2023）思路：**多基础模型（CLIP / DINO / AudioCLIP）特征统一融合到 3D map**。

**做法**：走环境采 RGB-D → 每帧用 Mask2Former 分割，每个 instance 用 CLIP 抽特征 + 全图 CLIP global feature → pixel 特征 = global + per-mask 加权（防背景污染）→ 反投影 3D 体素，多帧累积。

**multimodal 查询**：text / image / audio / 3D click 全部映射到同一特征空间做 cos similarity。

**对比 VLMaps**：VLMaps BEV 2.5D，只 CLIP 文本；ConceptFusion 完整 3D + 多模态查询 + mask-aware 聚合。

**易错**：ConceptFusion **离线建图**。非实时增量，建图后查询很快但建图本身需要走全场景。multimodal 主要是**查询模态多样**，存储仍是 CLIP 特征；audio query 先转 CLIP-aligned vector 再查。

</details>

<details class="qa" id="q48">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q48</b> · Grounded-SAM (DINO + SAM) 在 embodied pipeline 里典型用法？</summary>

**答**：**Grounded-SAM**（IDEA 2023）= Grounding DINO 给 bbox + SAM 给 mask 的级联：

```
RGB → Grounding DINO("the red cup") → bbox →
SAM (prompt=bbox) → pixel-precise mask
```

**embodied 典型用法**：
1. **抓取目标定位**：text → mask → 在掩码内提取目标点云，再结合表面几何、夹爪可达性和碰撞约束筛选抓取姿态
2. **导航语义地图**：每帧 detect + segment → 投影到 BEV semantic map
3. **遥操作辅助**：人指 拿那个杯子，自动框选 + 提示
4. **数据标注**：teleop 数据后处理时自动给物体 mask

**vs Grounded-SAM 2**：SAM v1 → SAM 2 升级后视频流式 mask 跟踪，对**连续操作 / VLN**更友好。

**易错**：Grounding DINO 的候选框限制 SAM 后续分割的目标范围。应分别检查漏检、框定位误差与掩码边界误差，并在目标设备测端到端延迟。

</details>

<details class="qa" id="q49">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q49</b> · VLM 在 zero-shot nav 里的幻觉问题怎么处理？常见缓解策略</summary>

**答**：先区分目标误检与属性匹配错误。例如要求找绿色马克杯时，绿色背包即使颜色正确也不能算命中。对候选目标从不同视角复查，并核对深度、尺寸和类别；证据不足时继续探索。相似度阈值应在目标环境的独立样本上选择，同时记录误报和漏报。由同一模型再次回答同一个问题，仍可能重复原来的判断。

**易错**：幻觉**不能完全消除**，VLM 内在限制；只能降低概率到可接受水平。调试时优先看 false positive（看到不存在的目标）而非 false negative，因 FP 直接导致任务失败。

</details>

<details class="qa" id="q50">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q50</b> · VLM 推理延迟 vs 准确率 trade-off：cloud-edge 协同 / cache / batched query 怎么取舍？</summary>

**答**：先测端到端延迟，分清时间花在相机、网络、排队还是模型上。网络不稳时，可让端侧持续避障，把低频语义查询交给云端。场景和指令未变时复用结果，并记录时间与位姿；物体移动后应使缓存失效。多路查询可设置最长等批时间。选小模型、跳帧或分级调用时，要用同一组任务比较任务成功率与尾延迟。

**易错**：扩大视觉语言模型未必解决系统瓶颈。应分别测相机采集、网络往返、模型计算与控制执行所花的时间。

</details>

<details class="qa" id="q51">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q51</b> · prompt 工程在 zero-shot nav 中的重要性？chain-of-thought 真的有用吗？</summary>

**答**：先固定视觉输入、目标和测试初态，只改变提示词。比较只给类别名、补充外观描述和加入房间线索时的目标误检、成功率与耗时。要求模型列出路线依据可能有助于发现指令歧义，但更长的回答会增加等待，而且说得合理也可能选错路。最终应检查机器人走到了哪里、是否完成了指令。

**易错**：更长的解释会占用计算时间，也可能掩盖错误的空间判断。用相同硬件和初态比较任务成功率与端到端延迟。

</details>

<details class="qa" id="q52">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q52</b> · open-vocabulary 检测 vs 闭集检测在导航里：什么时候必须开放词汇？</summary>

**答**：仓库只需识别一组固定货箱时，闭集检测器容易针对这些类别收集数据并调优。若用户会临时提出训练类别表以外的名称或描述，就需要评估开放词汇检测，或其他能利用文本检索目标的方法。应分别测试已知类别、新类别与属性组合的召回率和误报率，再决定是替换检测器，还是只在遇到新目标时调用它。

**易错**：开放词汇**不等于无所不知**。Grounding DINO 在 long tail / 抽象概念上仍弱。开放词汇 → 解决一切是误区；闭集 + 大量训练在已知任务上仍最强。

</details>

## 端到端 VLN-VLA 与前沿判断

<details class="qa" id="q53">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q53</b> · Habitat vs AI2-THOR vs iGibson 三大仿真器的区别？为什么 ObjectNav 主流用 Habitat？</summary>

**答**：Habitat 常与真实室内扫描场景及标准导航任务搭配，便于在大量不同起点上训练和评测。AI2-THOR 提供可交互的室内资产，适合研究寻找、开合与整理等组合任务。iGibson 将室内环境与物理交互结合，适合研究移动和操作。选平台要先看任务需要哪类接触、场景和标注，再测实际吞吐。

**易错**：Habitat 3 支持人形角色和物理交互。比较平台时说明所需任务、交互对象、传感器和具体版本。

</details>

<details class="qa" id="q54">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q54</b> · VLN 在真实机器人 vs 仿真的最大 gap 在哪？哪些 trick 能拉近？</summary>

**答**：主要差距包括图像和深度成像、动态场景、定位与控制误差、通信延迟，以及真实语言指令的分布。先对齐动作接口、坐标系、相机预处理、成功定义和评测时限，再分模块回放定位问题；可用有针对性的随机化、真实数据适配、闭环反馈和失败恢复验证改进。报告成功率、路径效率及失败类别。

**易错**：不能通过放宽成功距离、延长时限或挑选场景后，直接宣称原指标提升；协议变更必须单列，不能与原结果作同口径比较。

**参考资料**：[具身导航评测建议](https://arxiv.org/abs/1807.06757)、[NaVid 作者页](https://pku-epic.github.io/NaVid/)。

</details>

<details class="qa" id="q55">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q55</b> · 怎样判断 VLM 直接做导航策略的可行性？应与任务规划和机器人操作怎样区分？</summary>

**答**：可行性要按具体系统的输入输出、地图依赖、训练数据和动作空间讨论。例如 NaVid 从视频与指令预测导航动作；RoboFlamingo 的原工作研究语言条件操作、主要使用 CALVIN，不能据此称其为端到端 VLN。判断真机价值还需测延迟、反馈频率、失败恢复、未见场景与底层接口，而非只比较单一成功率。

**易错**：VLM 作为任务规划器、直接动作策略、经典控制器的条件输入，是不同架构；端到端本身不证明更强，也不能给出无统计依据的行业占比。

**参考资料**：[NaVid 作者页](https://pku-epic.github.io/NaVid/)、[RoboFlamingo ICLR 论文](https://proceedings.iclr.cc/paper_files/paper/2024/hash/71639c317fb0bf398835627b4418693e-Abstract-Conference.html)。

</details>

<details class="qa" id="q56">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q56</b> · VLFM vs OpenFMNav 选哪个作 zero-shot baseline？</summary>

**答**：研究按类别寻找物体时，可用 VLFM 检验视觉语言模型引导前沿探索的效果。研究带属性或多个对象的自由指令时，可考虑 OpenFMNav 的指令解析和开放词汇检测。复现前核对任务定义、传感器、目标集合、场景划分和停机判据；若输入与任务协议不同，应分别报告结果。两种方法的实际延迟都要在目标硬件上测。

**易错**：不要在文章里写我们的 baseline 是 VLFM然后用 OpenFMNav 设置 evaluate。两者**任务定义和数据 split 都需对齐**才能公平比较。HM3D ObjectNav 与 HM3D-Sem **不是同一个评测**，有些工作混用。



</details>

<details class="qa" id="q57">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>Q57</b> · 怎样有依据地讨论导航的未来方向，并设计验证方案？</summary>

**答**：把观点写成可检验假设：预测模型能否减少长程规划错误，记忆与结果验证能否改善多步任务，多机器人共享信息能否提升覆盖率。每项都说明基线、未见场景、额外算力与通信成本，以及失败时的替代方案。区分已有实验结论、自己的推论和仍待验证的目标，不给没有证据的实现年份。

**易错**：开放题允许判断，不允许把预测当事实；不能由单机或操作论文推出所有导航任务已接近天花板。

**参考资料**：[具身导航评测建议](https://arxiv.org/abs/1807.06757)。

</details>

## 数据筛选与导航排障

<details class="qa" id="q58">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q58</b> · 百万张图里只有少量目标类别，怎样筛出有效且类别均衡的检测训练集？</summary>

**答**：先定义目标类别、场景覆盖和标注标准，留出独立验证集；用已有检测器、视觉语言检索或元数据做粗筛，再人工抽检估计误检与漏检。按类别、场景、难度和重复度分层采样，补充困难负例及稀有类，迭代训练与清洗，并保存筛选规则和版本。

**易错**：模型高分不等于标签正确；只取最高分容易丢掉困难样本，连续帧近重复也不能当成新的数据多样性。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/2848ed4b83034fbaad17f0166c956d2b?sourceSSR=post)；具身智能算法实习岗；原问是检测数据筛选，不是 VLA 示教筛选；原帖创建 2026-07-16，编辑/展示 2026-07-17（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[CLIP 原论文](https://arxiv.org/abs/2103.00020)。

</details>

<details class="qa" id="q59">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q59</b> · Nav2 控制机器人直行却左右摇摆，怎样区分规划问题和底层执行问题？</summary>

**答**：同步查看全局路径、局部控制输出、实际速度、odom 和 TF。若路径或角速度指令先振荡，查局部代价地图、定位跳变、控制器参数及速度／加速度约束；若指令平稳而机器人摆动，查轮速闭环、左右轮尺度、机械间隙和通信时延。逐层回放或替换固定指令定位。

**易错**：加平滑器不是通用修复；不准确或高延迟的里程计、时间戳和 TF 应先校正。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/dc466dc7d2b74b0281f4d852735159cb)；匿名机器人初创企业导航算法岗；原帖创建 2026-08-24（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Nav2 速度平滑器说明](https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/core_servers/configuring_velocity_smoother/)。

</details>

<details class="qa" id="q60">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q60</b> · Nav2 缩小障碍物膨胀区能否帮助通过窄道？怎样评估碰撞风险？</summary>

**答**：膨胀层把障碍物周围的距离转换为代价，让规划器倾向保留安全间隙；半径决定影响范围，代价缩放参数影响随距离的衰减。调参前核对 footprint、地图分辨率、障碍物标记和定位误差，再观察路径与局部控制器评分。保留真实碰撞约束，通过窄道与贴障测试验证。

**易错**：膨胀层的软代价与机器人真实外形不同；为能通过而缩小 footprint 或忽视定位误差可能掩盖碰撞风险。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/dc466dc7d2b74b0281f4d852735159cb)；匿名机器人初创企业导航算法岗；原帖创建 2026-08-24（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Nav2 Inflation Layer](https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/core_servers/costmap_2d/costmap_plugins/inflation/)。

</details>

---

## 备选题

<details class="qa" id="n1">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N1</b> · NICE-SLAM 和 Gaussian-SLAM 怎样表示地图？它们适合替代 ORB-SLAM3 吗？</summary>

**答**：**短期不会取代**。

**NICE-SLAM / Co-SLAM / SplaTAM**：在线 NeRF/GS-SLAM，能产生**稠密 + 可渲染**地图，对比 ORB-SLAM3 稀疏点云优势在重建。

**短板**：
- 鲁棒性：ORB-SLAM3 在快速运动 / 弱纹理 / 长隧道经过 7 年迭代，工业稳定；NeRF/GS-SLAM 在挑战场景仍易崩
- 实时：SplaTAM ~10 Hz；ORB-SLAM3 30+ Hz
- 资源：NeRF/GS-SLAM 显存 10+ GB；ORB-SLAM3 1-2 GB
- 回环 / 多地图：传统 SLAM 工具链成熟，NeRF/GS-SLAM 还在演进

**适用场景**：
- 离线建图 + 重建 → NeRF/GS-SLAM 优势
- 实时定位 + 控制 → ORB-SLAM3 / VINS-Fusion

**易错**：在 Gaussian-SLAM 中，高斯地图也参与相机位姿估计。比较系统时，除了地图的渲染效果，还要看定位误差、运行速度和跟踪失败后的恢复能力。

</details>

<details class="qa" id="n2">
<summary><span class="lv lv-l3">L3</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N2</b> · ETPNav（R2R-CE SOTA）：拓扑图 + 局部 metric 混合表征怎么落地？</summary>

**答**：ETPNav（An et al. TPAMI 2024，arXiv 2304.03047）核心：**evolving topological + local panorama predictor**。

**架构**：① 拓扑图在线构建，agent 走过节点 + 边，每节点存 panorama embedding；② waypoint predictor 在 panorama 上预测 12 个候选 waypoint；③ 跨模态决策：指令 + obs + topology → transformer → 去哪个 waypoint 或 回退；④ 回溯：走错可回到老节点重选。

**为什么强**：拓扑记忆避免重复探索；回溯能力处理复杂指令；混合粒度（拓扑粗规划 + 局部 waypoint 精控）。

**评估**：全景输入改变了每一步能看到的范围。与单目方法比较时，应说明观测配置、训练数据和测试划分。

**易错**：拓扑图**在线生长**，非先验地图，新场景从空图开始。回溯机制带来推理开销，**单步可达 0.5 s**，真机部署需要权衡。

</details>

<details class="qa" id="n3">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N3</b> · DROID-SLAM / DPVO 端到端神经 SLAM 当前的工业可用度？</summary>

**答**：先按部署约束比较：轨迹与地图质量、跟踪失败率、重定位/闭环、动态物体、内存、速度及传感器支持。DROID-SLAM、DPVO 展示了学习式几何优化/视觉里程计的能力，但 VO 与完整 SLAM 功能不同；传统多传感器系统也可能更符合已有工程接口。用目标设备和保留场景回放，再做真机长期运行验证。

**易错**：论文榜单和单段演示不能证明工业可用或市场份额；也不能给神经 SLAM 普及写确定年份，需分清纯视觉、视觉惯性和多传感器配置。

**参考资料**：[DROID-SLAM 原论文](https://arxiv.org/abs/2108.10869)、[DPVO 原论文](https://arxiv.org/abs/2208.04726)。本题历史频次未重核，本轮只修订答案。

</details>

---

## 手撕代码

<details class="qa qa-handcoding" id="h01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×11</span> <b>✍ H01</b> · 手撕 IoU（两个矩形框）</summary>

**考察点**：交并比；`max(0,·)` 防负宽高；axis-aligned 与 rotated 求法差异。

**实现**：

```python
import numpy as np

def iou(a, b):
    # a, b: [x1, y1, x2, y2]，axis-aligned
    # 交集左上角取 max、右下角取 min
    x1 = max(a[0], b[0]); y1 = max(a[1], b[1])
    x2 = min(a[2], b[2]); y2 = min(a[3], b[3])
    # 不相交时 x2<x1 或 y2<y1，用 max(0,·) clip 防负面积
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    area_a = (a[2] - a[0]) * (a[3] - a[1])
    area_b = (b[2] - b[0]) * (b[3] - b[1])
    return inter / (area_a + area_b - inter + 1e-6)  # +eps 防除零

def iou_batch(boxes_a, boxes_b):
    # boxes: [N, 4]、[M, 4]；返回 [N, M]，向量化
    a, b = boxes_a[:, None], boxes_b[None]
    x1 = np.maximum(a[..., 0], b[..., 0]); y1 = np.maximum(a[..., 1], b[..., 1])
    x2 = np.minimum(a[..., 2], b[..., 2]); y2 = np.minimum(a[..., 3], b[..., 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area_a = (a[..., 2] - a[..., 0]) * (a[..., 3] - a[..., 1])
    area_b = (b[..., 2] - b[..., 0]) * (b[..., 3] - b[..., 1])
    return inter / (area_a + area_b - inter + 1e-6)
```

**易错**：负宽/高没 clip 致 IoU>1；除零；边界半开/闭区间约定（+1 偏移）；旋转框直接套此式错（应 polygon 求交）。

</details>

<details class="qa qa-handcoding" id="h02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×11</span> <b>✍ H02</b> · 手撕 NMS（非极大值抑制）</summary>

**考察点**：排序 + 贪心 + IoU 过滤；soft-NMS 按 IoU 衰减而非删；多类应分类做。

**实现**：

```python
import numpy as np

def nms(boxes, scores, iou_thresh=0.5):
    # boxes: [N, 4] (x1,y1,x2,y2)；scores: [N]
    order = scores.argsort()[::-1]  # 按 score 降序索引
    keep = []
    x1, y1 = boxes[:, 0], boxes[:, 1]
    x2, y2 = boxes[:, 2], boxes[:, 3]
    areas = (x2 - x1) * (y2 - y1)
    while order.size > 0:
        i = order[0]
        keep.append(i)
        # 当前框与剩余框做向量化 IoU
        xx1 = np.maximum(x1[i], x1[order[1:]])
        yy1 = np.maximum(y1[i], y1[order[1:]])
        xx2 = np.minimum(x2[i], x2[order[1:]])
        yy2 = np.minimum(y2[i], y2[order[1:]])
        inter = np.clip(xx2 - xx1, 0, None) * np.clip(yy2 - yy1, 0, None)
        iou = inter / (areas[i] + areas[order[1:]] - inter + 1e-6)
        # 保留 iou <= thresh 的；+1 因为 order[0] 已剔除
        order = order[1:][iou <= iou_thresh]
    return keep
```

**易错**：未按类别分别 NMS（不同类不该互抑）；忘 score thresh 预过滤 → N 大 TLE；`iou_thresh` 取 1.0 等于不抑制。

</details>

<details class="qa qa-handcoding" id="h03">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>✍ H03</b> · 手撕 Conv2d 输出维度 / 感受野</summary>

**考察点**：`out=⌊(in+2P-D·(K-1)-1)/S⌋+1`；感受野是累加而非累乘；pooling 层也算 stride。

**实现**：

```python
def conv_out_dim(in_size, kernel, stride=1, padding=0, dilation=1):
    # PyTorch 标准公式（与 nn.Conv2d 一致）
    return (in_size + 2 * padding - dilation * (kernel - 1) - 1) // stride + 1

def deconv_out_dim(in_size, kernel, stride, padding=0, out_pad=0, dilation=1):
    # 转置卷积输出尺寸
    return (in_size - 1) * stride - 2 * padding + dilation * (kernel - 1) + out_pad + 1

def receptive_field(layers):
    # layers: [(kernel, stride), ...] 顺序排列；pooling 也按 (k,s) 计入
    rf, jump = 1, 1
    for k, s in layers:
        # RF_{l} = RF_{l-1} + (k-1)·∏_{i<l} s_i；累加而非累乘
        rf += (k - 1) * jump
        jump *= s
    return rf
```

**易错**：忘 `dilation`；以为感受野累乘（实是累加）；忽略 pooling 层 stride 贡献；same padding 在 stride>1 时含义模糊。

</details>

<details class="qa qa-handcoding" id="h04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×9</span> <b>✍ H04</b> · 手撕 BFS / DFS 在 grid 上找最短路径</summary>

**考察点**：BFS 必给最短（无权图）；visited 入队即标（非出队）；DFS 首次找到的路径不保证最短；穷举所有简单路径能找最短，但开销通常高于 BFS。

**实现**：

```python
from collections import deque

def bfs_shortest(grid, start, goal):
    # grid: 2D list；0 通行、1 障碍；返回最短步数或 -1
    R, C = len(grid), len(grid[0])
    if grid[start[0]][start[1]] or grid[goal[0]][goal[1]]:
        return -1
    visited = [[False] * C for _ in range(R)]
    q = deque([(start[0], start[1], 0)])
    visited[start[0]][start[1]] = True  # 入队即标，防重复入队 TLE
    dx, dy = (-1, 1, 0, 0), (0, 0, -1, 1)  # 四邻居
    while q:
        x, y, d = q.popleft()
        if (x, y) == goal:
            return d
        for k in range(4):
            nx, ny = x + dx[k], y + dy[k]
            # 边界 + 障碍 + visited 三道闸
            if 0 <= nx < R and 0 <= ny < C and not visited[nx][ny] and not grid[nx][ny]:
                visited[nx][ny] = True
                q.append((nx, ny, d + 1))
    return -1
```

**易错**：visited 出队才标 → 重复入队 TLE；用 DFS 求最短（应 BFS）；斜走按一步还是按几何距离计费取决于题意。边代价不同时，普通 BFS 不再保证总代价最小。

</details>

<details class="qa qa-handcoding" id="h05">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>✍ H05</b> · 手撕 A* / Dijkstra 路径规划</summary>

**考察点**：Dijkstra h=0、A* `f=g+h`；h 必须 admissible（≤真实代价）保证最优；用 `g_best` 替代 closed set。

**实现**：

```python
import heapq

def heuristic(p, goal):
    # 4 邻居用 Manhattan；8 邻居/自由方向用 Euclidean；都 admissible
    return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

def astar(grid, start, goal):
    R, C = len(grid), len(grid[0])
    for row, col in (start, goal):
        if not (0 <= row < R and 0 <= col < C) or grid[row][col]:
            return -1
    g_best = {start: 0}
    pq = [(heuristic(start, goal), 0, start)]  # (f, g, pos)
    dx, dy = (-1, 1, 0, 0), (0, 0, -1, 1)
    while pq:
        f, g, p = heapq.heappop(pq)
        if p == goal:
            return g
        if g > g_best.get(p, float('inf')):  # 懒删除：过期条目跳过
            continue
        for k in range(4):
            nx, ny = p[0] + dx[k], p[1] + dy[k]
            if not (0 <= nx < R and 0 <= ny < C) or grid[nx][ny]:
                continue
            ng = g + 1
            np_ = (nx, ny)
            # 仅当新 g 更小才入队（替代 closed set，更简洁）
            if ng < g_best.get(np_, float('inf')):
                g_best[np_] = ng
                heapq.heappush(pq, (ng + heuristic(np_, goal), ng, np_))
    return -1
```

**易错**：`h` 不 admissible（高估）→ 解不最优；按 `g` 入堆而非 `f`；同节点重复入队忘懒删除致路径错。

</details>

<details class="qa qa-handcoding" id="h06">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>✍ H06</b> · 手撕 K-Means 聚类</summary>

**考察点**：E-step 分配 + M-step 更新；K-Means++ 初始化远胜随机；空簇要重选远点。

**实现**：

```python
import numpy as np

def kmeans_pp_init(X, k, rng):
    # K-Means++：第一个中心随机；后续按距已选中心最近距离的平方加权采样
    n = X.shape[0]
    centers = [X[rng.integers(n)]]
    for _ in range(1, k):
        d2 = np.min(((X[:, None] - np.array(centers)[None]) ** 2).sum(-1), axis=1)
        if d2.sum() == 0:
            centers.extend([centers[-1].copy() for _ in range(k - len(centers))])
            break
        probs = d2 / d2.sum()
        centers.append(X[rng.choice(n, p=probs)])
    return np.array(centers)

def kmeans(X, k, max_iter=100, tol=1e-4, rng=None):
    rng = rng or np.random.default_rng(0)
    centers = kmeans_pp_init(X, k, rng)
    for _ in range(max_iter):
        # E-step：每点找最近中心（argmin |x - μ_k|²）
        dist = ((X[:, None] - centers[None]) ** 2).sum(-1)  # [N, k]
        labels = dist.argmin(axis=1)
        # M-step：更新中心；空簇用全局最远点替换
        new_centers = np.array([
            X[labels == j].mean(0) if (labels == j).any()
            else X[dist.min(1).argmax()]  # 空簇 → 取目前最难拟合的点
            for j in range(k)
        ])
        if np.linalg.norm(new_centers - centers) < tol:
            break
        centers = new_centers
    labels = ((X[:, None] - centers[None]) ** 2).sum(-1).argmin(axis=1)
    return centers, labels
```

**易错**：用随机初始化局部最优；空簇未处理；用 `==` 比 `float` 距离判收敛；k 选错（用肘部法 / silhouette）。

</details>

<details class="qa qa-handcoding" id="h07">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×6</span> <b>✍ H07</b> · 手撕 ViT patch embedding</summary>

**考察点**：用 `Conv2d` 一步切+映射；patch 大小决定序列长度 `N=(H/p)·(W/p)`；CLS token + learnable PE。

**实现**：

```python
import torch
import torch.nn as nn

class PatchEmbed(nn.Module):
    def __init__(self, img_size=224, patch=16, in_c=3, dim=768):
        super().__init__()
        assert img_size % patch == 0, "img_size 必须能被 patch 整除"
        self.n_patch = (img_size // patch) ** 2
        # Conv2d 同时实现切 patch + 线性投影：kernel=stride=patch
        self.proj = nn.Conv2d(in_c, dim, kernel_size=patch, stride=patch)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, dim))
        # PE 长度 = n_patch+1（含 CLS）；换分辨率需 interpolate
        self.pos_embed = nn.Parameter(torch.zeros(1, self.n_patch + 1, dim))

    def forward(self, x):  # x: [B, 3, H, W]
        B = x.size(0)
        # Conv 输出 [B, dim, H/p, W/p] → 展平为 [B, N, dim]
        x = self.proj(x).flatten(2).transpose(1, 2)
        # 拼 CLS token 到序列首
        cls = self.cls_token.expand(B, -1, -1)
        x = torch.cat([cls, x], dim=1)
        return x + self.pos_embed
```

**易错**：H/W 不被 patch 整除（要 pad/crop）；忘加 CLS token；PE 长度与 patch 数不一致致换分辨率失败。

</details>
