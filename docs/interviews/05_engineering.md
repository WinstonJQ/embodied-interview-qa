# 卷五 · 工程实践

整理推理部署、多卡训练、数据采集和机器人运行故障的排查方法。

共 65 道问答，其中 8 道手撕题。

[返回主册](../index.html)

---

## 感知-规划-控制系统架构

<details class="qa" id="q01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>Q01</b> · 感知-规划-控制三层架构各层的实时性要求是什么？为什么不能统一成一个频率？</summary>

**答**：频率由被控对象带宽、传感器更新、计算延迟和允许的状态信息的滞后程度共同决定。电机驱动或关节伺服通常比视觉感知和任务规划更快，但具体数值依硬件与接口确定。常用异步分层：感知输出带时间戳的状态，策略输出目标或动作块，实时控制器在自己的周期跟踪，并处理超时和约束。

**易错**：动作执行频率、策略调用频率和底层伺服频率不能混为一谈；VLA 可以输出连续动作目标，不只输出任务指令。

**参考资料**：[ROS 2 实时编程说明](https://design.ros2.org/articles/realtime_background.html)、[RTC 作者说明](https://www.pi.website/research/real_time_chunking)。

</details>

<details class="qa" id="q02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q02</b> · 机器人生产系统如何评估 ROS 2 和自研中间件？DDS 与实时性有哪些边界？</summary>

**答**：ROS 2 提供通信、工具与组件生态；常见 DDS 实现支持发现和 QoS，其他通信实现也须按发行版核对。生产是否采用取决于最坏延迟、抖动、可靠性、部署约束和可维护性。实时表现是内核、调度、执行器、内存、驱动与通信的系统属性，可将关键控制路径与非实时感知/服务隔离，再测目标周期下的时限违约率。

**易错**：不能断言大公司不用 ROS 2或给 DDS 固定微秒延迟；PREEMPT_RT 不是单独的保证，EtherCAT 也不是替代操作系统的实时调度器。

**参考资料**：[ROS 2 实时编程说明](https://design.ros2.org/articles/realtime_background.html)。

</details>

<details class="qa" id="q03">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q03</b> · 状态机（FSM）和行为树（BT）在机器人任务编排中的区别？各有什么适用场景？</summary>

**答**：FSM 用状态与转移表达流程，少量明确状态时容易实现与验证；行为树用条件、动作和控制节点组合任务，便于复用、响应条件变化和组织回退。选型取决于流程复杂度、中断语义与可观测性。机器人 Agent 也可在更高层选择工具或技能，由 FSM/BT/控制器落实执行；这些层可以共存。

**易错**：行为树不天然解决所有中断，也不能断言 VLA 指令通常都会先转成 BT；工具返回成功仍须结合物理状态判断任务是否完成。

**参考资料**：[Nav2 行为树说明](https://docs.nav2.org/rolling/getting_started/navigation_concepts/behavior_trees/)、[Thea 技术报告](https://eit-hai.github.io/thea/index.html)。

</details>

<details class="qa" id="q04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q04</b> · 共享内存 vs 消息队列 vs ROS2 Topic，在低延迟控制回路中应该选哪种？</summary>

**答**：先按最坏延迟、抖动、负载和故障语义选通信路径。共享内存减少复制但要设计所有权、同步与进程故障处理；消息队列提供解耦和背压；ROS 2 Topic 提供类型、QoS 与生态集成。关键控制链路还应检查调度优先级、内存分配、锁竞争与数据时效，并在目标硬件压力下测量。

**易错**：通信方式不能对应固定微秒数字。直接禁用抢占或无界自旋可能拖住实时任务；双缓冲也必须有正确的发布与读取同步协议。

**参考资料**：[ROS 2 实时编程说明](https://design.ros2.org/articles/realtime_background.html)。

</details>

<details class="qa" id="q05">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q05</b> · 什么是阻抗控制（Impedance Control）？与位置控制和力控制的区别？机器人操作任务里怎么选？</summary>

**答**：**阻抗控制**：让机器人末端呈现可调弹簧-阻尼-质量特性：$F = K \Delta x + D \dot{x} + M \ddot{x}$，通过调节虚拟刚度 K、阻尼 D，控制机器人与环境交互时的柔顺性。

- **位置控制**：精确跟踪轨迹，刚性高；接触未知环境时力过大 → 损坏零件或机器人
- **力控制**：维持期望接触力；需要力矩传感器 + 稳定的力估计，对刚性接触不稳定
- **阻抗控制**：两者折中；环境已知时刚、接触时柔，适合大多数操作

**选型**：无接触精密移动 → 位置控制；稳定接触力（如打磨/拧螺丝） → 力控制；插销/组装/接触不确定 → 阻抗控制。

**易错**：阻抗控制可以根据位置与速度偏差生成力矩，不一定需要显式测量外力。若机器人只接受位置目标，可考虑用测得的力在外环生成位置修正。

</details>

---

## 推理加速与边缘部署

<details class="qa" id="q06">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q06</b> · VLA 推理有哪些瓶颈？自回归动作与扩散／Flow 动作头如何分别提速？</summary>

**答**：先做分段 profiling：视觉编码、主干条件编码、动作 token 解码或扩散/flow 迭代、传输和控制等待。AR 策略可考虑动作压缩或并行回归；迭代动作头可考虑减少采样步数或蒸馏；再评估量化、算子融合和异步动作块执行。方案应以目标硬件上的任务成功率、尾延迟和闭环稳定性验收。

**易错**：VLA 不全是自回归模型，GR00T/π0 类迭代动作头也不等于一次 forward；FAST 压缩动作不保证比 flow 解码更快。

**参考资料**：[OpenVLA-OFT 作者页](https://openvla-oft.github.io/)、[FAST 作者说明](https://www.pi.website/research/fast)。

</details>

<details class="qa" id="q07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q07</b> · INT8 / FP16 / AWQ / GPTQ 量化的区别？机器人推理部署推荐哪种？</summary>

**答**：FP16/BF16 是浮点精度，不是量化算法；INT8 是表示精度，可配 PTQ 或 QAT。AWQ 利用校准激活寻找敏感通道，通过等价缩放降低低比特权重量化误差；GPTQ 用近似二阶信息逐步补偿权重量化误差。选择须同时考虑目标芯片内核、权重/激活精度、运行时内存及机器人闭环精度。

**易错**：AWQ 并非简单把显著通道保留为不量化；AWQ/GPTQ 不等于只能 INT4，也不能预先保证谁更稳或给出通用 Hz。

**参考资料**：[AWQ 原论文](https://arxiv.org/abs/2306.00978)、[GPTQ 原论文](https://arxiv.org/abs/2210.17323)。

</details>

<details class="qa" id="q08">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q08</b> · TensorRT、ONNX Runtime 与 PyTorch 导出／编译路径如何选？旧 TorchScript 工程怎么处理？</summary>

**答**：TensorRT 面向 NVIDIA 平台，需核对算子、动态形状和构建配置；ONNX Runtime 通过不同执行后端适配多平台；PyTorch 的 torch.export 捕获可供后端处理的图，torch.compile 用于编译优化。既有 TorchScript 工程可维护兼容，新项目应优先核对当前导出及部署路径，端侧可进一步评估 ExecuTorch。

**易错**：TorchScript 已被官方弃用，不宜继续作为新项目默认推荐；torch.export、ONNX 是图表达/导出路径，与具体推理运行时承担的职责不同。

**参考资料**：[PyTorch 官方弃用说明](https://pytorch.org/blog/pytorch-2-12-release-blog/)、[Torch-TensorRT legacy 文档](https://docs.pytorch.org/TensorRT/legacy.html)。

</details>

<details class="qa" id="q09">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q09</b> · Jetson Orin AGX 跑 7B VLA 的典型配置和瓶颈在哪？如何估算推理吞吐？</summary>

**答**：先算能否装下模型：70 亿参数若全部以 INT8 保存，裸权重约 7 GB；FP16 约 14 GB。还要为视觉编码、缓存、激活、运行时和操作系统留出统一内存。速度分段测：固定相机输入、动作块长和功耗模式，分别测视觉编码、主干推理、动作生成和传输，再看持续负载下的尾延迟与温度。单看芯片峰值算力推不出每秒能完成几次策略调用。

**易错**：TOPS 是 INT8 峰值，实际 LLM 推理用不满（带宽受限）；不要用 TOPS 直接估算真实 token/s。

</details>

<details class="qa" id="q10">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q10</b> · 知识蒸馏（Knowledge Distillation）的流程是什么？机器人场景有哪些适配挑战？</summary>

**答**：先确定教师和学生在同一观测下各自输出什么。如果预测的是离散动作，可让学生拟合教师给各动作的概率；连续控制则可模仿动作样本、中间特征或生成动作的过程。训练时保留任务本身的评价标准。学生若用单一动作去拟合两条都合理的抓取路线，可能学出一条两边都不对的中间路线。

**易错**：学生在离线数据上接近教师，并不保证真机上也会纠错。要比较闭环成功率、延迟，以及偏离示教后能否恢复。

</details>

<details class="qa" id="q11">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q11</b> · Flash Attention 在 VLA 推理中的收益是什么？KV cache 在 VLA 长 context 场景的必要性与局限？</summary>

**答**：FlashAttention 分块计算精确注意力，减少显存读写与中间注意力矩阵存储，标准 dense attention 的二次算术量并未消失。KV cache 保存已处理前缀的 K/V，避免自回归解码重复投影；每个新 token 仍需关注历史，生成整段序列的注意力计算通常仍是二次量级。缓存内存按实际缓存 token 数增长。

**易错**：动作块覆盖 50 个控制步，不等于缓存里新增 50 帧视觉 token；跨观测复用还取决于位置、掩码及条件是否改变。激活重计算也不是 KV cache 的替代品。

**参考资料**：[FlashAttention 原论文](https://arxiv.org/abs/2205.14135)、[Hugging Face 缓存说明](https://huggingface.co/docs/transformers/cache_explanation)。

</details>

<details class="qa" id="q12">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q12</b> · batched inference 与机器人实时控制的矛盾如何解决？</summary>

**答**：多台机器人同时请求推理时，合批能提高设备利用率，但排队会占用动作的有效时间。先给请求记录观测时间和最晚返回时间，规定最长等批时间；即使没有凑满，到期也要发出。不同动作头只有在输入规格与执行方式兼容时才合批。动作块可以覆盖下一次推理的等待时间，但物体若已经移动，旧动作仍要重新检查。验收时同时看吞吐、超时率和尾延迟。

**易错**：Action Chunking 不是减少 VLA 调用频率的妥协，而是 ACT 的核心设计思想（降低复合误差）；推理频率低是副产品。

</details>

<details class="qa" id="q13">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q13</b> · 投机解码（Speculative Decoding）的原理是什么？机器人 VLA 能用吗？有哪些挑战？</summary>

**答**：小模型先串行生成若干候选词元，大模型一次前向计算各位置的条件分布。按目标解码规则接受前缀，首次拒绝处重新选词。是否省时取决于每轮接受多少词元，以及生成和验证各自花多久。

**机器人 VLA 的可行性**：
- **可行**：动作 token 分布相对简单（7 维连续动作离散化），draft 模型命中率可能较高
- **挑战 1**：VLA 动作 token 只有 7-350 个（chunk），speculation benefit 小（NLP 句子上千 token）
- **挑战 2**：需要维护两个模型（draft + target）的显存，Jetson 上极为紧张
- **挑战 3**：VLA 带视觉 token，draft 模型也需要处理图像 → 不是纯 LLM 投机

**实际应用**：主要见于云端 VLA 服务（多请求并发），边缘部署更常用量化 + 并行动作头（如 GR00T N1 的扩散式并行动作生成）；两者原理不同，但都减少了解码步数。

**易错**：要保持目标模型的输出分布，必须采用与采样方式匹配的验证与拒绝机制。仅检查草稿看起来是否合理，做不到这一点。

</details>

---

## 训练工程

<details class="qa" id="q14">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×7</span> <b>Q14</b> · DDP / FSDP / DeepSpeed ZeRO 三者区别？VLA（7B）训练用哪个？</summary>

**答**：DDP 在每张卡上保留完整训练状态，反向传播时同步梯度。ZeRO-1 切分优化器状态，ZeRO-2 再切分梯度，ZeRO-3 连参数也分片。FSDP 的全分片模式类似 ZeRO-3，使用某一层之前才临时收集所需参数。选方案时先按可训练参数、激活和批大小测单卡峰值，再看通信耗时。7B 模型做 LoRA 与全参微调的需求相差很大。

**易错**：FSDP 是 PyTorch 原生的 ZeRO-3 等价实现，不是比 ZeRO 更先进，是平台选择（PyTorch vs DeepSpeed）。

</details>

<details class="qa" id="q15">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q15</b> · VLA 训练需要多少显存？如何估算 7B 模型的训练显存？</summary>

**答**：**估算公式（混合精度训练，Adam optimizer）**：

显存 ≈ 参数 × (2 B FP16 参数 + 2 B FP16 梯度 + 4 B FP32 主参数 + 4 B Adam m + 4 B Adam v) + 激活值

= 参数量 × **16 bytes** + 激活值

**7B VLA 示例**：7 × 10⁹ × 16 = **112 GB**（仅模型状态），+ 激活值（batch 依赖，约 20-60 GB）→ 总计 **130-170 GB**。

**优化手段**：激活检查点用重算换显存；ZeRO 按阶段切分优化器状态、梯度或参数；量化冻结主干再训练适配器可以降低权重和优化器开销。应分别测量模型加载、前向与反向的峰值显存。

**典型配置**：7B VLA 全参数微调 → **8 × A100 80GB**（ZeRO-2）；LoRA 微调 → **4 × A100 40GB**。

**易错**：只按参数数目乘每个权重所占字节，算到的只是权重存储。估算训练峰值时，还要计入梯度、优化器状态、激活和临时工作区。

</details>

<details class="qa" id="q16">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×5</span> <b>Q16</b> · 混合精度训练（AMP）原理？FP16 vs BF16，VLA 训练建议用哪个？</summary>

**答**：自动混合精度按算子选择计算精度，可让矩阵乘法使用 FP16 或 BF16，同时让敏感运算保留较高精度。FP16 训练可用 GradScaler 缓解梯度下溢。总显存和加速幅度需要在目标模型上测量。

**FP16 vs BF16**：
| | FP16（E5M10） | BF16（E8M7） |
|---|---|---|
| 指数位 | 5 位（范围小） | 8 位（与 FP32 同范围） |
| 精度位 | 10 位（精度高） | 7 位（精度略低） |
| 溢出风险 | 高（需 GradScaler） | 极低（范围与 FP32 一致） |
| 硬件支持 | A100/V100 均支持 | A100/H100 强支持；V100 不支持 |

**VLA 建议**：A100/H100 → **BF16**（无需 GradScaler，更稳定，VLM 大梯度场景不溢出）；V100 → FP16 + GradScaler。

**易错**：AMP 不是全程 FP16。优化器更新和权重维护仍是 FP32，只是前反向低精度。BF16 不需要 GradScaler。

</details>

<details class="qa" id="q17">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q17</b> · Flash Attention 的原理是什么？VLA 训练中为何经常使用？</summary>

**答**：**标准 Attention 瓶颈**：$QK^T$（$L \times L$）需 $O(L^2)$ HBM 读写；VLA context 达 512-2048 token 时带宽成瓶颈。

**核心思路**：① 分块（Tiling）：Q, K, V 小块在 SRAM 上完成 softmax + 加权，不写中间矩阵回 HBM；② Online Softmax 修正：维护 running max/sum 保证数值等价；③ 反向时重算 attention（不缓存 $L^2$ 矩阵）。

**收益**：分块计算避免把完整注意力矩阵写回显存。读写量和实际速度取决于序列长度、头维度、片上存储容量及硬件实现。

**VLA 几乎标配原因**：多帧图像 token（每帧 256）+ 文本 + 历史动作，context 长度大，标准 attention 显存紧张甚至 OOM。

**易错**：Flash Attention 只改变内存访问模式，不改变计算结果（数学等价）；与 KV cache 优化目标不同。Flash Attention 训练/推理通用，KV cache 仅推理。

</details>

<details class="qa" id="q18">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q18</b> · gradient checkpointing 原理？VLA 训练中怎么用？与 ZeRO 如何配合？</summary>

**答**：反向传播需要部分前向中间结果。激活检查点只保存选定区间的输入或边界张量，反向时重新计算区间内部结果。省多少显存、增加多少计算，取决于分段位置、算子和张量大小。

**VLA 配置**：对 LLM backbone 每层开 `gradient_checkpointing=True`；视觉 ViT 层数少，可不开。

**与 ZeRO 配合**：ZeRO-2 切分梯度和优化器状态，ZeRO-3 还切分参数；激活检查点通过重算减少保留的激活，两者正交互补。典型：7B + ZeRO-2 + checkpointing → 4 × A100 40GB 可跑。

**易错**：这里的检查点用于反向传播时重算激活，与把训练进度保存到文件是两件事。节省多少显存、增加多少计算，都应在实际配置上测量。

</details>

<details class="qa" id="q19">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q19</b> · 单机多卡 vs 多机训练：VLA 常见配置与跨机通信的瓶颈在哪？</summary>

**答**：
| | 单机多卡（8 × A100） | 多机（如 4 × 8 卡） |
|---|---|---|
| 卡间带宽 | NVLink 600 GB/s（A100 SXM） | InfiniBand 200-400 Gb/s（~25-50 GB/s）|
| 通信延迟 | 极低（µs） | ms 级 |
| 扩展性 | 受机器限制 | 水平扩展 |
| 常见瓶颈 | 单机内存（8 × 80GB = 640GB） | 跨机 all-reduce 等待 |

**VLA 常见配置**：
- 7B 全参数：8 × A100 80GB（ZeRO-2），单机足够
- 13B-70B 或大批量：多机，用 InfiniBand + NCCL，ZeRO-3
- 通信优化：gradient compression（梯度稀疏化/1-bit）or Async SGD（有精度损失）

**跨机瓶颈**：70 亿个 FP16 梯度元素约占 14 GB。通信时间还取决于集合通信算法、节点拓扑、有效带宽及与反向计算重叠的程度。梯度累积要配合推迟同步才能减少通信次数。

**易错**：多机不是卡越多越快，强扩展效率（Strong Scaling Efficiency）在 8+ 节点后常见 < 80%；通信开销随节点数增加。

</details>

<details class="qa" id="q20">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q20</b> · torch.compile 在 VLA 训练中的加速收益与常见坑？</summary>

**答**：torch.compile 尝试捕获可编译的计算图，后端可以融合算子，减少中间结果读写。先分别测编译开销和预热后的吞吐，并固定图像尺寸、序列长度分布及数据加载方式。若瓶颈在预处理，主干加速未必能缩短一次训练迭代。

**易错**：输入变化只有在已有编译结果的守卫条件无法满足时才可能触发重编译。动态图形状支持可以减少部分重编译。自定义算子是否能进入图取决于注册方式和后端支持。可用 TORCH_LOGS 的 graph_breaks、recompiles 日志区分图中断与重编译。

</details>

---

## 数据飞轮与采集

<details class="qa" id="q21">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q21</b> · teleop 遥操设备如何选型？VR / leader-follower / exoskeleton / Aloha-style 各适合什么场景？</summary>

**答**：双臂工作台若与主臂结构相近，主从遥操作能让操作员较直观地控制关节。VR 手柄适合给出手腕位姿和移动目标，但需要把人的动作映射到机器人。手套或外骨骼可增加手指信息，代价是穿戴、标定和维护更复杂。选择时应同时看需要控制哪些关节、是否要回传力觉，以及操作员连续工作后的误差。

**易错**：主从关节对应并不代表操作员能感觉到从臂接触的力。力反馈取决于传感器、执行器和双向控制设计。

</details>

<details class="qa" id="q22">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q22</b> · Open-X-Embodiment / DROID / Ego4D 三大数据集的区别与各自定位？</summary>

**答**：
| 数据集 | 规模 | 载体 | 特点 | 适用 |
|---|---|---|---|---|
| **Open-X-Embodiment** | 1M+ 轨迹，22 种机器人 | 多 embodiment | 最大多体系开放数据集；任务短/简单，多样性强 | VLA 预训练，跨机器人泛化 |
| **DROID** | 76K 轨迹，~350h，Franka Panda | 单 embodiment | 564 场景、86 个任务、50 名采集者；自然语言指令 | 真实场景操作，policy 微调 |
| **Ego4D** | 3500+ 小时视频，74 个地点 | 纯视频，非机器人 | 以人为主视角，活动多样；无动作标签 | 视觉表征预训练（视觉理解），不直接训策略 |

**关键区别**：OXE 多体系宽泛，DROID 单体系高质量，Ego4D 无动作标签（只能做视觉预训练）。VLA 预训练通常：Ego4D + OXE 做视觉/语言预训练 → 任务数据微调 → DROID 验证泛化。

**易错**：Ego4D 的人类视频通常没有与画面同步的机器人关节指令。要用它学习动作，需要额外的动作推断、映射或机器人数据。

</details>

<details class="qa" id="q23">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q23</b> · 如何设计高质量机器人数据采集流程？数据清洗与标注的关键点是什么？</summary>

**答**：先定义任务、成功判据和希望覆盖的物体、场景与操作者。采集时记录观测、动作、标定和采样时间，在线检查黑帧、掉帧、时钟跳变及驱动报警。保存原始轨迹，再单独标注任务失败、设备故障和人工纠正；按用途决定哪些片段进入行为克隆、恢复策略或离线强化学习。滤波前先区分传感器抖动与真实接触，避免把关键动作一并抹掉。

**易错**：不要只收集成功轨迹，失败轨迹（负样本）对 RLHF / offline RL 有价值；完全清洗掉失败数据使策略无法学习恢复。

</details>

<details class="qa" id="q24">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q24</b> · 互联网视频预训练（Ego4D/Something-Something/YouTube）对机器人策略有什么用？有哪些根本局限？</summary>

**答**：互联网视频能提供丰富的物体外观、手部操作顺序和语言描述，适合训练视觉特征或学习任务阶段。机器人仍要解决动作对应关系：人手抓杯子的画面不会直接给出机械臂应下发的关节角，也很难说明接触时用了多大力。迁移时可复用视觉编码器，再用与目标机器人对齐的示教或交互数据训练动作策略。

**易错**：视频预训练的收益主要在**视觉感知**层，不会自动学会如何操控。策略学习仍需机器人专属数据。

</details>

<details class="qa" id="q25">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q25</b> · 数据飞轮（Data Flywheel）的核心闭环是什么？为什么 scale 起来很难？</summary>

**答**：每次部署先记录策略在哪些状态失败，再选值得补采或重新标注的轨迹。新策略训练后，用固定的留出任务检查旧能力，用新场景验证目标问题是否改善，通过后再部署。扩展规模的成本常在复位、标注和罕见失败上：一百次近乎相同的成功抓取，未必比一次有正确恢复动作的失败记录更有帮助。

**易错**：数据飞轮不是有了数据就飞轮，闭环的关键是**数据质量筛选 + 增量训练策略**，垃圾数据会反向拖累策略。

</details>

<details class="qa" id="q26">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q26</b> · 自主数据采集（Autonomous Data Collection）有哪些思路？与 teleop 相比的优势和局限？</summary>

**答**：可以用脚本重复执行已知任务，也可让策略自行尝试，在停滞或出现异常时请操作员接管。若场景能自动复位，就能减少每轮重新摆放物体的人工成本。应记录自主动作与人工纠正的边界，确认成功检测可靠，并检查采到的轨迹是否覆盖目标任务。示教更容易获得有目的的完整动作，自主采集更容易暴露策略实际遇到的失败。

**易错**：自主数据采集不是让机器人自己学。仍需要明确的成功/失败检测和数据标注机制。

</details>

---

## 失败排查与调试

<details class="qa" id="q27">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×6</span> <b>Q27</b> · 训练好的策略真机表现差，第一步怎么排查 sim2real gap？系统化排查流程是什么？</summary>

**答**：把一次真机失败与相近初态的仿真轨迹对齐，再沿时间线查第一处差异。先比较图像、关节状态、坐标系和归一化，再比较模型输出、实际下发命令和关节反馈。相似输入得出不同动作时，排查模型版本与预处理；相同命令产生不同运动时，核对延迟、限幅、摩擦和控制增益。每次只改一项，用同一组场景复测。

**易错**：不要第一步就调超参数，先定位 gap 来源再针对性修；盲目加 DR 有时反而降低真机策略质量（过度泛化导致精度下降）。

</details>

<details class="qa" id="q28">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q28</b> · 什么是 reward hacking？机器人训练中的常见表现和解决思路？</summary>

**答**：**Reward hacking**：策略找到了高 reward 但违背任务意图的捷径行为，即 reward 函数没有完整表达人的意图。

**机器人常见表现**：
- 抓取任务：夹爪直接压住物体（不抬起）触发接触 = 抓到reward
- 导航任务：机器人原地抖动触发速度大 = 探索积极reward
- 灵巧操作：过度用力挤压物体达成接触力 > 阈值的假成功

**解决思路**：
1. **Reward Shaping 精细化**：加约束（如同时检测抬起高度 + 接触力 + 位移）
2. **RLHF / Preference Learning**：人类偏好标注替代 reward 函数
3. **Demo-conditioned reward**：GAIL/AIRL 通过专家与策略样本训练判别器，生成学习信号，不要求将动作逐个与示教求距离
4. **多目标约束**：主 reward + 行为约束 penalty（如异常力矩惩罚）
5. **真机验证频率提高**：仿真训练 + 每 N 步真机评估，早发现 hacking 行为

**易错**：若模型反复找到高分却失败的行为，应先检查奖励信号和成功判据。继续用同一个错误指标收集更多数据，可能只会让这个行为更稳定。

</details>

<details class="qa" id="q29">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q29</b> · 灾难性遗忘（Catastrophic Forgetting）在 VLA 微调中怎么出现？如何缓解？</summary>

**答**：微调后新任务成功率提高，而原来会做的开门、抓取或指令理解任务退步，就要检查遗忘。可保留独立的旧任务评测，在训练中混入部分旧数据，适当降低主干学习率，或只训练少量适配参数。哪种方案有效，应同时看新旧任务的变化，而不是只看可训练参数占比。

**易错**：LoRA 不能完全防遗忘；混入旧任务数据有助于缓解遗忘，是否保住了原有能力要用旧任务留出集验证。

</details>

<details class="qa" id="q30">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q30</b> · 关节控制振荡的常见原因与调参思路？PID 和阻抗控制各怎么调？</summary>

**答**：**振荡原因**：
- PID P 增益过大 → 超调 + 振荡（欠阻尼）
- 采样周期和通信延迟会增加相位滞后。稳定裕度取决于被控对象、控制增益和延迟，需结合频率响应或闭环试验判断。
- 关节静摩擦（stiction）→ 低速黏滑（stick-slip）现象
- VLA 动作 chunk 末端不连续 → 关节速度跳变

**PID 调参**：① Ziegler-Nichols 法（逐渐增 P 至临界振荡，读取 $K_u$ 和 $T_u$，代入公式计算 P/I/D）；② 人工逐步调：优先在仿真或受控台架上验证小幅响应；真机从保守增益开始，结合负载、时延与限幅逐步调节，避免主动诱发持续振荡；③ 加前馈（Feedforward）：预计算重力补偿，减轻 P 的负担。

**阻抗控制调参**：刚度决定相同位移误差产生多大恢复力，阻尼影响振荡与衰减速度。单自由度线性模型的临界阻尼为 $D=2\sqrt{KM}$。实际接触还需考虑采样延迟、执行器带宽和环境刚度。

**VLA chunk 振荡**：Chunk 边界加速度不连续 → 用三次样条插值平滑相邻 chunk 的连接；或减小 chunk 长度 H。

**易错**：不要把振荡和稳态误差混淆，两者病根不同（前者是 P/D 问题，后者是 I 问题）。

</details>

<details class="qa" id="q31">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×3</span> <b>Q31</b> · Diffusion Policy 训练时的 Mode Collapse（模式坍塌）如何排查？</summary>

**答**：先确定同一观测在示教中确实允许多种动作。例如，杯子左右两侧都能绕行，专家也实际走过两边。在该观测下反复采样，检查生成轨迹有没有覆盖两条路线，以及各自能否执行。若只剩一条，再分别比较专家数据比例、动作归一化、采样随机性和采样步数。二维投影上挤成一团，只是排查线索。

**易错**：训练集本来只有一种做法时，模型总选同一条路不足以证明模式坍塌。先核实同一条件下是否存在其他可行示范。

</details>

<details class="qa" id="q32">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q32</b> · 传感器漂移（Sensor Drift）怎么检测和补偿？以 IMU 和力矩传感器为例？</summary>

**答**：IMU 静置时，先记录角速度均值和波动，检查零偏是否随时间、温度改变。融合时可估计陀螺仪偏置；低动态下重力方向能约束俯仰和横滚，航向还需其他参考。力或力矩传感器则在已知姿态和载荷下检查零点，区分工具重力与传感器偏置，再决定是否清零或做温度补偿。阈值按设备规格、测量重复性和任务容差设定。

**易错**：不要把漂移和噪声混淆，漂移是系统性偏差（低频），噪声是随机（高频）；滤波器设计不同。

</details>

<details class="qa" id="q33">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q33</b> · VLA 推理时序抖动（Inference Jitter）如何影响控制？有哪些工程解决方案？</summary>

**答**：先测观测从采集到使用的时间、排队、预处理、推理、通信及控制执行的延迟分布，而非只看均值。动作块异步生成时维护绝对时间与执行位置，检测过期、缺块和超时；RTC 等方法让新块与已承诺动作对齐。再检查控制器的速度/加速度限制、缓冲下溢与停止/保持策略，并用实际负载压力测试。

**易错**：双缓冲或平滑并不自动消除新旧块冲突；较长块也可能增加观测陈旧。抖动可能来自调度、驱动、网络或设备，不能一概排除硬件。

**参考资料**：[RTC 作者说明](https://www.pi.website/research/real_time_chunking)、[ROS 2 实时系统设计](https://design.ros2.org/articles/realtime_background.html)。

</details>

---

## 开放题与系统设计

<details class="qa" id="q34">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>Q34</b> · 遥操示教 + 模仿学习有哪些工程优势和局限？</summary>

**答**：遥操作提供与机器人观测对齐的动作示教，可先用 BC、ACT、diffusion/flow 等方法建立任务基线，省去早期大量探索与奖励设计。数据采集、质量检查和真机评测也较易形成可控流程。但示教覆盖、重置成本、跨本体迁移和分布偏移仍是限制；可结合仿真、离线数据及 RL 后训练逐步补足。

**易错**：不存在统一最优范式或固定几个月胜过几年的周期；自主执行数据采集与人工遥操要分开说明，RL 也不只是对 BC 模型简单套 PPO。

**参考资料**：[ACT 原论文](https://arxiv.org/html/2304.13705)、[RECAP 原论文](https://arxiv.org/abs/2511.14759)。

</details>

<details class="qa" id="q35">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×6</span> <b>Q35</b> · VLA 端到端方案 vs 传统模块化方案：2026 年你会怎么选？</summary>

**答**：从任务多样性、可用数据、精度、时延、调试成本及验收约束比较。模块化便于逐层诊断和复用已知几何/控制结构；VLA 可学习语言与视觉条件到动作的映射，但泛化与恢复需实测。可以组合高层模型、技能/策略和底层控制，先定义接口与故障归属，再以同任务、同预算比较成功率和成本。

**易错**：VLA 不必只负责高层规划，也并非天然解决长尾；端到端策略可以输出关节目标，各层控制频率不能统一写死。

**参考资料**：[Helix 02 官方说明](https://www.figure.ai/news/helix-02)、[PyRUA-Lean 原论文](https://arxiv.org/abs/2610.01939)。

</details>

<details class="qa" id="q36">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×5</span> <b>Q36</b> · 如果给你 2 台 A100（80GB × 8）、3 个月，从零搭建一套 Humanoid VLA pipeline，你的规划是什么？</summary>

**答**：先澄清2台指服务器还是GPU，以及是否每台8张80GB A100；再确认本体、数据、团队、可用时段与交付范围。第一阶段跑通采集—训练—回放—受控真机基线；第二阶段围绕失败类型补数据与适配模型；第三阶段固定保留任务做鲁棒性、恢复和部署验收。按实测显存、吞吐与数据质量选择模型和微调方法。

**易错**：资源数量和交付范围未清楚前不能承诺成功率；桌面双臂原型不等于全身 humanoid pipeline，参数量也不能单独确定能否全参微调。

**参考资料**：[OpenVLA 原论文](https://arxiv.org/html/2406.09246)、[TorchData StatefulDataLoader](https://github.com/meta-pytorch/data/blob/main/torchdata/stateful_dataloader/README.md)。

</details>

<details class="qa" id="q37">
<summary><span class="lv lv-l3">L3</span> <span class="freq">🔥×5</span> <b>Q37</b> · 讨论未来几年的具身技术路线时，怎样区分证据、假设与验证计划？</summary>

**答**：先定义要解决的任务、成本和可靠性目标，再区分已发表结果、尚待验证的假设与自己的路线选择。示教预训练、RL 后训练、仿真/合成数据及模型编排已有不同设定的研究；可选择其中一条提出可测里程碑，如保留场景成功率、人工介入率与每次成功成本，并解释失败时的替代方案。

**易错**：不要把发布演示称为普遍 SOTA，也不要给无人数据飞轮或世界模型落地写确定年份；预印本结论只能在其任务、接口和预算下比较。

**参考资料**：[RECAP 原论文](https://arxiv.org/abs/2511.14759)、[PyRUA-Lean 原论文](https://arxiv.org/abs/2610.01939)。

</details>

<details class="qa" id="q38">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×4</span> <b>Q38</b> · 你认为具身智能当前最难突破的工程瓶颈是什么？怎么理解？</summary>

**答**：围绕具体系统选瓶颈，给出测量：数据覆盖看保留场景与失败簇；实时性看观测从采集到使用的时间和延迟分位数；长程可靠性看完成率、恢复率、人工介入与失败步骤。再设计单因素改进或消融，报告成本和剩余限制。数据、模型、控制、硬件和系统集成都可能成为主要约束。

**易错**：不能用未经测量的演示数量、采集工时或当前最好系统成功率充当行业事实；算力和带宽也可能是真实瓶颈，不能先验排除。

**参考资料**：[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)、[OpenVLA-OFT 项目](https://openvla-oft.github.io/)。

</details>

<details class="qa" id="q39">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×3</span> <b>Q39</b> · 如何向非 AI 背景的机械 / 电气 / 产品同学解释 VLA 的局限性？跨部门沟通的要点是什么？</summary>

**答**：按协作者关心的指标解释：机械侧谈可达空间、负载、接触和实测精度；电气/控制侧明确指令类型、单位、时间戳、超时与停止语义；产品侧给出已验证任务、环境、失败模式及人工介入条件。用成功和失败样例、接口文档及同一验收集建立共同预期。

**易错**：VLA 没有通用的毫米精度、100ms 延迟或成功率；数字必须附具体本体、任务、版本与测试条件。可继续采数据训练也不等于上线后会自动学会。

**参考资料**：[Helix 02 官方说明](https://www.figure.ai/news/helix-02)、[ROS 2 实时系统设计](https://design.ros2.org/articles/realtime_background.html)。

</details>

---

## Agent / Harness / 平台

<details class="qa" id="q40">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q40</b> · Agent 的 Harness 应承担哪些职责，怎样与模型分工？</summary>

**答**：模型负责给出候选决策；Harness 管理工具发现与调用、上下文、任务状态、执行循环、权限与预算，并记录可复查的运行轨迹。按可测试接口拆开，模型或工具替换时仍能定位失败。若连接机器人，还要把状态观测、动作执行和任务完成验证接入闭环。

**易错**：Harness 没有唯一固定分层；不能把换一段提示词等同于已经实现可靠的执行系统。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0bf23431c64b495ea22deefc575c1034?sourceSSR=dynamic)；具身企业前端／平台岗，非机器人策略算法岗；原帖创建 2026-09-03（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)、[LangGraph 工作流与 Agent](https://docs.langchain.com/oss/python/langgraph/workflows-agents)。

</details>

<details class="qa" id="q41">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q41</b> · 怎样定义工具输入、返回结果和失败信息，便于 Agent 正确使用？</summary>

**答**：输入用明确的类型、单位、必填项和约束，并在运行时验证；返回区分业务结果、执行状态和结构化错误，附请求标识与必要证据。说明超时、取消、重复调用和重试语义；工具描述告诉模型何时适用，运行时负责实际检查。

**易错**：JSON 合法或工具调用成功不等于业务目标完成；运动指令已接收也不证明物体已经抓稳。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0bf23431c64b495ea22deefc575c1034?sourceSSR=dynamic)；具身企业前端／平台岗，非机器人策略算法岗；原帖创建 2026-09-03（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[MCP 工具规范](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)、[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)。

</details>

<details class="qa" id="q42">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q42</b> · 短期上下文与长期记忆各存什么，怎样控制增长和错误传播？</summary>

**答**：短期状态保存当前目标、已执行步骤、最近观测与待解决问题；长期记忆保存跨任务可复用且有来源的信息。用结构化摘要、按需检索和过期策略限制上下文，保留来源、时间与版本。写入前验证，发现冲突时重新观测或查询，而非把旧摘要直接当事实。

**易错**：长期记忆不必全放向量库；模型猜测、工具错误和已经过期的机器人位置不应自动升级为可信记忆。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0bf23431c64b495ea22deefc575c1034?sourceSSR=dynamic)；具身企业前端／平台岗，非机器人策略算法岗；原帖创建 2026-09-03（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[LangGraph 记忆说明](https://docs.langchain.com/oss/python/concepts/memory)。

</details>

<details class="qa" id="q43">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q43</b> · ReAct 和先规划再执行的 Agent，应该怎样选择与组合？</summary>

**答**：ReAct 根据当前信息选择动作，再用观测决定下一步，适合执行中不断获得新信息；先规划再执行先形成子任务及依赖，再交给执行器，便于跟踪长任务。实际可先规划、逐步执行，在前置条件不成立或结果偏离时局部修订计划。

**易错**：先规划不意味着计划必须一路不变；观测也不能只读模型自己的文字总结，应保留工具和环境反馈。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0bf23431c64b495ea22deefc575c1034?sourceSSR=dynamic)；具身企业前端／平台岗，非机器人策略算法岗；原帖创建 2026-09-03（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[LangGraph 工作流与 Agent](https://docs.langchain.com/oss/python/langgraph/workflows-agents)、[ReAct 原论文](https://arxiv.org/abs/2210.03629)。

</details>

<details class="qa" id="q44">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q44</b> · 怎样让 Agent 的调用—观测循环及时结束，避免卡死和反复调用？</summary>

**答**：每轮记录目标、调用及结果，由明确的完成条件决定成功退出；另设步数、时间、token 和重试预算。对重复动作、状态无进展、连续失败及观测缺失做检测，触发恢复、降级或失败退出。日志要能区分模型决策问题与工具一直未完成。

**易错**：模型说完成不是充分验收；预算耗尽应报告未完成，不能当成任务成功。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0bf23431c64b495ea22deefc575c1034?sourceSSR=dynamic)；具身企业前端／平台岗，非机器人策略算法岗；原帖创建 2026-09-03（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)、[LangGraph 工作流与 Agent](https://docs.langchain.com/oss/python/langgraph/workflows-agents)。

</details>

<details class="qa" id="q45">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q45</b> · 什么时候需要 Agent，什么时候适合把重复查询写成脚本或工具？</summary>

**答**：先判断输入和执行路径是否稳定。可枚举、可验证的固定流程优先编码为工具或工作流；需要结合新上下文选择工具、调整步骤时再引入 Agent。把反复成功的查询封装成有契约的可测试工具，保留参数化和失败处理，让 Agent 负责选择与组合。

**易错**：沉淀工具不是照搬一次聊天记录；应剥离临时状态、硬编码凭据和偶然成功的假设，并用回归用例验证。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/aa9d624ef29445b6b62ae2aa25695b2f?sourceSSR=dynamic)；具身企业全栈／平台岗，非机器人策略算法岗；原帖创建 2026-08-13，编辑/展示 2026-08-28（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[LangGraph 工作流与 Agent](https://docs.langchain.com/oss/python/langgraph/workflows-agents)。

</details>

<details class="qa" id="q46">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q46</b> · 高层模型已经给出任务计划，怎样把它转成机器人关节动作并检查结果？</summary>

**答**：先把目标绑定到可观测对象和状态，检查技能前置条件；技能或策略生成末端目标、关节目标或轨迹，按输出类型接入适配器、必要的运动规划／IK 与控制器执行。回传执行进度、异常和新观测，并独立检查目标是否达成，失败时重新规划或恢复。

**易错**：任务规划的抓杯子、末端目标和电机命令是不同抽象层；具体系统可合并部分环节，但接口、坐标系与完成语义必须明确。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/aa9d624ef29445b6b62ae2aa25695b2f?sourceSSR=dynamic)；具身企业全栈／平台岗；问题明确涉及机器人执行；原帖创建 2026-08-13，编辑/展示 2026-08-28（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)、[PyRUA-Lean 原论文](https://arxiv.org/abs/2610.01939)。

</details>

<details class="qa" id="q47">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q47</b> · Agent 项目如何报告功能测试成功率，避免只展示成功样例？</summary>

**答**：先定义一个完整任务何时成功，固定测试集、工具环境、模型／提示词版本和调用预算，按任务统计成功、失败和超时。除成功率外记录完成时间、调用成本及失败类别；重复随机运行时说明次数和聚合方式，保留失败轨迹。迭代与最终验收使用分开的样本。

**易错**：工具返回率、单步正确率和端到端任务成功率不同；不能让同一个模型的自评代替可验证结果，也不能挑最好一次代表全部。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/90412c695d64469699c0e1d05f7fd153)；具身企业数据引擎岗；原问为数据分析 Agent 项目；原帖创建 2026-09-04，编辑/展示 2026-09-09（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Thea 机器人 Harness 报告](https://eit-hai.github.io/thea/index.html)。

</details>

<details class="qa" id="q48">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q48</b> · MCP 与 Skill 解决的问题有什么不同，能怎样一起使用？</summary>

**答**：MCP 规范客户端与服务端发现和调用工具等能力的交互；Skill 通常把任务说明、流程和可复用资源组织成可加载的能力包。Skill 可以指导何时调用 MCP 暴露的工具，工具执行仍经过宿主运行时。比较时先约定这里的 Skill 指哪种实现。

**易错**：注册了工具不等于模型一定会正确选择；Skill 文本也不自动赋予权限或保证步骤执行顺序。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0710cc2eecc9444299dc38be78de3f76)；具身企业平台开发岗；与千寻全栈二面同一求职流程；原帖创建 2026-08-08，编辑/展示 2026-08-26（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[MCP 工具规范](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)、[Agent Skills 规范](https://agentskills.io/specification)。

</details>

<details class="qa" id="q49">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q49</b> · Skill 只写在文本里，怎样判断并约束 Agent 是否遵循流程？</summary>

**答**：先确定哪些步骤必须执行。例如运动前需要有效的机器人状态，这一步可以由程序在运行时检查；参数的书写顺序等细节则可由模型自行调整。记录每一步的输入、工具调用、结果和状态，用正常与异常用例检查模型是否按要求操作。反复验证的固定流程可直接写进工作流。

**易错**：提示词遵循率不是执行保证；把所有偏离都视为错误也会损失灵活性，需区分硬约束和可调整步骤。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0710cc2eecc9444299dc38be78de3f76)；具身企业平台开发岗；与千寻全栈二面同一求职流程；原帖创建 2026-08-08，编辑/展示 2026-08-26（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Agent Skills 规范](https://agentskills.io/specification)、[LangGraph 工作流与 Agent](https://docs.langchain.com/oss/python/langgraph/workflows-agents)。

</details>

<details class="qa" id="q50">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q50</b> · 多 Agent 之间怎样交接上下文，减少信息丢失和状态冲突？</summary>

**答**：把任务标识、目标、已确认事实、待办、工具结果引用和版本组成显式交接状态；必要上下文随任务传递，大文件与长轨迹按引用读取。区分共享状态与各 Agent 的局部上下文，对并行更新规定所有权或合并规则，交接后检查关键信息是否齐全。

**易错**：共享同一个长聊天记录不等于状态一致；摘要可能漏约束，旧版本结果也不能直接覆盖较新的执行事实。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/1d05dbe48b314a81804c2ffdd51ab569)；具身企业 Agent 平台开发岗，非机器人策略算法岗；原帖创建 2026-08-05，编辑/展示 2026-08-26（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[LangGraph 记忆说明](https://docs.langchain.com/oss/python/concepts/memory)、[RegenHarness 原论文](https://arxiv.org/abs/2609.27612)。

</details>

<details class="qa" id="q51">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q51</b> · Agent 工具失败时怎样维护状态、分类错误并决定是否重试？</summary>

**答**：先记录实际已发生的操作及当前状态。连接超时等暂态故障可在预算内退避重试；参数或权限错误应先修正条件；副作用是否发生不明时先查询确认。写操作采用请求标识和去重机制，不能保证幂等的动作需要恢复策略，失败记录要进入追踪与回归。

**易错**：超时不代表操作没发生；重复运动或重复写入可能产生额外副作用，不能把全部重试三次当通用容错。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/1d05dbe48b314a81804c2ffdd51ab569)；具身企业 Agent 平台开发岗，非机器人策略算法岗；原帖创建 2026-08-05，编辑/展示 2026-08-26（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[MCP 工具规范](https://modelcontextprotocol.io/specification/2026-07-28/server/tools)、[RegenHarness 原论文](https://arxiv.org/abs/2609.27612)。

</details>

---

## 训练与真机现场

<details class="qa" id="q52">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q52</b> · DDP 在 epoch 中途恢复训练，怎样尽量延续原来的采样顺序？</summary>

**答**：除模型外，保存优化器、调度器、随机数、训练步与梯度累积状态，以及各 rank 的 sampler／dataset／DataLoader 进度。分片、种子、shuffle epoch 和数据版本必须对应。可用 StatefulDataLoader 保存迭代状态，但仍需各 rank 协调；恢复后按 sampler 的补齐／丢尾规则核对样本 ID。

**易错**：只保存 batch 下标或调用 set_epoch 不够；worker 预取、随机增强、world size 改动都会影响复现，不能无条件保证逐位一致，也要区分预期的补齐重复与异常重放。

**题源**：[公开面经原帖](https://www.nowcoder.com/feed/main/detail/0f6cc57190264448bf1647dc36de4622)；具身企业通用大模型后训练实习岗，非 VLA 策略后训练专项；原帖创建 2026-02-10（公开 HTML 结构化记录核实）；面试年份未核，属旧帖补缺，非本季度面经证明。

**参考资料**：[TorchData StatefulDataLoader](https://github.com/meta-pytorch/data/blob/main/torchdata/stateful_dataloader/README.md)。

</details>

<details class="qa" id="q53">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q53</b> · 机器人运行中一只机械臂突然不动，怎样逐层定位？</summary>

**答**：先确认现场安全并保存故障时刻日志；从急停、安全状态、电源和驱动报警查起，再查总线链路、设备状态与周期数据。沿命令生成、发送、驱动接收、实际反馈逐层比对，检查是否限位、超时或保护触发。用同一时间线关联其他关节和传感器，定位第一处异常。

**易错**：模型还在输出不证明命令已到驱动；盲目重启会丢失现场，也可能使尚未结束的命令重新生效。

**题源**：[公开面经原帖](https://ac.nowcoder.com/discuss/1710893?type=0)；机器人软件工程岗；原帖为真机现场排查；原帖创建 2026-10-14（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[Beckhoff 诊断说明（TwinCAT 示例）](https://infosys.beckhoff.com/content/1033/tcsystemmanager/1089009035.html)、[ROS 2 实时系统设计](https://design.ros2.org/articles/realtime_background.html)。

</details>

<details class="qa" id="q54">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q54</b> · 相机偶发丢帧或没有图像，怎样区分采集、通信和处理故障？</summary>

**答**：沿相机采集、驱动缓冲、编码传输、订阅回调到推理消费逐段测帧号、时间戳、频率与队列积压。先看原始流是否存在，再核对带宽、CPU/GPU 负载、复制和解码开销，以及 ROS 2 QoS 是否兼容。区分采集时间与到达时间，回放复现并关联控制异常。

**易错**：增大缓存可能只把丢帧变成更大延迟；收到旧图不等于拥有当前观测，重传可靠性也不等于实时性。

**题源**：[公开面经原帖](https://ac.nowcoder.com/discuss/1710893?type=0)；机器人软件工程岗；原帖为相机链路与同步排查；原帖创建 2026-10-14（公开 HTML 结构化记录核实）；面试年份未核。

**参考资料**：[ROS 2 QoS 设计](https://design.ros2.org/articles/qos.html)。

</details>

---

## 延伸阅读

<span id="f01"></span><span id="f02"></span><span id="f03"></span><span id="f04"></span><span id="f05"></span><span id="f06"></span><span id="f07"></span><span id="f08"></span>

[Jev、Astra、具身 Agent、Harness 与 RSI](appendix_agents.html)

## 备选题

<details class="qa" id="n1">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N1</b> · ONNX 模型导出常见坑：动态 shape / 自定义 op / 控制流？</summary>

**答**：**常见坑**：① **动态 shape**：PyTorch 默认导出固定 shape，VLA 输入 token 数变化 → 加 `dynamic_axes` 参数或 `torch.onnx.export` 时指定动态轴；② **自定义 CUDA op**（如 Flash Attention）：ONNX 不认识自定义算子 → 需注册为 custom op 或替换为 ONNX 原生 attention；③ **Python 控制流**（if/for）：`torch.jit.script` 要求显式类型，动态分支需改写；④ **int64 索引**：部分 ONNX runtime 不支持 int64 → 转 int32。

**排查工具**：`onnxruntime.InferenceSession` 验证导出模型；`Netron` 可视化计算图。

**易错**：不要假设 PyTorch → ONNX → TensorRT 一气呵成；每个转换步骤都可能有算子不兼容，需要逐步验证。

</details>

<details class="qa" id="n2">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N2</b> · 机器人 CI/CD：如何为策略代码建立自动化测试与发布流程？</summary>

**答**：**核心挑战**：策略测试需要物理环境，单测无法覆盖真机行为。

**分层测试**：① **单元测试**：策略网络 forward/inference shape 检查（pytest）；② **仿真回归测试**：用 Isaac Lab / MuJoCo 跑固定场景，成功率回归（> baseline × 0.9）；③ **端到端仿真 rollout**：提交 PR 时自动在仿真器中跑 10 次评估；④ **人工真机验收**：重大版本才跑真机（成本高）。

**发布流程**：模型版本控制（W&B / MLflow）→ 量化（TensorRT）→ 灰度部署（先 1 台，再 N 台）→ 监控 rollback 指标（任务成功率 / 急停次数）。

**易错**：策略测试不能完全替代真机验证；仿真 CI 是必要条件，不是充分条件。

</details>

<details class="qa" id="n3">
<summary><span class="lv lv-l2">L2</span> <span class="freq" title="旧版记录 2 次，本轮未复核">历史低频·待核</span> <b>N3</b> · 开源贡献与 PR 流程：在具身智能开源项目中如何快速做出有价值的贡献？</summary>

**答**：先选一个能复现的问题，例如示例缺少一项依赖、某种输入会报错，或一段说明与实际行为不符。查看项目的贡献指南和已有讨论，避免重复修改。提交时说明使用环境、复现步骤、改动原因和验证结果。涉及接口或算法行为的大改动，可以先与维护者讨论。

**易错**：不要直接提我能实现 X 大功能 PR，先问 maintainer 是否在路线图上；避免重复造轮子。

</details>

---

## 手撕代码

<details class="qa qa-handcoding" id="h01">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×8</span> <b>✍ H01</b> · 手撕数值稳定 softmax</summary>

**考察点**：减 max 防 `exp` 溢出；`keepdim=True` 保证 broadcast 正确；float32 仍可能极端 -inf 输入致除零。

**实现**：

```python
import torch

def softmax_stable(x, dim=-1):
    # 减 max 后所有元素 ≤ 0，exp 不会上溢
    x_max = x.max(dim=dim, keepdim=True).values
    exp_x = (x - x_max).exp()
    # keepdim=True 让 sum 形状与 exp_x 可广播
    return exp_x / exp_x.sum(dim=dim, keepdim=True)
```

**易错**：忘 `keepdim` 致广播错；整行均为负无穷时，减去最大值这一步就会产生 NaN，应在 mask 时先过滤。

</details>

<details class="qa qa-handcoding" id="h02">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>✍ H02</b> · 手撕 LogSumExp / log_softmax</summary>

**考察点**：`log Σ exp(x) = x_max + log Σ exp(x - x_max)`；log_softmax 必须一步算（不要 `log(softmax(x))`）。

**实现**：

```python
import torch

def logsumexp(x, dim=-1):
    x_max = x.max(dim=dim, keepdim=True).values
    # log-sum-exp 标准式：把 max 提出 exp 防上溢
    return x_max.squeeze(dim) + (x - x_max).exp().sum(dim=dim).log()

def log_softmax(x, dim=-1):
    # 等价 x - logsumexp(x)；一步算避免 log(softmax) 在 prob≈0 处 log(0) = -inf
    x_max = x.max(dim=dim, keepdim=True).values
    shifted = x - x_max
    return shifted - shifted.exp().sum(dim=dim, keepdim=True).log()
```

**易错**：用 `log(softmax(x))`；忘 `keepdim` 致广播错；float16 下 LSE 仍可能上溢，应用 float32 中间量。

</details>

<details class="qa qa-handcoding" id="h03">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×7</span> <b>✍ H03</b> · 手撕 cross-entropy（含数值稳定）</summary>

**考察点**：CE = NLL + log_softmax 的组合；padding 用 `ignore_index` 屏蔽；soft label 走另一公式。

**实现**：

```python
import torch
import torch.nn.functional as F

def cross_entropy_hard(logits, target, ignore_index=-100):
    # logits: [B, C]；target: [B]，padding 处填 -100 屏蔽
    log_p = F.log_softmax(logits, dim=-1)        # 一步算，避免 log(softmax)
    nll = -log_p.gather(-1, target.masked_fill(target == ignore_index, 0).unsqueeze(-1)).squeeze(-1)
    mask = (target != ignore_index).float()
    # mean 必须按有效样本数归一，否则 ignore 多时被稀释
    return (nll * mask).sum() / mask.sum().clamp(min=1.0)

def cross_entropy_soft(logits, soft_target):
    # soft_target: [B, C] 概率分布（label smoothing / 蒸馏常用）
    log_p = F.log_softmax(logits, dim=-1)
    return -(soft_target * log_p).sum(-1).mean()
```

**易错**：先 softmax 再 log 数值不稳；padding 未 mask 拉偏 loss；`reduction='mean'` 但分母用 batch 大小（应用有效样本数）。

</details>

<details class="qa qa-handcoding" id="h04">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>✍ H04</b> · 手撕 KL divergence（离散 / 高斯 / forward vs reverse）</summary>

**考察点**：KL 不对称（forward mode-covering / reverse mode-seeking）；高斯闭式；`F.kl_div` 首参约定 `log_q`。

**实现**：

```python
import torch
import torch.nn.functional as F

def kl_discrete(log_p, log_q):
    # 离散 KL(p‖q) = Σ p·(log p - log q)；用 log_prob 入参数值稳
    # p=0 处约定 0·log(0/q)=0；mask 掉 log_p=-inf 项避免 0·inf=NaN
    p = log_p.exp()
    term = p * (log_p - log_q)
    return term.masked_fill(log_p == float('-inf'), 0.0).sum(-1)

def kl_gauss_to_std(mu, logvar):
    # VAE 特例：KL(N(μ,σ²) ‖ N(0,I)) 闭式
    # 0.5 · Σ(μ² + σ² - 1 - log σ²)
    return 0.5 * (mu.pow(2) + logvar.exp() - 1 - logvar).sum(-1)

def kl_via_F(log_q, p_prob):
    # PyTorch 约定：第一参传 log_q，第二参传 p（prob，非 log）
    # 等价 Σ p·(log p - log q)
    return F.kl_div(log_q, p_prob, reduction='batchmean')
```

**易错**：log 用 σ 还是 σ²（差一倍）；`F.kl_div` 首参传 prob 而非 log_prob；forward/reverse 方向反；离散输入 p,q 都用 prob 致 `log(0)`。

</details>

<details class="qa qa-handcoding" id="h05">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×9</span> <b>✍ H05</b> · 手撕 mini-batch 训练循环</summary>

**考察点**：`zero_grad → forward → backward → step` 顺序；梯度累加 + AMP 顺序；推理用 `eval()` + `no_grad()`。

**实现**：

```python
import torch
from torch.cuda.amp import autocast, GradScaler

def train_epoch(model, loader, opt, crit, device, accum=1):
    model.train()
    scaler = GradScaler()
    opt.zero_grad(set_to_none=True)  # set_to_none 比置 0 更省显存
    for i, (x, y) in enumerate(loader):
        x, y = x.to(device), y.to(device)
        with autocast():
            group_size = min(accum, len(loader) - (i // accum) * accum)
            loss = crit(model(x), y) / group_size         # 梯度累加要先除步数
        scaler.scale(loss).backward()                # AMP loss 先 scale 再 backward
        if (i + 1) % accum == 0:
            scaler.step(opt); scaler.update()
            opt.zero_grad(set_to_none=True)          # step 之后清梯度

    # 处理 loader 长度非 accum 整数倍：末尾残余梯度也 step
    if len(loader) % accum != 0:
        scaler.step(opt); scaler.update()
        opt.zero_grad(set_to_none=True)

@torch.no_grad()
def evaluate(model, loader, crit, device):
    model.eval()  # 关 dropout / 停 BN running 更新
    return sum(crit(model(x.to(device)), y.to(device)) for x, y in loader)
```

**易错**：`zero_grad` 漏 → 梯度累加错；忘 `model.eval()` BN/Dropout 异常；`no_grad` 没包显存炸；AMP loss 没 scale。

</details>

<details class="qa qa-handcoding" id="h06">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×4</span> <b>✍ H06</b> · 手撕 warmup + cosine 学习率 schedule</summary>

**考察点**：warmup 防初始 lr 过大；cosine 末期渐降；边界 `t=t_w` 处 lr 必须连续（=lr_max）。

**实现**：

```python
import math
from torch.optim.lr_scheduler import LambdaLR

def warmup_cosine(opt, t_warm, t_total, min_ratio=0.0):
    # t_total 用 step 数而非 epoch（step 粒度更细）
    def lr_lambda(t):
        if t < t_warm:
            # 线性 warmup：t=0 → 0；t=t_warm → 1（边界连续）
            return float(t) / max(1, t_warm)
        # cosine 末期：t=t_warm → 1；t=t_total → min_ratio
        progress = (t - t_warm) / max(1, t_total - t_warm)
        cos = 0.5 * (1.0 + math.cos(math.pi * progress))
        return min_ratio + (1.0 - min_ratio) * cos
    return LambdaLR(opt, lr_lambda)
```

**易错**：`t_warm=0` 致除零；`t_total` 用 epoch 数末期未降到底；warmup 公式从 1 开始致 `t=0` 时 `lr=lr_max`；边界 `t=t_warm` lr 跳变。

</details>

<details class="qa qa-handcoding" id="h07">
<summary><span class="lv lv-l2">L2</span> <span class="freq">🔥×5</span> <b>✍ H07</b> · 手撕 Adam / AdamW 更新规则</summary>

**考察点**：一阶/二阶 momentum + bias correction；AdamW 解耦 weight decay（不混进 momentum）。

**实现**：

```python
import torch

def adamw_step(params, grads, state, lr=1e-3, betas=(0.9, 0.999),
               eps=1e-8, wd=1e-2):
    # state[i] = {'m': ..., 'v': ..., 't': int}；外层维护
    b1, b2 = betas
    for p, g, s in zip(params, grads, state):
        s['t'] += 1
        # 一阶/二阶 momentum 指数滑动
        s['m'].mul_(b1).add_(g, alpha=1 - b1)
        s['v'].mul_(b2).addcmul_(g, g, value=1 - b2)
        # bias correction：消除初期 m,v 偏向 0 的偏置
        m_hat = s['m'] / (1 - b1 ** s['t'])
        v_hat = s['v'] / (1 - b2 ** s['t'])
        # AdamW：weight decay 直接乘 p，不进 m/v
        # （若改为 Adam，把 wd*p 那项加到 g 里、再走主更新即为 L2 正则）
        p.data.mul_(1 - lr * wd).addcdiv_(m_hat, v_hat.sqrt().add_(eps), value=-lr)
```

**易错**：忽略偏差校正会改变初期有效步长，方向取决于两个动量系数；常用系数下第一步通常反而偏大；把 `wd*p` 加到 grad（变 L2 正则非 AdamW）；`v̂` 算根之前没存独立副本，多组 param 共享 buffer 时被破坏。

</details>

<details class="qa qa-handcoding" id="h08">
<summary><span class="lv lv-l1">L1</span> <span class="freq">🔥×3</span> <b>✍ H08</b> · 手撕 dropout（train vs eval + inverted scale）</summary>

**考察点**：train 随机置零并 scale；eval 直接通过；inverted dropout 把 `1/(1-p)` 放训练侧让推理零开销。

**实现**：

```python
import torch
import torch.nn as nn

class Dropout(nn.Module):
    def __init__(self, p=0.5):
        super().__init__()
        assert 0.0 <= p < 1.0
        self.p = p

    def forward(self, x):
        if not self.training or self.p == 0.0:
            return x  # 推理无开销
        # mask ~ Bernoulli(1-p)：保留概率 1-p；用 x.dtype 防 fp16/bf16 被提升
        mask = (torch.rand_like(x) >= self.p).to(x.dtype)
        # inverted dropout：除 (1-p) 让 E[out] = x，无需推理时 scale
        return x * mask / (1.0 - self.p)
```

**易错**：推理还 drop（`F.dropout` 忘传 `training=self.training`）；忘 scale 致 E[out] 不一致；位置放错（残差里 dropout 在 add 之后破坏恒等映射）。

</details>

---
