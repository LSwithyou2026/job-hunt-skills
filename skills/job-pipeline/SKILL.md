---
name: job-pipeline
description: >-
  Top-level end-to-end job application pipeline router that orchestrates
  job-resume, job-tracker, job-outreach (including optional Gmail draft
  creation with PDF attachment), and job-interview, plus interactive first-time
  user onboarding and structured corpus ingestion into ~/job-hunt/. Use this
  skill when the user first installs the job skills and asks how to get
  started/set up, drops a JD for full end-to-end processing, wants a one-shot
  application package, or feeds new personal profile data / project corpus to
  persist across all job skills.
---

# Job Pipeline — 求职全流程顶层路由与语料入库中枢

将 `job-resume`、`job-tracker`、`job-outreach`（可选直连邮件草稿箱）、`job-interview` 串联为一条**高速度、高质量、口径稳定统一**的自动化流水线。支持中文国内岗与英文外企岗双语无缝切换，从拿到 JD 开始覆盖投递到面试全链路。

## 共享工作区与单一事实来源（SSOT）

- `~/job-hunt/profile.yaml`：固定资产（证件照、模板、命名规范、联系方式、到岗偏好、中英照片策略、邮件草稿配置；模板见 [profile-template.yaml](./resources/profile-template.yaml)）
- `~/job-hunt/master-resume.md`：全量主简历库（内部防拷打版）
- `~/job-hunt/master-resume-public.md`：脱敏对外版
- `~/job-hunt/tracker.csv`：投递状态总表
- `~/job-hunt/resumes-pdf/`：1 页 A4 定制 PDF + PNG 预览图专属目录
- `~/job-hunt/interview-bank/stories.md`：中英双语 STAR+R 故事库
- `~/job-hunt/applications/<YYYY-MM-DD>_<公司>_<岗位>/`：一岗一目录归档（`jd.md`、`resume-tailored.md`、`research.md`、`outreach.md`、`email-draft.md`、`interview-notes.md`）

## 模式零：新手引导与首次冷启动（开箱即用）

当用户刚装完本套件、问“怎么用 / 帮我初始化 / 开始求职”，或检测到 `~/job-hunt/profile.yaml` / `~/job-hunt/master-resume.md` 尚不存在（或为空模板）时，**不要直接甩术语或让用户自己手改 YAML**，按以下 3 步用大白话带用户走完冷启动：

### Step 1：先用大白话欢迎并亮出菜单（30 秒看懂怎么用）
用简洁友好的话告诉用户这套工具能帮 TA 干嘛，并检查本地 `~/job-hunt/` 是否已初始化：
- **丢旧简历** → 帮你整理成长期复用的个人档案库，以后不用每次重复自我介绍；
- **丢岗位 JD** → 自动打分值不值得投 + 定制 1 页“去 AI 味”PDF 简历 + 自动记台账 + 写好打招呼话术/求职信；
- **约到面试** → 自动出 20 道高频预测题 + 一问一答模拟面试 + 沉淀面试故事库；
- **查进度/做背调** → 统计各渠道通过率、提醒该催进度的岗位、一键做目标公司背调。

### Step 2：一步收齐基础信息（降低门槛）
直接问用户选一种最省事的起步方式：
1. **最省事（推荐）**：直接把现有旧简历（PDF / Word / 文字）发给我，顺便说一句你的目标岗位方向和城市；
2. **还没写简历**：直接口述回答 4 个问题——① 当前阶段（实习 / 应届 / 社招几年）；② 想投什么岗位和城市；③ 最拿得出手的 2–3 段经历；④ 常用邮箱和作品集/主页链接。

拿到信息后，自动执行：
1. 调用 `job-tracker` 目录下的 `scripts/tracker.py init`，建齐 `~/job-hunt/` 全部目录与文件；
2. 自动把提取到的信息写入 `~/job-hunt/profile.yaml`（设置合理的 `stage`、`max_pages`、`email_pipeline.provider`）和 `~/job-hunt/master-resume.md`；
3. 缺失项用 `[待补充]` 标出并集中确认一次；顺便轻声提醒：如果投国内岗想放证件照，把照片丢到 `~/job-hunt/assets/id-photo.jpg` 即可（英文岗默认不放）。

### Step 3：带用户跑通第一单
初始化完成后，直接给用户 3 个“下一步直接这么说就行”的快捷指令示例：
- 👉 **直接投岗**：“发你一个 JD，帮我评估并生成简历和打招呼话术”
- 👉 **准备面试**：“我约了 XX 公司 XX 岗的一面，帮我出备战包 / 模拟面试”
- 👉 **看数据/背调**：“帮我看看投递漏斗数据” 或 “帮我背调一下 XX 公司”

## 模式一：丢一个 JD，一键走完投递流水线

当用户发来目标 JD（文本、截图或链接）并希望快速产出整套投递材料时，按以下阶段顺序执行：

### Stage 0：加载固定资产
读取 `~/job-hunt/profile.yaml` 与 `~/job-hunt/master-resume.md`，自动判定目标语言（`zh` 国内岗 / `en` 外企或英文岗）。

### Stage 1：JD 解码与面试概率拦截（调用 `job-resume`）
- 剥离 HR 套话，输出 JD 解码表 + 面试概率评分（0–100）+ **Go / No-Go 评级**。
- **质量/ROI 熔断**：若评分为 **C 级（<60 分或触发硬门槛红线）**，立即暂停并说明卡点，请用户确认是否仍要投入时间制作简历；若为 **S / A / B 级**，直接推进下一步。

### Stage 2：高密度 1 页简历 + 自动质检出图（调用 `job-resume`）
- 按 `star-xyz-guide.md`（XYZ/STAR + 合法邪修四法则 + 反 AI 味 + 防 3 轮拷打）生成 `resume-tailored.md`。
- 运行 `job-resume` 目录下的 `scripts/render_resume.py`（自动按语言与 `profile.yaml` 决定是否挂载 `~/job-hunt/assets/id-photo.jpg`，自动执行 `normal -> compact -> tight` 1 页 A4 适配与页数硬校验）。
- 查看生成的 PNG 预览图，确保版面饱满、无截断、无溢出。

### Stage 3：自动建档入库（调用 `job-tracker`）
- 调用 `job-tracker` 目录下的 `scripts/tracker.py add`（或 `update`）写入 `tracker.csv`（同步记录匹配分/评级与 JD 链接），把 `jd.md`、`resume-tailored.md` 归档至同一岗位目录。
- 若为 **S 级重点岗**，按需顺手做一版轻背调写入 `research.md`。

### Stage 4：破冰话术 + 求职邮件草稿（调用 `job-outreach`）
- 生成对应渠道的打招呼话术（Boss直聘/内推/LinkedIn）并归档到 `outreach.md`。
- 若 JD 提供了投递邮箱（或用户指定邮件投递），自动撰写求职信写入 `email-draft.md`。若当前环境已配置 `gmail` CLI 或邮件 MCP 插件（且 `profile.yaml` 开启草稿直连），自动创建带 PDF 简历附件的草稿（**严禁直接发送**）；否则直接输出纯文本一键复制块 + PDF 路径，不阻塞投递。

### Stage 5：面试无缝接棒（调用 `job-interview`）
- 当该岗位状态推进至 `screening` / `interview` 时，自动读取该岗位目录下的 `jd.md`、`resume-tailored.md`、`research.md` 与 `stories.md`，生成备战包、JD 逆向 Top 20 题或启动模拟面试。

---

## 模式二：语料与个人信息自动入库（Corpus Ingestion）

当用户向对话中提供新的个人偏好、项目经历、量化数据、作品链接、截图、复盘或踩坑记录时，主动按以下规则沉淀为长期资产（无需每次提醒）：

1. **不变参数 / 偏好**（到岗时间、出勤天数、目标城市/赛道、模板偏好、邮箱/链接变更）→ 更新 `~/job-hunt/profile.yaml`。
2. **新经历 / 新数据 / 新作品** → 按“事实 + 量化 + 可核验路径 + 防拷打边界”提炼后更新 `~/job-hunt/master-resume.md`（同步保持 `master-resume-public.md` 脱敏一致）。
3. **高光决策 / 冲突 / 踩坑反思** → 整理为带标签的双语 STAR+R 卡片，追加至 `~/job-hunt/interview-bank/stories.md`。
4. **每次入库后简要回报**：列出更新了哪些文件、新增/修正了哪些核心事实，以及是否还有缺口需要补充。
