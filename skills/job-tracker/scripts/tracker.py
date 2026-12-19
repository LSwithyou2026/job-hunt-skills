#!/usr/bin/env python3
"""Zero-dependency CLI for managing ~/job-hunt/ workspace and tracker.csv."""

import argparse
import csv
import datetime as dt
import os
import re
import sys
from pathlib import Path

VALID_STATUSES = [
    "wishlist",
    "applied",
    "screening",
    "interview",
    "final",
    "offer",
    "rejected",
    "withdrawn",
]

ACTIVE_STATUSES = {"applied", "screening", "interview", "final"}

STAGE_RANK = {
    "wishlist": 0,
    "applied": 1,
    "screening": 2,
    "interview": 3,
    "final": 4,
    "offer": 5,
}

FIELDNAMES = [
    "id",
    "date",
    "company",
    "role",
    "channel",
    "status",
    "max_stage",
    "match_score",
    "salary_range",
    "next_action",
    "updated_at",
    "folder",
    "jd_url",
    "notes",
]

DEFAULT_PROFILE_TEMPLATE = """# 个人求职固定资产与流水线配置（Single Source of Truth）
# 所有 job-* skill 与脚本在生成简历、写话术、建邮件草稿前优先读取本文件。

candidate:
  name_zh: ""                    # 中文姓名
  name_en: ""                    # 英文名（投递外企/英文岗使用）
  stage: "intern"                # 候选人阶段：intern / new_grad / experienced / lead
  school_zh: ""                  # 毕业/在读院校（中文）
  school_en: ""                  # 院校英文名
  major_zh: ""                   # 专业（中文）
  major_en: ""                   # 专业（英文）
  degree: ""                     # 学历与年级（如：本科大三在读 / 硕士应届 / 3年工作经验）
  graduation: ""                 # 毕业时间，如 "2027.06"
  location: ""                   # 所在城市与办公偏好
  phone: ""
  wechat: ""
  email: ""
  links:
    website: ""
    github: ""
    linkedin: ""

assets:
  id_photo: ~/job-hunt/assets/id-photo.jpg
  master_resume: ~/job-hunt/master-resume.md
  master_resume_public: ~/job-hunt/master-resume-public.md
  resumes_pdf_dir: ~/job-hunt/resumes-pdf
  stories_bank: ~/job-hunt/interview-bank/stories.md
  tracker_csv: ~/job-hunt/tracker.csv

resume_defaults:
  template_zh: modern            # 中文简历默认：modern / classic / editorial
  template_en: classic           # 英文/外企简历默认：classic 极简黑白单栏
  enforce_one_page: true         # 默认严格 1 页 A4；资深社招可改为 false
  max_pages: 1                   # 允许最大页数（1 或 2）
  zh_include_photo: true         # 中文简历默认自动挂载证件照（存在时）
  en_include_photo: false        # 英文简历默认不放照片、不写性别/年龄/出生年份
  filename_pattern_zh: "{name_zh}-{company}_{role}"
  filename_pattern_en: "{name_en}_{company}_{role}"

email_pipeline:
  provider: none                 # 可选：none（纯文本复制） / gmail（已装 Gmail 插件时直连草稿箱）
  default_mode: draft            # 仅创建草稿，绝不自动发送
  attach_pdf_by_default: true

preferences:
  availability: ""               # 到岗时间，如 "可立即到岗" / "1个月内到岗"
  days_per_week: ""              # 实习生出勤天数（社招可留空）
  duration_months: ""            # 实习时长（社招可留空）
  target_cities: []
  target_tracks: []
  open_to_foreign_companies: true
"""


def default_root() -> Path:
    return Path.home() / "job-hunt"


def slugify(text: str) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|\s]+', "-", text.strip())
    cleaned = re.sub(r"-+", "-", cleaned).strip("-")
    return cleaned or "unnamed"


def infer_max_stage(status: str, existing_max: str = "") -> str:
    cur_best = existing_max if existing_max in STAGE_RANK else ""
    if status in STAGE_RANK:
        if not cur_best or STAGE_RANK[status] > STAGE_RANK[cur_best]:
            return status
        return cur_best
    return cur_best or "applied"


def ensure_workspace(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    (root / "applications").mkdir(exist_ok=True)
    (root / "interview-bank").mkdir(exist_ok=True)
    (root / "assets").mkdir(exist_ok=True)
    (root / "resumes-pdf").mkdir(exist_ok=True)

    tracker_path = root / "tracker.csv"
    if not tracker_path.exists():
        with tracker_path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()

    profile_path = root / "profile.yaml"
    if not profile_path.exists():
        profile_path.write_text(DEFAULT_PROFILE_TEMPLATE, encoding="utf-8")

    stories_path = root / "interview-bank" / "stories.md"
    if not stories_path.exists():
        stories_path.write_text(
            "# STAR+R 故事库\n\n> 在此沉淀可复用的高分面试案例（按主题标签分类）。\n",
            encoding="utf-8",
        )

    master_resume = root / "master-resume.md"
    if not master_resume.exists():
        master_resume.write_text(
            "# 主简历库（Master Resume）\n\n> 请在此维护你的全量经历，供 job-resume / job-interview 技能读取。\n",
            encoding="utf-8",
        )

    return tracker_path


def load_rows(tracker_path: Path) -> list[dict[str, str]]:
    if not tracker_path.exists():
        return []
    with tracker_path.open("r", encoding="utf-8", newline="") as f:
        raw_rows = list(csv.DictReader(f))
    normalized: list[dict[str, str]] = []
    for r in raw_rows:
        row = {k: (r.get(k) or "") for k in FIELDNAMES}
        row["max_stage"] = infer_max_stage(row["status"], row["max_stage"])
        normalized.append(row)
    return normalized


def save_rows(tracker_path: Path, rows: list[dict[str, str]]) -> None:
    with tracker_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def cmd_init(args: argparse.Namespace) -> None:
    root = Path(args.root).expanduser()
    tracker_path = ensure_workspace(root)
    print(f"Workspace ready: {root}")
    print(f"Tracker CSV:     {tracker_path}")


def cmd_add(args: argparse.Namespace) -> None:
    root = Path(args.root).expanduser()
    tracker_path = ensure_workspace(root)
    rows = load_rows(tracker_path)

    next_id = max((int(r["id"]) for r in rows if r.get("id", "").isdigit()), default=0) + 1
    today = args.date or dt.date.today().isoformat()
    folder_name = f"{today}_{slugify(args.company)}_{slugify(args.role)}"
    app_dir = root / "applications" / folder_name
    app_dir.mkdir(parents=True, exist_ok=True)

    row = {
        "id": str(next_id),
        "date": today,
        "company": args.company.strip(),
        "role": args.role.strip(),
        "channel": args.channel.strip(),
        "status": args.status,
        "max_stage": infer_max_stage(args.status),
        "match_score": args.match_score.strip(),
        "salary_range": args.salary.strip(),
        "next_action": args.next_action.strip(),
        "updated_at": dt.date.today().isoformat(),
        "folder": str(app_dir),
        "jd_url": args.jd_url.strip(),
        "notes": args.notes.strip(),
    }
    rows.append(row)
    save_rows(tracker_path, rows)

    print(f"Added application #{next_id}: {row['company']} - {row['role']} [{row['status']}]")
    print(f"Folder: {app_dir}")


def cmd_update(args: argparse.Namespace) -> None:
    root = Path(args.root).expanduser()
    tracker_path = root / "tracker.csv"
    if not tracker_path.exists():
        print(f"Tracker not found at {tracker_path}. Run 'init' first.", file=sys.stderr)
        sys.exit(1)

    rows = load_rows(tracker_path)
    target = None
    for row in rows:
        if row["id"] == str(args.id):
            target = row
            break

    if target is None:
        print(f"Application ID #{args.id} not found.", file=sys.stderr)
        sys.exit(1)

    if args.status:
        target["status"] = args.status
        target["max_stage"] = infer_max_stage(args.status, target.get("max_stage", ""))
    if args.match_score is not None:
        target["match_score"] = args.match_score.strip()
    if args.jd_url is not None:
        target["jd_url"] = args.jd_url.strip()
    if args.salary is not None:
        target["salary_range"] = args.salary.strip()
    if args.next_action is not None:
        target["next_action"] = args.next_action.strip()
    if args.notes is not None:
        if args.append_note and target.get("notes"):
            target["notes"] = f"{target['notes']} | {args.notes.strip()}"
        else:
            target["notes"] = args.notes.strip()
    target["updated_at"] = dt.date.today().isoformat()

    save_rows(tracker_path, rows)
    print(
        f"Updated #{target['id']}: {target['company']} - {target['role']} "
        f"[{target['status']}] | Next: {target['next_action'] or '-'}"
    )


def cmd_list(args: argparse.Namespace) -> None:
    root = Path(args.root).expanduser()
    tracker_path = root / "tracker.csv"
    rows = load_rows(tracker_path)

    if args.status:
        rows = [r for r in rows if r["status"] == args.status]

    if not rows:
        print("No applications found.")
        return

    header = f"{'ID':<4} {'Date':<10} {'Status':<10} {'Company':<16} {'Role':<20} {'Next Action'}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(
            f"{r['id']:<4} {r['date']:<10} {r['status']:<10} "
            f"{r['company'][:15]:<16} {r['role'][:19]:<20} {r['next_action']}"
        )


def cmd_stats(args: argparse.Namespace) -> None:
    root = Path(args.root).expanduser()
    tracker_path = root / "tracker.csv"
    rows = load_rows(tracker_path)

    if not rows:
        print("No applications recorded yet.")
        return

    counts = {s: 0 for s in VALID_STATUSES}
    for r in rows:
        st = r.get("status", "")
        counts[st] = counts.get(st, 0) + 1

    submitted_rows = [r for r in rows if r["status"] != "wishlist"]
    submitted = len(submitted_rows)
    reached_screening = sum(
        1 for r in submitted_rows if STAGE_RANK.get(r["max_stage"], 0) >= STAGE_RANK["screening"]
    )
    reached_interview = sum(
        1 for r in submitted_rows if STAGE_RANK.get(r["max_stage"], 0) >= STAGE_RANK["interview"]
    )
    offers = sum(1 for r in submitted_rows if r["max_stage"] == "offer")

    print(f"Total tracked:   {len(rows)} (Submitted: {submitted})")
    for st in VALID_STATUSES:
        if counts[st] > 0:
            print(f"  - {st:<10}: {counts[st]}")

    if submitted > 0:
        print(f"Screening+ rate: {reached_screening / submitted * 100:.1f}% ({reached_screening}/{submitted})")
        print(f"Interview+ rate: {reached_interview / submitted * 100:.1f}% ({reached_interview}/{submitted})")
        print(f"Offer rate:      {offers / submitted * 100:.1f}% ({offers}/{submitted})")

        by_channel: dict[str, list[dict[str, str]]] = {}
        for r in submitted_rows:
            ch = r.get("channel") or "未标注"
            by_channel.setdefault(ch, []).append(r)
        print("\nBy channel (Screening+ / Submitted):")
        for ch, ch_rows in sorted(by_channel.items(), key=lambda x: -len(x[1])):
            ch_prog = sum(
                1 for r in ch_rows if STAGE_RANK.get(r["max_stage"], 0) >= STAGE_RANK["screening"]
            )
            print(f"  - {ch}: {ch_prog}/{len(ch_rows)} ({ch_prog / len(ch_rows) * 100:.1f}%)")

    today = dt.date.today()
    stale = []
    for r in rows:
        if r["status"] not in ACTIVE_STATUSES:
            continue
        try:
            updated = dt.date.fromisoformat(r["updated_at"])
        except ValueError:
            continue
        age = (today - updated).days
        if age >= args.stale_days:
            stale.append((age, r))

    if stale:
        print(f"\nStale active applications (>= {args.stale_days} days without update):")
        for age, r in sorted(stale, key=lambda x: -x[0]):
            print(f"  - #{r['id']} {r['company']} - {r['role']} [{r['status']}] ({age}d ago)")
    else:
        print(f"\nNo stale active applications (>= {args.stale_days} days).")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Job application tracker CLI")
    parser.add_argument("--root", default=str(default_root()), help="Workspace root directory")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="Initialize workspace and tracker.csv")

    p_add = sub.add_parser("add", help="Add a new job application")
    p_add.add_argument("--company", required=True)
    p_add.add_argument("--role", required=True)
    p_add.add_argument("--channel", default="官网")
    p_add.add_argument("--status", choices=VALID_STATUSES, default="applied")
    p_add.add_argument("--match-score", default="", help="Match score/grade, e.g. A(82)")
    p_add.add_argument("--jd-url", default="", help="Original JD link")
    p_add.add_argument("--salary", default="")
    p_add.add_argument("--next-action", default="")
    p_add.add_argument("--notes", default="")
    p_add.add_argument("--date", default="", help="YYYY-MM-DD (default today)")

    p_upd = sub.add_parser("update", help="Update an existing application")
    p_upd.add_argument("--id", required=True)
    p_upd.add_argument("--status", choices=VALID_STATUSES)
    p_upd.add_argument("--match-score")
    p_upd.add_argument("--jd-url")
    p_upd.add_argument("--salary")
    p_upd.add_argument("--next-action")
    p_upd.add_argument("--notes")
    p_upd.add_argument("--append-note", action="store_true")

    p_list = sub.add_parser("list", help="List applications")
    p_list.add_argument("--status", choices=VALID_STATUSES)

    p_stats = sub.add_parser("stats", help="Show funnel metrics and stale follow-ups")
    p_stats.add_argument("--stale-days", type=int, default=7)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    dispatch = {
        "init": cmd_init,
        "add": cmd_add,
        "update": cmd_update,
        "list": cmd_list,
        "stats": cmd_stats,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
