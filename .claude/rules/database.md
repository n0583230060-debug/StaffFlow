---
paths:
  - "server/migrations/**"
  - "server/app/infrastructure/db/**"
---
# בסיס הנתונים

- כל טבלה יורשת את מחלקת הבסיס: OrganizationId, Version, מחיקה רכה ושדות מעקב. לכל טבלה חדשה יש מדיניות Row-Level Security באותה מיגרציה.
- השמות והשדות הם בדיוק אלה של `docs/spec/08-data-model.md`, ב-snake_case. שדה שלא כתוב שם: שואלים.
- אילוץ שאפשר לאכוף בבסיס הנתונים נאכף גם שם: ייחודיות, טווחי תאריכים, וחפיפת תקופות ב-exclusion constraint שחל רק על שורות שלא נמחקו.
- ייחודיות ואינדקסים מתחילים ב-organization_id.
- קוראים כל מיגרציה שנוצרה אוטומטית, ובודקים upgrade ו-downgrade.
- מיגרציה שכבר ב-main לא משנים.
