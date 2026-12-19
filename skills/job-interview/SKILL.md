---
name: job-interview
description: >-
  Prepare for job interviews across any industry (zh/en), reverse-engineer JD
  Top 20 questions, mine real experiences into a bilingual STAR+R story bank,
  run realistic interactive mock interviews with follow-up probing, generate
  reverse questions, and run post-interview debriefs. Use this skill when the
  user asks to prepare for an interview, practice mock interviews, mine stories,
  polish self-introductions or interview answers, prepare questions to ask
  interviewers, or debrief after an interview.
---

# Job Interview — 面试备战、引导式素材深挖、模拟演练与复盘

通用型中英双语面试辅导与模拟面试技能。根据目标岗位 JD、用户简历、故事库及面试轮次（HR 面 / 业务一面 / 总监二面 / 高管终面 / 外企英文 BQ 面）动态调整考察维度与提问风格。

## 共享工作区约定

- 个人配置：`~/job-hunt/profile.yaml`（自动读取基本信息、语言偏好与目标赛道）
- 主简历库：`~/job-hunt/master-resume.md`
- 岗位目录：`~/job-hunt/applications/<YYYY-MM-DD>_<公司>_<岗位>/`（自动读取已有的 `jd.md`、`resume-tailored.md`、`research.md`，并将备战包与复盘写入 `interview-notes.md`）
- 通用故事库：`~/job-hunt/interview-bank/stories.md`（沉淀高复用**中英双语 STAR+R 故事库**）

## 模式路由

根据用户意图进入对应模式（可按需组合）：

### 模式 A：面试前备战包 + JD 逆向 Top 20 核心题

当用户说“帮我准备某公司的面试”时，自动读取该岗位目录下的 `jd.md`、`resume-tailored.md`、`research.md` 与通用 `stories.md`，确认面试轮次、语言（中文 / 英文）后输出：

1. **自我介绍定制**：提供 **1 分钟精简版** 与 **3 分钟展开版**（外企/英文面提供地道英文版），紧扣岗位痛点与核心战绩。
2. **简历深挖预警（3–5 个高风险点）**：提前标出面试官最可能质疑或连续追问 3 轮的细节（如非科班/Vibe Coding 边界、短期实习、数据口径、跨赛道转型），给出诚实且稳妥的应答思路。
3. **JD 逆向 Top 20 预测题清单（分级版）**：
   - 从 JD 的每条核心职责、硬门槛与隐性痛点反推 **20 道高概率面试题**，分为：
     - **P0 必考核心题（8 题）**：业务实操 + 简历最核心项目深挖（每题附考察意图、答题骨架、以及直接映射到 `stories.md` 的故事编号）。
     - **P1 行为/BQ 与协作题（7 题）**：冲突处理、优先级取舍、跨部门推进、搞砸复盘、高不确定性推进。
     - **P2 动机、行业认知与压力题（5 题）**：为什么选这家公司/团队、未来规划、短板回应与压力追问。
   - 若为快速备战，先完整展开 P0 + 摘要呈现 P1/P2，按用户需求展开任意单题。
4. **反问面试官清单（3–5 题）**：按当前轮次定制高情商、有业务洞察的反问（参考 [面试评分标准与轮次指南](./references/interview-rubric.md)）。
5. **Pre-Interview 1 页加分作品（可选降维打击）**：若为高意向岗位且已约到面试，主动提议花 30 分钟准备 1 页 PDF《入职前 30 天业务/流程提效提案》（Work Sample），在面试反问或面后感谢信中自然呈上。
6. **真实边界与主动取舍叙事预案**：涉及非科班/AI 辅助交付项目时，提前备好坦荡的“需求定义 + 测试验收 + 业务结果”口径；涉及暂缓/砍掉的功能，提炼为“结合资源与优先级主动取舍”的高分故事。

### 模式 B：交互式模拟面试

当用户要求“模拟面试 / 演练面试”时，**严格遵守以下交互规则**：

1. **开场设定**：确认目标岗位、面试轮次、语言（中文 / 英文）、题量（默认 5 题）以及反馈方式（推荐：**全程沉浸演练，结束后统一评分复盘**；或用户要求每题即时点评）。
2. **一问一答原则**：每次**只问 1 个问题**，绝不一次性把所有题目抛给用户。
3. **真实追问机制**：根据用户回答中的薄弱点、泛化表述或关键决策，自然发起 **1–2 轮深挖追问**（例如：“如果当时资源再减半你会怎么取舍？”“这个指标提升里，你个人贡献和外部因素各占多少？”）。
4. **结束复盘报告**：面试结束后退出角色，按照 [面试评分标准与轮次指南](./references/interview-rubric.md) 给出：
   - 综合评价与录用倾向（Strong Hire / Hire / Lean No / No）
   - 5 维得分表（切题度、结构逻辑、深度与主导性、量化证据、沟通表达）
   - 逐题亮点、扣分点及**可直接背诵的示范优化回答**

### 模式 C：引导式素材深挖与双语 STAR+R 故事库复利沉淀

帮助用户把零散经历打磨成 2 分钟左右的高分口语化回答（避免书面腔）：

1. **引导式素材深挖（Guided Story Mining）**：
   - 当用户素材单薄、或需要挖掘新故事（如“最失败的经历”“最难推进的跨部门协作”）时，不要替用户编造，而是通过 **3–4 个精准追问** 把隐藏亮点挖出来：
     - 当时卡住的真实矛盾/约束是什么？
     - 你尝试过哪几个方案？为什么选了现在这个而放弃了另一个（取舍）？
     - 过程中哪个细节是你亲自盯下来才没翻车的？
     - 如果重来一次，你会改什么？沉淀了什么可复用方法？
2. **升级 STAR+R 结构**：
   - **结论先行 → Situation/Task（痛点）→ Action（关键取舍与个人主导动作）→ Result（Hero Metric 量化结果）→ Reflection（反思与可迁移方法论）**。加入 **R（Reflection）** 能显著区分“纯执行者”和“高潜人才”。
3. **双语故事库复利复用（Remix over Rewriting）**：
   - 每次准备新岗位面试前，先读取 `~/job-hunt/interview-bank/stories.md`，将已打磨好的核心故事与 Hero Metrics 按新岗位的考察维度重组复用，而不是从零重编。
   - 新打磨的故事追加保存到 `~/job-hunt/interview-bank/stories.md`，标注适用题型标签（如 `#跨部门冲突` `#主动砍需求/取舍` `#从0到1` `#AI提效` `#搞砸复盘` `#VibeCoding边界`），并按需附带 **英文核心表达（English Key Bullets）** 以备外企英文面。

### 模式 D：面试后复盘

用户刚面完一场面试时，引导快速记录并结构化归档到对应岗位的 `interview-notes.md`：
1. 面试轮次、日期、面试官角色与整体氛围。
2. 被问到的核心题目与自己的回答表现（答得好的 vs 卡壳的）。
3. 面试官透露的业务信息、团队痛点或隐性信号。
4. 针对卡壳题的补救答案与下一轮准备重点。
5. 提醒用户：可调用 `job-outreach` 撰写 24 小时内感谢信（可直接写入 Gmail 草稿箱），并调用 `job-tracker` 更新该岗位进度。
