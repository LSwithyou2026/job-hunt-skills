# Job Hunt Skills — AI 求职全流程自动化 Skill 套件

一套面向 AI Coding Agent（Claude Code / Cursor / Codex / Antigravity 等）的**开源求职全流程 Skill 套件**。

只需往对话框里丢一个 JD（文本、截图或链接），Agent 就会围绕本地 `~/job-hunt/` 单一事实来源（SSOT）工作区，自动串联走完：**JD 解码与面试概率拦截 → 高密度“去 AI 味”简历定制 → 1 页 A4 PDF/PNG 自动排版质检 → 投递台账与漏斗追踪 → 破冰话术/求职信草稿 → 面试逆向 Top 20 题与 STAR+R 模拟演练**。

---

## 核心架构与 5 大 Skill

```mermaid
flowchart LR
    JD["丢入目标 JD"] --> P["job-pipeline<br/>顶层路由 & 语料入库"]
    P --> R["job-resume<br/>JD解码 / 面试概率 / 1页PDF渲染"]
    R -->|"C级(<60分)熔断拦截"| Stop["暂停确认，避免无效投入"]
    R -->|"S/A/B级放行"| T["job-tracker<br/>CSV台账 / 漏斗统计 / 公司背调"]
    T --> O["job-outreach<br/>破冰话术 / 求职信 / 可选Gmail草稿"]
    O --> I["job-interview<br/>Top 20预测题 / 模拟面试 / STAR+R库"]
```

| Skill | 核心能力 | 内置脚本 / 参考资料 |
| :--- | :--- | :--- |
| **`job-pipeline`** | 顶层总控：首次冷启动初始化、丢 JD 一键走完全流程、对话中随时喂新经历自动沉淀入库 | `resources/profile-template.yaml` |
| **`job-resume`** | 剥离 HR 套话解码 JD、0–100 面试概率评分与 Go/No-Go 熔断、STAR/XYZ 改写、去 AI 味铁律、零依赖 Chrome 1 页 A4 PDF+PNG 自动渲染 | `scripts/render_resume.py`<br/>`references/star-xyz-guide.md`<br/>`resources/master-resume-template.md` |
| **`job-tracker`** | 本地 `~/job-hunt/` 工作区管理、CSV 投递状态追踪（自动保留最高阶段 `max_stage`，拒信不失真）、分渠道转化率统计、超期跟进提醒、公司背调 | `scripts/tracker.py`<br/>`references/company-research-checklist.md` |
| **`job-outreach`** | Boss直聘 / 脉脉 / 小红书 / LinkedIn 破冰与内推话术、求职信草稿、可选直连 Gmail 草稿箱（严禁自动发送）、面后感谢信与多 Offer 总包对比谈薪 | `references/templates-and-negotiation.md` |
| **`job-interview`** | 面试备战包 + JD 逆向 Top 20 分级题、一问一答沉浸式模拟面试与 5 维评分、引导式素材深挖、可复用 STAR+R 故事库、面后复盘 | `references/interview-rubric.md` |

---

## 设计亮点

- **单一事实来源（SSOT）**：所有个人资料、主简历、投递记录、故事库全部沉淀在本地 `~/job-hunt/`，跨对话、跨岗位口径一致，无需每次重复喂背景。
- **反虚构与防拷打红线**：严禁编造经历与吹胀技术栈，缺数据用 `[待补充]` 标出并追问；强制清除四字抽象大词（`闭环、赋能、抓手、颗粒度`等）和句尾自夸尾巴，保留真人颗粒感。
- **零第三方 Python 依赖**：`render_resume.py` 和 `tracker.py` 仅使用 Python 3 标准库 + 本地 Chrome/Edge/Chromium Headless（支持 macOS / Windows / Linux），自动尝试 `normal -> compact -> tight` 三档密度适配 1 页 A4。
- **Human-in-the-Loop 安全边界**：邮件默认只生成本地草稿或写入 Gmail 草稿箱，**绝不自动发送**，所有对外话术均由本人核对后再发。

---

## 快速安装

### 方式一：使用 `skills` CLI 一键安装（推荐）

```bash
npx skills add LSwithyou2026/job-hunt-skills
```

### 方式二：手动克隆并复制到你的 Agent Skills 目录

```bash
git clone https://github.com/LSwithyou2026/job-hunt-skills.git

# 通用目录（Antigravity / Codex / OpenCode 等）
mkdir -p ~/.agents/skills
cp -R job-hunt-skills/skills/job-* ~/.agents/skills/

# 如果使用 Claude Code
mkdir -p ~/.claude/skills
cp -R job-hunt-skills/skills/job-* ~/.claude/skills/
```

---

## 3 步快速开始

1. **冷启动初始化**：安装完成后，直接把你现有的旧简历（PDF / Word / 文本）发给 Agent，说一句：
   > “帮我用 `job-pipeline` 初始化求职工作区，把这份简历整理进我的 `profile.yaml` 和主简历库。”
   
   *(也可手动运行 `python3 <skill-dir>/job-tracker/scripts/tracker.py init` 自动生成 `~/job-hunt/` 全套目录与模板。)*

2. **丢一个 JD 一键产出**：把目标岗位 JD 发给 Agent：
   > “帮我走一遍 `job-pipeline`，评估这个岗位并生成 1 页定制简历、建档和打招呼话术。”

3. **后续复利积累**：
   - 随时往对话里丢新项目成果或复盘，Agent 会自动更新 `master-resume.md` 和 `stories.md`；
   - 约到面试后直接说：“帮我准备 XX 公司的一面备战包 / 来一场模拟面试”；
   - 定期让 Agent 跑 `tracker.py stats` 复盘各渠道简历通过率与超期未跟进岗位。

---

## 本地工作区结构（自动生成，不进本仓库）

```text
~/job-hunt/
├── profile.yaml                 # 个人配置底座（联系信息、阶段、模板与草稿配置）
├── master-resume.md             # 全量主简历库
├── tracker.csv                  # 投递进度总表（含 max_stage / match_score / jd_url）
├── assets/
│   └── id-photo.jpg             # 可选：中文简历自动挂载的证件照
├── resumes-pdf/                 # 定制 A4 PDF + PNG 预览图导出目录
├── applications/
│   └── <YYYY-MM-DD>_<公司>_<岗位>/
│       ├── jd.md                # 原始 JD、解码表与面试概率评分
│       ├── resume-tailored.md   # 定向定制简历
│       ├── research.md          # 公司与团队背调
│       ├── outreach.md          # 破冰话术与跟进记录
│       ├── email-draft.md       # 求职邮件正文草稿
│       └── interview-notes.md   # 面试备战与各轮复盘
└── interview-bank/
    └── stories.md               # 可复用 STAR+R 故事库
```

---

## 环境要求

- **Python 3.10+**（无需 `pip install` 任何第三方包）
- **Chrome / Edge / Chromium**（仅 `render_resume.py` 渲染 PDF/PNG 时需要；如浏览器不在默认路径，可设置环境变量 `CHROME_PATH`）

---

## License

[MIT](./LICENSE)
