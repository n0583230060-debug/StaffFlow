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
| AuditLog | יומן השינויים. נכתב לבד בכל שמירה, אף קוד אחר לא כותב אליו. עמודה סודית מסומנת AUDIT_HIDDEN, טכנית AUDIT_SKIPPED | 1a-04 | `server/app/infrastructure/db/audit.py` |
| Clock | התאריך והשעה, בשעון ישראל. בבדיקות: FixedClock | 1a-02 | `server/app/application/clock.py`, `server/app/infrastructure/clock.py`, `server/tests/support.py` |

## רכיבים בלקוח

הפירוט המלא: `docs/spec/13-components.md`.

| רכיב | נבנה במשימה | נתיב |
|---|---|---|
| AdminShell | 1a-08 | |
| StaffShell | 1a-08 | |
| PageHeader | 1a-03 | `client/src/shared/components/PageHeader.tsx` |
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
| ConfirmDialog | 1a-03 | `client/src/shared/components/Dialog.tsx` |
| EmptyState | 1a-03 | `client/src/shared/components/Card.tsx` |
| AlertBanner | 1a-03 | `client/src/shared/components/Status.tsx` |
| Toast | 1a-03 | `client/src/shared/components/Toast.tsx` (showToast, ToastRegion) |
| Dialog: החלון היחיד. X, ביטול, Esc, שאלה כשיש שינויים | 1a-03 | `client/src/shared/components/Dialog.tsx` |
| Button, LinkButton, IconButton | 1a-03 | `client/src/shared/components/Button.tsx` |
| Icon, מתוך docs/design/icons.json | 1a-03 | `client/src/shared/components/Icon.tsx`, `client/src/shared/components/icons.json` |
| FormField (כוכבית, הסבר, שגיאה) | 1a-03 | `client/src/shared/components/FormField.tsx` |
| TextField, Select, ComboBox, SearchField | 1a-03 | `client/src/shared/components/TextField.tsx`, `Select.tsx`, `ComboBox.tsx`, `SearchField.tsx` |
| DateField עם לוח שנה, TimeField | 1a-03 | `client/src/shared/components/DateField.tsx`, `Calendar.tsx`, `TimeField.tsx` |
| Switch, SegmentedControl, Tabs | 1a-03 | `client/src/shared/components/Switch.tsx`, `SegmentedControl.tsx`, `Tabs.tsx` |
| Table, Card, Tag, Skeleton | 1a-03 | `client/src/shared/components/Table.tsx`, `Card.tsx`, `Status.tsx` |
| FileButton (בדיקת סוג וגודל) | 1a-03 | `client/src/shared/components/FileButton.tsx` |
| ShiftHoursTable | 1b-04 | |
| StaffPlacementForm | 1c-03 | |

## קוד משותף בלקוח

| מה | נבנה במשימה | נתיב |
|---|---|---|
| useChangeSetDraft, useUnsavedChanges | 1b-03 | |
| useAuth, HasPermission | 1a-07 | |
| קוד ה-API שנוצר מ-OpenAPI | 1a-07 | |
| תצוגת תאריכים, ימים, שעות ומספרים | 1a-03 | `client/src/core/i18n/format.ts` |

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
| ההגדרות, רק ממשתני סביבה. Settings לשרת, OwnerSettings רק למיגרציות ולבדיקות | 1a-02, 1a-04 | `server/app/infrastructure/settings.py` |
| מחלקת הבסיס לטבלאות (Entity), מוסכמת השמות, ו-tenant_key, tenant_fk, unique_in_organization, one_of | 1a-02, 1a-04 | `server/app/infrastructure/db/base.py` |
| פתיחת session, מילוי שדות המעקב בשמירה, המסנן הגלובלי לפי רשת, set_organization, check_version, flush עם CONCURRENCY_CONFLICT | 1a-02, 1a-04 | `server/app/infrastructure/db/session.py` |
| מיגרציות (Alembic) | 1a-02 | `server/migrations/` |
| כל הטבלאות. מודול חדש מוסיפים ל-`__init__.py` | 1a-04 | `server/app/infrastructure/db/models/` |
| הגנת RLS לטבלה חדשה: protect_table, נקראת מתוך המיגרציה | 1a-04 | `server/app/infrastructure/db/tenancy.py` |
| יצירת המשתמש gan_app, גם בבסיס קיים | 1a-04 | `server/app/infrastructure/db/app_role.py` |
| הרשת של הבקשה, לפי הכתובת | 1a-04 | `server/app/application/current_organization.py`, `server/app/infrastructure/db/organization_directory.py` |
| get_session_factory: פותח ה-session האחד, לשרת ולפקודות | 1a-05 | `server/app/infrastructure/db/session.py` |
| DbSession: ה-session של נתיב API, כבר בתוך הרשת | 1a-04 | `server/app/api/dependencies.py` |
| ת.ז תקינה (IdentityNumber) | 1a-04 | `server/app/domain/identity_number.py` |
| ערכים קבועים: סוג העסקה, מצב הרשת, צבע, מראה, דרך כניסה | 1a-04 | `server/app/domain/staff.py`, `organization.py`, `user.py`, `audit.py` |
| בדיקה שלכל טבלה יש organization_id ו-RLS, ושהמיגרציות תואמות לקוד | 1a-04 | `server/tests/test_tables.py` |
| ההרשאות וסוגי המשתמשים, המקום האחד. הלקוח מקבל אותן מ-OpenAPI (Permission) | 1a-05 | `server/app/domain/permission.py` |
| העתקת ההרשאות לטבלה, אחרי המיגרציות. הרשאה חדשה לסוג משתמש צריכה מיגרציה שמוסיפה אותה ל-role_permission ברשתות שכבר קיימות | 1a-05 | `server/app/infrastructure/db/permission_table.py` |
| פתיחת רשת: create_organization. הפקודה, ובשלב 2 גם המסך | 1a-05 | `server/app/application/create_organization.py`, `server/app/infrastructure/db/organization_setup.py`, `server/app/cli/create_organization.py` |
| נתוני פיתוח: Filler.ensure מוסיף רק מה שחסר. כל משימה שמוסיפה טבלאות מוסיפה כאן נתונים | 1a-05 | `server/app/cli/dev_data.py`, `server/app/locales/dev_data.json` |
| הרשימות המוכנות לרשת חדשה. נטענות ב-1b-02 וב-1b-04 | 1a-05 | `server/app/locales/starter_lists.json` |
| סיסמה ראשונית (make_password) והצפנת סיסמה (Argon2Hasher) | 1a-05 | `server/app/application/passwords.py`, `server/app/infrastructure/passwords.py` |
| בדיקת שם, טלפון, מייל ושם משתמש | 1a-05 | `server/app/domain/contact.py` |
| סביבת הריצה (Environment, app_env). בלי הגדרה: ייצור | 1a-05 | `server/app/infrastructure/settings.py` |
| מחלקת השגיאה AppError וקודי השגיאה | 1a-02 | `server/app/domain/errors.py` |
| המטפל שמחזיר ProblemDetails | 1a-02 | `server/app/api/errors.py` |
| ApiModel: המרה ל-camelCase ב-API | 1a-02 | `server/app/api/schemas.py` |
| לוגים בפורמט JSON, בלי פרטים אישיים | 1a-02 | `server/app/infrastructure/logging.py` |
| שורת לוג לכל בקשה, לפי תבנית הנתיב | 1a-02 | `server/app/api/request_log.py` |
| בדיקות מול PostgreSQL: בסיס gan_test, טרנזקציה שמתבטלת. מתחברות כ-gan_app. db, open_session, session_factory, make_staff | 1a-02, 1a-04, 1a-05 | `server/tests/conftest.py`, `server/tests/db.py`, `server/tests/support.py` |
| משתני העיצוב: בהיר, כהה, ארבעה צבעי רשת. גופן Rubik | 1a-03 | `client/src/core/theme/tokens.css`, `base.css` |
| בחירת המראה (ThemeProvider, useThemeChoice) | 1a-03 | `client/src/core/theme/ThemeProvider.tsx`, `theme.ts` |
| המעטפת של כל דף: מראה, שפת התאריכים, קישורים, הודעות | 1a-03 | `client/src/core/AppRoot.tsx` |
| כיוון הדף לפי השפה | 1a-03 | `client/src/core/i18n/i18n.ts` |
| התאריך של היום בשעון ישראל, לתצוגה | 1a-03 | `client/src/core/i18n/today.ts` |
| דף הרכיבים, רק בפיתוח: /dev/components | 1a-03 | `client/src/features/dev/` |
| צילומי מסך: npm run shot -- <נתיב> <שם> | 1a-03 | `client/scripts/shot.mjs` |
| בדיקות דפדפן עם axe ומקלדת. מפעילות שרת מסכים משלהן, פורט 5183 | 1a-03, 1a-04 | `client/playwright.config.ts`, `client/e2e/` |
| בדיקה שאין צבע, עברית או ימין/שמאל ברכיבים | 1a-03 | `client/src/shared/components/rules.test.ts` |
