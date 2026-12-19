---
name: job-outreach
description: >-
  Draft high-response job-search outreach messages (Boss Zhipin, LinkedIn,
  recruiters, referrals), tailored Cover Letters (zh/en), Gmail drafts with
  PDF resume attachments, post-interview thank-you and follow-up notes,
  multi-offer comparison matrices, and salary negotiation scripts. Use this
  skill when the user wants to write greeting messages, request referrals,
  draft cover letters or follow-up emails, save job emails to Gmail drafts,
  compare job offers, or negotiate compensation.
---

# Job Outreach — 沟通文案、求职信、Gmail 草稿直连与 Offer 评估

通用型中英双语求职沟通技能。覆盖从投递破冰、求职邮件一键入 Gmail 草稿箱、面试跟进到多 Offer 对比的全周期文字沟通。

## 共享工作区约定

- **个人配置**：`~/job-hunt/profile.yaml`（**每次执行前先读取**，自动带入联系方式、作品集链接、到岗/出勤信息与 Gmail 草稿配置，减少重复追问）
- **主简历库**：`~/job-hunt/master-resume.md`
- **定制简历 PDF**：`~/job-hunt/resumes-pdf/<对应文件名>.pdf`（建 Gmail 草稿时自动挂载为附件）
- **岗位归档**：`~/job-hunt/applications/<YYYY-MM-DD>_<公司>_<岗位>/outreach.md`（保存已生成的破冰话术、邮件正文与跟进记录）

## 核心原则

1. **拒绝 AI 模板腔与讨好感**：严禁“贵司作为行业领军企业…”或“I am writing to express my keen interest…”等典型模板开场；改用 **具体业务切入点（Personalization Hook）+ 可核验证据（Proof of Work）+ 平等合作口吻**。
2. **短平快 + 低阻力 CTA**：即时通讯场景（Boss直聘/小红书/脉脉/LinkedIn）严格控制篇幅，让对方 5 秒看完、1 句话就能回复。
3. **Human-in-the-Loop 发送前核验**：
   - 所有待发话术中尚未在 `profile.yaml` 确定的变量（如对方称呼、临时调整的到岗时间）必须用 `[需确认：...]` 醒目标出，避免误发。
   - **Gmail 永远默认仅创建草稿（`create-draft`），绝不未经用户明确指令直接发送邮件**，让用户在 Gmail 草稿箱核对正文与 PDF 附件后一键发送。
4. **中英双语与外企兼容**：英文邮件/LinkedIn 站内信保持简洁、直接、结果导向的国际职场风格，拒绝中文直译腔。

## 模式路由

具体模板与参考句式见 [话术模板与谈薪策略参考](./references/templates-and-negotiation.md)。

### 模式 A：破冰打招呼与内推话术

适用渠道：Boss直聘 / 脉脉 / 小红书 / LinkedIn / 猎头 / 校友与前同事内推。
- 根据用户简历 + 目标 JD 提取 **2–3 个最硬核匹配点**。
- 输出 2 个可直接复制的版本（外企/海外渠道提供地道英文版）：
  1. **极简直给版（80–120 字）**：适合 Boss直聘、招聘软件开场。
  2. **专业真诚版（150–220 字）**：适合 LinkedIn、内推人、直达业务负责人。
- 内推场景额外附带一段**“方便内推人直接转发给 HR/面试官的第三人称推荐摘要”**，降低对方帮忙的门槛。

### 模式 B：Cover Letter / 求职邮件 + Gmail 草稿箱直连

支持中英文，采用三段式结构（控制在 250–350 字 / 200–300 词）：
1. **开场钩子**：点明应聘岗位 + 对公司近期业务/产品的具体认可（不写空泛吹捧）。
2. **价值证明**：挑选 2–3 段最契合 JD 痛点的量化成果，附可核验作品集链接。
3. **收尾 CTA**：清晰说明到岗时间/出勤天数、已附简历 PDF，礼貌表达进一步沟通意愿。
- 同时提供 **3 个高打开率的邮件主题（Subject Line）** 供选择。
- **双渠道 2 分钟补刀**：若邮箱来自小红书/脉脉/LinkedIn/内推人，默认额外附带一段 **60 字以内的原平台私信/评论提醒**，供用户发完邮件后 2 分钟补刀提升打开率。

#### 邮件草稿落盘与可选直连 Gmail 草稿箱
当有目标投递邮箱（或用户要求生成求职邮件草稿）时，按以下流程执行：
1. 将最终确认的邮件正文写入 `~/job-hunt/applications/<YYYY-MM-DD>_<公司>_<岗位>/email-draft.md`（使用 UTF-8 写入）。
2. **可选直连 Gmail 草稿箱**（当 `profile.yaml` 配置了 `email_pipeline.provider: gmail` 且当前环境存在 `gmail` CLI 或 Gmail MCP 插件时自动执行；**严禁使用 `send` 直接发送**）：
   ```bash
   gmail mutate create-draft \
     --to "<收件人邮箱>" \
     --subject "<选定邮件主题>" \
     --md \
     --body-file "~/job-hunt/applications/<日期>_<公司>_<岗位>/email-draft.md" \
     --file "~/job-hunt/resumes-pdf/<对应定稿简历>.pdf"
   ```
   - 若用户暂未提供收件人邮箱，先询问收件人地址，或按用户要求先不填 `--to` 创建草稿以便用户在 Gmail 中补填发送。
   - **通用兜底（无 Gmail 插件 / 授权受阻 / 网络失败时）**：直接输出纯文本一键复制块（收件人、主题、正文）与定制 PDF 简历路径，不阻塞投递。
3. 若成功写入草稿箱，返回 Draft ID、收件人、主题与已挂载的 PDF 文件名，提醒用户核对后一键发送。

### 模式 C：面试后感谢信与进度跟进

- **24 小时感谢信**：回顾面试中聊到的 1 个具体业务问题或共识，补充 1 条高价值延伸思考（或补救面试时没答好的点），强化记忆点；支持一键存入 Gmail 草稿箱。
- **礼貌催进度话术**：提供“面试后 5–7 个工作日首次跟进”与“已有其他 Offer 推进时的温和加急话术”，既展示抢手度又不显得逼迫。

### 模式 D：多 Offer 对比与基础谈薪参考

1. **总包（Total Comp）标准化拆解**：把不同 Offer 拆成可比口径（固定现金 + 浮动绩效 + 签字费 + 股票/期权 + 房补/餐补/公积金 + 隐性成本如通勤/工时）。
2. **加权决策矩阵**：结合用户现阶段核心诉求（现金流、平台背书、业务成长、团队氛围、WLB、城市发展）打分，给出清晰的权衡建议与风险提示。
3. **谈薪基础方案与逐字稿**：按需明确目标价、底线价、可置换条款，以及常见压价回应参考。
