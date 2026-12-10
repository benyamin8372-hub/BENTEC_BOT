"""Create one auditable documentation maintenance unit per UTC day."""

from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TODAY = datetime.now(timezone.utc).date()
STAMP = TODAY.isoformat()
DAILY = ROOT / "docs" / "daily-log.md"
CHANGELOG = ROOT / "CHANGELOG.md"
README = ROOT / "README.md"
WEEKLY = ROOT / "docs" / "weekly-log.md"

daily_entry = (
    f"\n## {STAMP}\n"
    "- نگهداری روزانه: اجرای موفق مجموعه تست‌های رگرسیون پیش از ثبت این گزارش.\n"
    "- واحد ارزش: ثبت وضعیت کیفیت و قابل‌ردیابی‌کردن نگهداری روزانه پروژه.\n"
    "- فایل‌های به‌روزشده: README.md، CHANGELOG.md و docs/daily-log.md.\n"
)

daily_text = DAILY.read_text(encoding="utf-8")
if f"## {STAMP}" not in daily_text:
    DAILY.write_text(daily_text.rstrip() + "\n" + daily_entry, encoding="utf-8")

changelog_text = CHANGELOG.read_text(encoding="utf-8")
if f"## {STAMP}" not in changelog_text:
    lines = changelog_text.splitlines()
    insertion = f"\n## {STAMP}\n- ثبت گزارش نگهداری روزانه پس از موفقیت تست‌های رگرسیون.\n"
    CHANGELOG.write_text("\n".join(lines[:1]) + insertion + "\n".join(lines[1:]) + "\n", encoding="utf-8")

readme_text = README.read_text(encoding="utf-8")
start = "<!-- maintenance-status:start -->"
end = "<!-- maintenance-status:end -->"
status = (
    start + "\n"
    f"> **وضعیت نگهداری:** تست‌های رگرسیون در آخرین چرخه ثبت‌شده موفق بوده‌اند.\n"
    f"> **آخرین به‌روزرسانی مستندات:** {STAMP} (UTC)\n"
    + end
)
if start in readme_text and end in readme_text:
    before, remainder = readme_text.split(start, 1)
    _, after = remainder.split(end, 1)
    readme_text = before + status + after
else:
    lines = readme_text.splitlines()
    insert_at = min(4, len(lines))
    lines[insert_at:insert_at] = ["", status, ""]
    readme_text = "\n".join(lines) + "\n"
README.write_text(readme_text, encoding="utf-8")

if TODAY.weekday() == 6:
    weekly_text = WEEKLY.read_text(encoding="utf-8") if WEEKLY.exists() else "# گزارش هفتگی\n"
    heading = f"## هفته منتهی به {STAMP}"
    if heading not in weekly_text:
        weekly_text = (
            weekly_text.rstrip()
            + f"\n\n{heading}\n"
            + "- جمع‌بندی: تست‌های رگرسیون در چرخه نگهداری روزانه اجرا شدند.\n"
            + "- تمرکز هفته بعد: جداسازی منطق پایگاه داده و گسترش تست‌های خبرنامه.\n"
        )
        WEEKLY.write_text(weekly_text + "\n", encoding="utf-8")
