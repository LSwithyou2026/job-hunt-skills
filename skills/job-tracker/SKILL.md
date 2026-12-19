---
name: job-tracker
description: >-
  Initialize and manage a local job-search workspace, log and update job
  applications in a structured CSV tracker, analyze application funnel
  conversion metrics and stale follow-ups, and conduct structured company/team
  background research. Use this skill when the user wants to track job
  applications, log a new submission or interview stage, review job-search
  progress, organize job-hunt files, or research a target company before
  applying or interviewing.
---

# Job Tracker — 投递追踪、求职工作区管理与公司背调

管理求职全流程的数据与资料中枢。通过本地结构化工作区（默认 `~/job-hunt/`）与配套脚本，追踪每一次投递的状态变化、复盘求职漏斗，并对目标公司开展系统背调。

## 共享工作区结构

默认根目录为 `~/job-hunt/`（可通过 `--root` 参数自定义）：

```text
~/job-hunt/
├── profile.yaml                              # 个人配置底座（联系信息、偏好、模板与草稿配置）
├── master-resume.md                          # 全量主简历库（供 job-resume / job-interview 共用）
├── master-resume-public.md                   # 对外脱敏版主简历（可选）
├── tracker.csv                               # 投递进度总表
├── assets/
│   └── id-photo.jpg                          # 证件照（中文简历可选自动挂载）
├── resumes-pdf/                              # 定制 1 页 A4 PDF + PNG 预览图导出目录
├── applications/
│   └── <YYYY-MM-DD>_<公司>_<岗位>/
│       ├── jd.md                             # 岗位 JD 与拆解
│       ├── resume-tailored.md                # 定向定制简历
│       ├── research.md                       # 公司与业务背调报告
│       ├── outreach.md                       # 沟通话术与谈薪记录
│       ├── email-draft.md                    # 求职邮件正文草稿
│       └── interview-notes.md                # 各轮面经与复盘
└── interview-bank/
    └── stories.md                            # 可复用 STAR+R 故事库
```

## 投递状态约定（Status）

统一使用以下标准状态，便于漏斗统计：
- `wishlist`（收藏/待投）
- `applied`（已投递）
- `screening`（简历通过/HR初筛）
- `interview`（业务面试中）
- `final`（终面/审批中）
- `offer`（已拿 Offer）
- `rejected`（已挂/淘汰）
- `withdrawn`（主动放弃）

## 模式路由

### 模式 A：初始化工作区与记录/更新投递

使用内置脚本 [tracker.py](./scripts/tracker.py)（位于当前 `job-tracker` skill 目录下的 `scripts/tracker.py`）安全读写 `tracker.csv` 并自动创建对应岗位文件夹（切勿手动拼接破坏 CSV 格式）：

1. **首次初始化工作区**（自动创建目录、`tracker.csv`、`profile.yaml`、`master-resume.md`、`stories.md`）：
   ```bash
   python3 <job-tracker-skill-dir>/scripts/tracker.py init
   ```
2. **新增一条投递记录**（自动生成独立岗位目录，支持记录匹配分与 JD 链接）：
   ```bash
   python3 <job-tracker-skill-dir>/scripts/tracker.py add \
     --company "公司名" \
     --role "岗位名" \
     --channel "Boss直聘/官网/内推/猎头" \
     --status applied \
     --match-score "A(82)" \
     --jd-url "https://..." \
     --salary "25k-35k" \
     --next-action "3天后跟进HR" \
     --notes "内推人张三"
   ```
3. **更新投递状态或备注**（自动保留到达过的最高阶段 `max_stage`，避免后续被拒覆盖真实转化率）：
   ```bash
   python3 <job-tracker-skill-dir>/scripts/tracker.py update \
     --id 1 \
     --status interview \
     --next-action "周四15:00业务一面" \
     --notes "HR面通过，重点问项目管理"
   ```
4. **查看投递列表**（可按状态筛选）：
   ```bash
   python3 <job-tracker-skill-dir>/scripts/tracker.py list
   python3 <job-tracker-skill-dir>/scripts/tracker.py list --status interview
   ```

每次新增或更新后，向用户确认已写入的记录摘要及对应岗位文件夹路径。

### 模式 B：求职漏斗分析与跟进提醒

运行统计命令并结合数据给出可执行的策略建议：

```bash
python3 <job-tracker-skill-dir>/scripts/tracker.py stats --stale-days 7
```

基于统计结果，向用户指出：
- **简历通过率偏低**（如 `< 15%`）：建议用 `job-resume` 重构简历匹配度、核查渠道质量或调整投递梯度。
- **一面通过率偏低**：建议用 `job-interview` 做模拟面试与 STAR 案例打磨。
- **超期未动岗位（Stale）**：列出超过 7 天无进展的活跃投递，建议用 `job-outreach` 发送礼貌跟进话术或清理归档。

### 模式 C：目标公司与岗位背调

当用户说“帮我调研一下 XX 公司 / 帮我做个公司背调”时：
1. 参考 [公司背调清单](./references/company-research-checklist.md) 确定调研维度。
2. 结合联网搜索收集公开信息，区分**已核实事实**与**待面试验证的推测**，切勿臆造财务数据或内部八卦。
3. 输出结构化背调简报，并在结尾列出 **3 个专门针对该公司近期动态的面试反问问题**。
4. 若对应岗位目录已存在，将背调报告保存至该目录下的 `research.md`。
