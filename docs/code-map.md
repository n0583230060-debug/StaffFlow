# מפת הקוד: מה כבר קיים

לפני שכותבים רכיב, שירות או פונקציה, מחפשים כאן ובקוד. בסוף כל משימה מעדכנים את הנתיב, ומוסיפים שורה לכל דבר משותף חדש.

## שירותים בשרת

| שירות | מה הוא עושה | נבנה במשימה | נתיב |
|---|---|---|---|
| ScheduleResolver | מי עובדת, איפה ומתי | 1c-01 | |
| פונקציית השעות | שעות לעובדת, משמרת ותאריך | 1b-04, 1c-01 | |
| AvailabilityService | מי פנויה ולמה לא | 1c-02 | |
| ChangeSetService | בדיקה ושמירה של כל שינוי | 1b-03 | |
| AlertService | ההתראות | 1c-09 | |
| DocumentService | כל המסמכים | 1b-08 | |
| FileStorage | אחסון קבצים | 1b-01 | |
| SpreadsheetWriter | יצירת קובצי אקסל עם לוגו וכותרת | 1b-10 | |
| ImportService | ייבוא מאקסל | 1b-10 | |
| ReportBuilder | כל הדוחות | 1e-01 | |
| SettingsListService | רשימות ההגדרות | 1b-02 | |
| AuditLog | יומן השינויים | 1a-04 | |
| Clock | התאריך והשעה, בשעון ישראל. בבדיקות: FixedClock | 1a-02 | `server/app/application/clock.py`, `server/app/infrastructure/clock.py`, `server/tests/support.py` |

## רכיבים בלקוח

הפירוט המלא: `docs/spec/13-components.md`.

| רכיב | נבנה במשימה | נתיב |
|---|---|---|
| AdminShell | 1a-08 | |
| StaffShell | 1a-08 | |
| PageHeader | 1a-03 | |
| DateNavigator | 1c-04 | |
| PeriodNavigator | 1d-01 | |
| ShiftCard | 1c-04 | |
| StaffChip | 1c-04 | |
| StaffPicker | 1c-04 | |
| WeeklyGrid | 1d-01 | |
| ScheduleBoard | 1d-04 | |
| MonthCalendar | 1b-06 | |
| AbsenceDialog | 1c-05 | |
| DocumentsPanel | 1b-08 | |
| AbsencesTable | 1c-07 | |
| RequestCard | 1e-05 | |
| MessagesBell | 1a-08 | |
| AlertList | 1e-05 | |
| ReplacementMessageDialog | 1c-06 | |
| ImportWizard | 1b-10 | |
| PrintLayout | 1d-05 | |
| ThemeMenu | 1a-08 | |
| AssignmentDialog | 1c-05 | |
| EditScopeToggle | 1d-01 | |
| ValidationResultsDialog | 1b-03 | |
| GardenForm | 1b-05 | |
| StaffForm | 1b-07 | |
| StaffStatusMenu | 1b-07 | |
| SimpleListEditor | 1b-02 | |
| ReportView | 1e-01 | |
| ConfirmDialog | 1a-03 | |
| EmptyState | 1a-03 | |
| AlertBanner | 1a-03 | |
| Toast | 1a-03 | |
| ShiftHoursTable | 1b-04 | |
| StaffPlacementForm | 1c-03 | |

## קוד משותף בלקוח

| מה | נבנה במשימה | נתיב |
|---|---|---|
| useChangeSetDraft, useUnsavedChanges | 1b-03 | |
| useAuth, HasPermission | 1a-07 | |
| קוד ה-API שנוצר מ-OpenAPI | 1a-07 | |
| תצוגת תאריכים, ימים ושעות | 1a-03 | |

## תשתית

| מה | נבנה במשימה | נתיב |
|---|---|---|
| נתיב בדיקת השרת, GET /api/v1/health | 1a-01 | `server/app/api/main.py` |
| שירות הרקע (עדיין בלי עבודות) | 1a-01 | `server/app/worker/main.py` |
| הפעלת הטקסטים (i18next, he.json) | 1a-01 | `client/src/core/i18n/i18n.ts` |
| בדיקת חיבור לשרת, זמנית עד הקוד שנוצר | 1a-01 | `client/src/core/api/health.ts` |
| התקנת תעודות לאינטרנט מסונן ב-Docker | 1a-01 | `docker/install-certs.sh` |
| בדיקות אוטומטיות ב-GitHub | 1a-01 | `.github/workflows/checks.yml` |
| בדיקת השכבות (מי רשאי לייבא ממי) | 1a-02 | `server/tests/architecture/layers.py` |
| ההגדרות, רק ממשתני סביבה | 1a-02 | `server/app/infrastructure/settings.py` |
| מחלקת הבסיס לטבלאות (Entity) ומוסכמת השמות | 1a-02 | `server/app/infrastructure/db/base.py` |
| פתיחת session, מילוי שדות המעקב בשמירה, flush עם CONCURRENCY_CONFLICT | 1a-02 | `server/app/infrastructure/db/session.py` |
| מיגרציות (Alembic) | 1a-02 | `server/migrations/` |
| מחלקת השגיאה AppError וקודי השגיאה | 1a-02 | `server/app/domain/errors.py` |
| המטפל שמחזיר ProblemDetails | 1a-02 | `server/app/api/errors.py` |
| ApiModel: המרה ל-camelCase ב-API | 1a-02 | `server/app/api/schemas.py` |
| לוגים בפורמט JSON, בלי פרטים אישיים | 1a-02 | `server/app/infrastructure/logging.py` |
| שורת לוג לכל בקשה, לפי תבנית הנתיב | 1a-02 | `server/app/api/request_log.py` |
| בדיקות מול PostgreSQL: בסיס gan_test, טרנזקציה שמתבטלת | 1a-02 | `server/tests/conftest.py`, `server/tests/db.py` |
