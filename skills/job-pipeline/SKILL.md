---
name: job-pipeline
description: >-
  Top-level end-to-end job application pipeline router that orchestrates
  job-resume, job-tracker, job-outreach (including Gmail draft creation with
  PDF attachment), and job-interview, plus structured corpus ingestion into
  ~/job-hunt/. Use this skill when the user drops a JD for full end-to-end
  processing, wants a one-shot application package, or feeds new personal
  profile data / project corpus to persist across all job skills.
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

## 模式零：首次冷启动初始化（新用户开箱即用）

当检测到 `~/job-hunt/profile.yaml` 或 `~/job-hunt/master-resume.md` 尚不存在（或用户首次使用、直接丢来一份旧简历 PDF/Word/文本）时，优先引导完成初始化：
1. 运行 `job-tracker` 目录下的 `scripts/tracker.py init`，一键创建 `~/job-hunt/` 完整工作区（含 `profile.yaml`、`master-resume.md`、`tracker.csv`、`resumes-pdf/`、`assets/`、`applications/`、`interview-bank/stories.md`）。
2. 若用户提供了旧简历或自我介绍，自动解析提取信息填充 `~/job-hunt/profile.yaml`（含候选人阶段 `intern / new_grad / experienced`、联系信息、目标方向与页数偏好）和 `~/job-hunt/master-resume.md`；缺失字段用 `[待补充]` 标出并集中确认一次。
3. 提醒用户（可选）：若投递国内中文岗需要证件照，可将照片放至 `~/job-hunt/assets/id-photo.jpg`。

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
