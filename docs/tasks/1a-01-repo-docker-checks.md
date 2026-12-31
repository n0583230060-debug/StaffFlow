# 1a-01 · מאגר, Docker ובדיקות אוטומטיות

**ענף:** `task/1a-01-repo-docker-checks`

## המטרה

שלד ריק שעולה בפקודה אחת, עם בדיקות אוטומטיות שרצות במחשב וב-GitHub.

## מה לקרוא

- `docs/spec/15-phase-1a.md`: 13.1
- `docs/spec/12-architecture.md`: 10, 10.9

## מה לבנות

- [x] תיקיות server ו-client לפי סעיף 13.1. שרת עם נתיב אחד, GET /api/v1/health, ולקוח עם דף ריק אחד בעברית שמציג שהשרת עונה.
- [x] docker-compose.yml עם web, api, worker ו-db. ל-db יש healthcheck, ו-api מחכה לו. ב-image של PostgreSQL 18 ומעלה ה-volume מתחבר ל-/var/lib/postgresql ולא ל-/var/lib/postgresql/data.
- [x] אינטרנט מסונן: ה-Dockerfiles מעתיקים את docker/certs ומתקינים כל קובץ crt שנמצא שם, לפני npm ו-uv. כשהתיקייה ריקה הבנייה עובדת רגיל. אסור לכבות בדיקת SSL.
- [x] כלים: בשרת uv, ruff, mypy (strict) ו-pytest. בלקוח ESLint, Prettier, בדיקת טיפוסים ו-Vitest. ב-client/package.json השמות lint, typecheck, test ו-format:check, כי scripts/check.mjs קורא להם.
- [x] .github/workflows/checks.yml מריץ את node scripts/check.mjs --all, עם PostgreSQL כ-service. להשלים את check.mjs אם חסר בו משהו, ולא לכתוב רשימת בדיקות שנייה.
- [x] הלקוח מופעל בפיתוח עם טעינה מחדש אוטומטית שעובדת ב-Windows בתוך Docker.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [x] docker compose up במאגר חדש מעלה את ארבעת החלקים, והדף מציג שהשרת מחובר.
- [x] node scripts/check.mjs --all עובר, וגם נכשל כשמכניסים שגיאה בכוונה בשרת ובלקוח.
- [x] אין ב-Git סיסמאות, מפתחות, קובצי crt או .env.

## מה נחמה בודקת

1. להריץ docker compose up ולפתוח http://localhost:5173. צריך להופיע "השרת מחובר".
2. אחרי push: בלשונית Actions ב-GitHub מופיע סימן ירוק.
