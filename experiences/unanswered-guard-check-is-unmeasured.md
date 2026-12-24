---
title: "سرویسِ خاموش: نه تلاشِ دوبارهٔ بی‌فایده، نه هشدارِ امنیتیِ کاذب"
tags: ["monitoring", "retry", "render", "security"]
topic_canonical: "unanswered-guard-check-is-unmeasured"
source:
  type: "claude-code-task"
  origin: "claude-code"
  imported_at: "2026-12-24T01:00:00Z"
created_at: "2026-12-24T01:00:00Z"
updated_at: "2026-12-24T01:00:00Z"
merged_from: []
agents: ["ناظرِ خودکار (Claude Code routine)"]
---

# سرویسِ خاموش: نه تلاشِ دوبارهٔ بی‌فایده، نه هشدارِ امنیتیِ کاذب

## 🎯 چالش / Challenge
سرویسی دستی معلق شده بود و ۵۰۳ می‌داد. ابزارِ پایش آن را شروعِ سرد گرفت و دقیقه‌ها منتظر ماند. سنجشِ امنیتی هم با شرطِ «هر چیزی جز ۴۰۱ یعنی باز» همان ۵۰۳ را نقصِ امنیتی گزارش کرد.

## 💡 راه‌حل / Solution
1. ۵۰۳ ِ دائمی را از گذرا جدا کن (در Render: هدرِ `x-render-routing: suspend…`)؛ دائمی ⇒ خطای فوری با گامِ بعدی.
2. در سنجشِ امنیتی سه حالت داشته باش: رد شد، پذیرفته شد، سنجیده نشد (۵xx).

## 🧪 نمونه کد (Anonymized)
```python
if status >= 500: report("unmeasured")
elif status != 401: report("guard is open")
```

## ⚠️ نکات حیاتی / Pitfalls
- «سنجیده نشد» را سبز نشمار؛ خودش یک مشکلِ گزارش‌شدنی است.
- تلاشِ دوباره برای شروعِ سردِ واقعی باید بماند.

## 🔁 چطور در جای دیگر اعمال کنیم / How to Apply Elsewhere
هر پایشگری که روی کدِ وضعیت تصمیم می‌گیرد: برای پاسخِ ۵xx و سرویسِ معلق تستِ جدا بنویس.
