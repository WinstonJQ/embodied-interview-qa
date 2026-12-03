# 具身智能高频面试题库

从真实的公开面经中梳理具身智能的高频考点，并补充相关知识和常见追问。每题附参考答案和易错提醒，方便复习和自测。

[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live-2ea44f?logo=github)](https://winstonjq.github.io/embodied-interview-qa/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/WinstonJQ/embodied-interview-qa/pulls)
[![Stars](https://img.shields.io/github/stars/WinstonJQ/embodied-interview-qa?style=social)](https://github.com/WinstonJQ/embodied-interview-qa/stargazers)

---

## 📖 在线阅读

**👉 <https://winstonjq.github.io/embodied-interview-qa/>**

题目默认折叠，点击后展开答案，电脑和手机都可以阅读。

**News（最近更新）**：第三卷补充了 [System 0／1／2 的定义与协作方式](docs/interviews/03_vla_il.html#q43)；第九卷新增了[具身智能领域常见 Benchmark](docs/interviews/09_benchmarks.html)，介绍各基准的任务、特点和评测方法。

下方截图为历史界面示例，题目与统计以在线题库为准。

### 🖥️ 桌面端预览

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <img src="images/computer_page_overview_01.png" alt="桌面端主册上半"><br>
      <sub><em>首页 · 标题与目录</em></sub>
    </td>
    <td width="33%" align="center" valign="top">
      <img src="images/computer_page_overview_02.png" alt="桌面端主册下半"><br>
      <sub><em>首页 · 使用说明</em></sub>
    </td>
    <td width="33%" align="center" valign="top">
      <img src="images/computer_page_overview_03.png" alt="桌面端卷子页"><br>
      <sub><em>分卷页面 · 目录与返回链接</em></sub>
    </td>
  </tr>
</table>

### 📱 手机端预览

先尝试回答，再展开答案核对，方便边读边自测。

<table>
  <tr>
    <td width="33%" align="center" valign="top">
      <img src="images/mobile_page_overview_01.jpeg" alt="手机端主册"><br>
      <sub><em>手机端主册 · 浏览器直接打开 · 无需 app</em></sub>
    </td>
    <td width="33%" align="center" valign="top">
      <img src="images/mobile_page_overview_02.jpeg" alt="题目折叠态"><br>
      <sub><em>默认折叠 · 只看题目 · 自己先想答案</em></sub>
    </td>
    <td width="33%" align="center" valign="top">
      <img src="images/mobile_page_overview_03.jpeg" alt="题目展开态"><br>
      <sub><em>点开看答案 · 含表格、易错点</em></sub>
    </td>
  </tr>
</table>

---

## 目录

| 卷 | 内容 | 题数 | 介绍 |
|---|---|---:|---|
| 卷一 | [基础知识](docs/interviews/01_basics.html) | 58 | 复习深度学习、强化学习和机器人学的基本概念。 |
| 卷二 | [强化学习算法](docs/interviews/02_rl_algo.html) | 53 | 介绍 PPO、SAC、离线强化学习等算法的原理、区别和使用场景。 |
| 卷三 | [VLA 与模仿学习](docs/interviews/03_vla_il.html) | 80 | 从行为克隆到 VLA，整理动作生成、快慢系统，以及训练和真机部署中的常见问题。 |
| 卷四 | [世界模型与仿真迁移](docs/interviews/04_world_sim.html) | 35 | 介绍世界模型如何帮助机器人学习，以及仿真与真机之间的差异该怎样处理。 |
| 卷五 | [工程实践](docs/interviews/05_engineering.html) | 65 | 整理推理部署、多卡训练、数据采集和机器人运行故障的排查方法。 |
| 卷六 | [运动控制与遥操作](docs/interviews/06_legged_control.html) | 58 | 介绍人形和四足机器人的运动控制、全身协调与遥操作。 |
| 卷七 | [感知、定位与导航](docs/interviews/07_perception_nav.html) | 70 | 复习三维感知、定位建图和视觉语言导航，理解机器人如何定位和寻找目标。 |
| 卷八 | [代码题与系统设计](docs/interviews/08_coding_systemdesign.html) | 40 | 收录常见算法代码题，以及训练流程、推理服务和机器人系统的设计题。 |
| 卷九 | [具身智能领域常见 Benchmark](docs/interviews/09_benchmarks.html) | 18 | 介绍 LIBERO、RoboTwin 等常见 Benchmark 的任务和特点，以及如何选择基准、比较评测结果和排查复现问题。 |
| 附录 | [大模型控制机器人与具身 Agent](docs/interviews/appendix_agents.html) | 8 | 讨论大模型如何控制机器人，以及具身 Agent、Harness 和 RSI 的相关方法。 |

共 485 道问答，其中包含 84 道手撕题。

---

## 更新记录

- **2026-12-03**：修订卷三 Q43，明确 System 0／1／2 的定义、输入输出与功能边界，并将未核的旧频次改为待核；新增 3 道分层协作专题问答。新增[卷九 · 具身智能领域常见 Benchmark](docs/interviews/09_benchmarks.html)共 18 题，介绍 6 类基准及通用实验方法。21 道新题均为专题补充·非面经，不计面经频次。
- **2026-10-19**：新增 18 道有公开题源的低频实录，修订 47 道旧答案；新增[附录 · 大模型控制机器人与具身 Agent](docs/interviews/appendix_agents.html)，收录 Jev／RoboJEV、Astra＋VLA、具身 Agent／Harness 与 RSI 等 8 道非面经学习题，并纠正部分历史频次展示。
- **2026-07-11**：参考 CSDN 帖《具身智能VLA面经总结（小鸡毛版）》及近期 VLA 面经趋势，补充数据链路、时间同步、真机排障、LoRA / PEFT、Flow Matching 等更贴近近期面试的问题。
- **2026-06-06**：修复 Markdown 到 HTML 的公式与表格转义问题，保证变量、公式和表格能稳定渲染。
- **2026-05-22**：补齐八卷主体内容，并加入手撕代码题，覆盖深度学习、强化学习、VLA / IL、工程部署、感知导航和系统设计。
- **2026-05-21**：重构为多卷面试题库，参考牛客、知乎、CSDN、GitHub 公开面经等来源，合并同义题，优先整理反复出现的考点。
- **2026-05-20**：项目初始化，开始从公开面经与学习资料中整理具身智能面试知识框架。

---

## 阅读方式

题目默认折叠，点击后显示答案。代码题保留关键实现，普通问答附易错提醒。有公开题源或参考资料的题目，会在答案下方列出链接。

---

## 使用建议

1. **首次浏览**：直接点开[在线题库](https://winstonjq.github.io/embodied-interview-qa/)，挑你最关心的方向（VLA / RL / 工程落地……）
2. **复习顺序**：按 L1 → L2 → L3，再结合自己的薄弱环节安排顺序
3. **手机阅读**：直接在浏览器打开，点击题目展开答案
4. **考前复习**：结合易错提醒，回顾做过的题

---

## 构建思想

借鉴 [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) 的自动化研究思路，让不同模型家族分工起草、交叉审稿，结合代码与排版检查，反复修订后发布。

```mermaid
flowchart TD
    A["公开面经与一手资料"] --> B["选题与起草"]
    B --> C["跨模型独立审稿"]
    C -->|修改意见| B
    C -->|通过| D["代码与排版检查"]
    D -->|需修订| B
    D -->|通过| E["生成网页并发布"]
```

---

## 支持与反馈

如果题库对你有帮助，欢迎点 Star，或分享给有需要的同学。

如果你在面试中遇到相关问题，欢迎通过 [Issue](https://github.com/WinstonJQ/embodied-interview-qa/issues) 补充原题和题源。

---

## 贡献

发现答案错误、有新题补充或对某条结论有疑问，欢迎 [开 Issue](https://github.com/WinstonJQ/embodied-interview-qa/issues) 或 [提 PR](https://github.com/WinstonJQ/embodied-interview-qa/pulls)。

**贡献新题的简单格式**（在对应卷的 Markdown 末尾追加即可）：

````markdown
<details class="qa" id="qxx">
<summary><span class="lv lv-l2">L2</span> <span class="freq">低频实录·1源</span> <b>Q??</b> · 你的题目？</summary>

**答**：精简答案（≤350 字）。

**易错**：一句话点关键陷阱。

**题源与参考资料**：[原始面经](原帖链接)，公司与岗位，面试日期；年份不明时明确注明。另列核答案所用论文或官方文档。

</details>
````

或者直接在 issue 里描述题目 + 来源（哪个平台 / 帖子链接），维护者负责合并到对应卷。

**贡献题源要求**：提供能读取正文、定位具体原问的原始公开面经。汇编或 GitHub 列表应追溯原帖；教程、招聘要求与论文不能计面经频次。自行补充的题目应注明专题补充，不标面经频次。

---

## 致谢

HTML 渲染脚本参考 [ARIS · Auto-claude-code-research-in-sleep](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep)。

---

## License

[MIT](LICENSE)，可按许可证使用、修改和再分发。

引用题库内容时，请保留许可证要求的版权声明。

