<!-- מקור האמת. משנים רק כשנחמה ביקשה. מספרי הסעיפים הם אלה של האפיון המלא. -->

## 13. שלב 1א — התחברות: מה בונים ראשון

השלב מסתיים כשמנהל ועובדת מתחברים, וכל אחד מהם מגיע למסך שלו. המסכים עצמם עדיין ריקים. כל ההחלטות שהשלב הזה צריך סגורות, ואפשר להתחיל.

### 13.1 מבנה התיקיות

```text
server/
  app/domain/          entities, value objects (identity_number, time_range)
  app/application/     auth/, common/ (clock, current_user, current_organization)
  app/infrastructure/  db/ (models, session, audit), email/, storage/
  app/api/             routers/, main.py
  app/worker/
  app/cli/             create_organization.py
  migrations/          Alembic
  tests/
client/src/
  core/                auth/, api/ (generated), i18n/, theme/
  shared/              components/, hooks/, format/
  layout/              admin-shell/, staff-shell/
  features/            login/, admin/ (dashboard placeholder), my/ (schedule placeholder)
  locales/             he.json
docker/                server.Dockerfile, web.Dockerfile
docker-compose.yml
.env.example
.github/workflows/     checks.yml
```

### 13.2 משימות

- ☐ לפתוח מאגר Git פרטי עם תיקיות השרת והלקוח, Docker ובדיקות אוטומטיות (סעיף 10.9)
- ☐ להקים את השרת: FastAPI, SQLAlchemy, Alembic ובדיקת השכבות (סעיף 10.3)
- ☐ להקים את הלקוח: React, TypeScript, Vite, React Aria Components, i18next, כיוון RTL ומשתני עיצוב למצב בהיר ולמצב כהה
- ☐ ליצור טבלאות לפי סעיף 6.1, ובנוסף Staff ו-StaffEmploymentPeriod בגרסה מינימלית ו-AuditLog
- ☐ להוסיף את ההפרדה בין ארגונים: מסנן גלובלי, Row-Level Security וזיהוי ארגון לפי כתובת (סעיף 10.8)
- ☐ לכתוב את הפקודה שפותחת רשת: ארגון, סוגי משתמשים, הרשאות ומנהל ראשון. עובדת לדוגמה נוספת רק בסביבת הפיתוח
- ☐ לכתוב את ה-endpoints של האימות לפי פרק 9, כולל איפוס סיסמה במייל (בפיתוח המייל נכתב ללוג)
- ☐ לכתוב את השוואת השמות: רווחים, גרשיים וסדר שם פרטי ומשפחה
- ☐ לבנות את מסך ההתחברות עם שתי לשוניות, מסכי הסיסמה, useAuth, חידוש טוקן אוטומטי ב-401, ושומרי ניתוב
- ☐ לבנות את שתי מסגרות המסך עם בחירת בהיר או כהה, דפי פתיחה ריקים, ודפי 403 ו-404
- ☐ לכתוב בדיקות: ת.ז, השוואת שמות, נעילה אחרי ניסיונות כושלים והפרדה בין ארגונים

### 13.3 תנאי סיום

1.  מנהל מתחבר עם שם משתמש וסיסמה, ומגיע ל-/admin/dashboard.
2.  עובדת מתחברת עם שם ות.ז, ומגיעה ל-/my/schedule. גם "כהן רחל" וגם "רחל כהן" מתקבלים.
3.  מנהלת שהיא גם עובדת ונכנסת עם שם ות.ז מקבלת הרשאות עובדת בלבד.
4.  מנהל חדש חייב להחליף סיסמה בכניסה הראשונה, וקישור איפוס עובד פעם אחת בלבד.
5.  רענון הדף לא מנתק את המשתמש.
6.  עובדת שמנסה להיכנס ל-/admin מוחזרת לדף שלה.
7.  אחרי 5 ניסיונות כושלים החשבון ננעל, והודעת השגיאה זהה בכל סוגי הכישלון.
8.  יציאה מבטלת את ה-refresh token.
9.  כל טקסט נלקח מ-he.json.
10. אפשר להתחבר רק עם מקלדת, ו-axe לא מוצא שגיאות במסך ההתחברות.
11. בחירת בהיר או כהה נשמרת למשתמש גם בכניסה הבאה.
12. מאגר חדש עולה בפקודה docker compose up אחת, וכל הבדיקות האוטומטיות עוברות.
