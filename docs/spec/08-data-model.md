<!-- מקור האמת. משנים רק כשנחמה ביקשה. מספרי הסעיפים הם אלה של האפיון המלא. -->

## 6. מודל נתונים

כל מידע נשמר במקום אחד בלבד. מה שאפשר לחשב (אם הגן, יום חופשי, סטטוס עובדת, מערכת יומית, סיכומי שעות) מחושב ולא נשמר.

**שדות שיש בכל טבלת נתונים:** Id, OrganizationId, CreatedAt, CreatedBy, UpdatedAt, UpdatedBy, DeletedAt? (מחיקה רכה; ריק = לא נמחק), Version (למניעת דריסה כשעורכים במקביל). הטבלאות Organization ו-Permission הן כלליות, ואין בהן OrganizationId. ב-AuditLog יש רק Id ו-OrganizationId מתוך השדות האלה: שורת יומן לא משתנה ולא נמחקת, ובסיס הנתונים חוסם את זה.

**שמות:** הטבלאות והשדות כתובים כאן כמו DateFrom. במסד הנתונים וב-Python הם נכתבים date_from, וב-API dateFrom. ההמרה נעשית במקום אחד.

### 6.1 משתמשים והרשאות

| טבלה | שדות | הערות |
|---|---|---|
| Organization | Name, Slug, LogoKey?, Address?, Phone?, Email?, RegistrationNumber?, BrandColor, IdleLogoutMinutes, TimeZone, DefaultLanguage, Status (פעילה / מוקפאת / הסתיימה) | פרטי הרשת. בשלב 1 שורה אחת, שנוצרת בפקודה (סעיף 10.8). Slug הוא החלק בכתובת האתר שמזהה את הרשת: תת-הדומיין, למשל reshet ב-reshet.site.co.il |
| User | StaffId?, DisplayName?, Username?, PasswordHash?, Email?, MustChangePassword, IsActive, LastLoginAt, FailedAttempts, LockedUntil, PreferredLanguage, Theme (בהיר / כהה / לפי המכשיר) | שם משתמש, סיסמה, מייל ו-IsActive הם רק לכניסת מנהל. השם והת.ז של עובדת נמצאים רק ב-Staff, והכניסה שלה תלויה בסטטוס המחושב |
| Role | Name | מנהל, עובדת, גישה לתיק עובדת |
| Permission | Code, Description | למשל schedule.edit |
| RolePermission | RoleId, PermissionCode | |
| UserRole | UserId, RoleId | המתג "גישה לפרטי בנק ולמסמכים אישיים" מוסיף כאן שורה |
| UserGardenScope | UserId, GardenId | שלב 2. ריקה = כל הגנים |
| PasswordResetToken | UserId, TokenHash, ExpiresAt, UsedAt? | למנהל בלבד |
| RefreshToken | UserId, TokenHash, LoginMethod, ExpiresAt, RevokedAt? | LoginMethod קובע אילו הרשאות ניתנות גם אחרי חידוש |

### 6.2 הגדרות

| טבלה | שדות | הערות |
|---|---|---|
| Position | Name, IsLead, CountsAsLead, Color, DisplayOrder, IsActive | IsLead מסומן רק לתפקיד "אם", ולפיו מחושבת אם הגן. CountsAsLead מסומן ל"אם" ול"משלימה", ולפיו נבדקת ההתראה "משמרת בלי אם או משלימה" |
| AbsenceReason | Name, RequiresDetail, IsLongLeave, ExpectsDocument, DisplayOrder, IsActive | RequiresDetail מסומן ל"אחר". ExpectsDocument מציג את התזכורת "עוד לא צורף אישור" |
| DocumentType | Name, Category (תיק עובדת / היעדרות), HasExpiry, IsExpected, DisplayOrder, IsActive | IsExpected מציג את התזכורת "חסר בתיק" |
| ShiftType | Name, RequiresLead, DisplayOrder, IsActive | לרשת חדשה נוצרים פתיחה, בוקר וצהריים, ואפשר לשנות ולהוסיף. השם ייחודי ברשת, ושום כלל בקוד לא נשען עליו. RequiresLead = צריכה להיות בה אם או משלימה |
| ShiftTypeDayHours | ShiftTypeId, Weekday, StartTime, EndTime, ValidFrom, ValidTo? | שורה לכל יום. אין שורה ליום מסוים = המשמרת לא פעילה בו |
| SpecialDay | Kind (Closed / Short), DateFrom, DateTo, GardenId?, Name | יום סגור או יום מקוצר. GardenId ריק = כל הגנים |
| SpecialDayHours | SpecialDayId, ShiftTypeId, StartTime?, EndTime?, IsClosed | רק ליום מקוצר. שורה לכל סוג משמרת שהשתנה. IsClosed = המשמרת לא פועלת באותו יום |
| AlertSetting | AlertCode, IsEnabled, Days? | שורה לכל התראה. אילו התראות הן חובה קבוע בקוד, והשרת דוחה ניסיון לכבות אותן |
| MonthLock | Year, Month, LockedBy, LockedAt, UnlockedBy?, UnlockedAt?, UnlockReason? | נעילה חוזרת יוצרת שורה חדשה |

**ימים בשבוע:** Weekday הוא 0-5, כאשר 0 = ראשון ו-5 = שישי.

### 6.3 גנים, עובדות ומסמכים

| טבלה | שדות | הערות |
|---|---|---|
| Garden | Name, Type (גן/מעון), Address?, ChildrenCount, Phone?, Notes?, ClosedOn? | אם הגן מוצגת בגן, אבל מחושבת מהשיבוץ. ClosedOn ריק = הגן פעיל |
| GardenShift | GardenId, ShiftTypeId, MinStaff (ברירת מחדל 1), ValidFrom, ValidTo? | לכל גן וסוג משמרת, התקופות לא חופפות |
| GardenShiftDayHours | GardenShiftId, Weekday, StartTime?, EndTime?, IsClosed, ValidFrom, ValidTo? | רק כששעות הגן שונות מהרגיל. IsClosed = המשמרת לא פועלת בגן באותו יום |
| Staff | EmploymentType (Permanent / Temporary), FirstName, LastName, IdentityNumber, Phone, Address?, BirthDate?, DefaultPositionId?, Email?, Notes? | קבועה וזמנית באותה טבלה. כתובת, תאריך לידה ותפקיד הם חובה לעובדת קבועה. ת.ז ייחודית בתוך הארגון |
| StaffEmploymentPeriod | StaffId, StartDate, EndDate?, EndReason? | שורה לכל תקופת העסקה. ממנה מחושב הסטטוס, וכך עובדת שחוזרת אחרי שנה לא מוחקת את ההיסטוריה |
| StaffBankAccount | StaffId, AccountHolder, BankCode, BranchNumber, AccountNumber | טבלה נפרדת, כי נדרשת לה הרשאה נפרדת. מספר החשבון מוצפן |
| Document | StaffId, DocumentTypeId, AbsenceId?, ChangeSetId?, FileName, StorageKey, ContentType, SizeBytes, ExpiresOn? | כל המסמכים. AbsenceId מלא = מסמך של היעדרות. ChangeSetId מלא = צורף לבקשה, ונחשב רק אם הבקשה אושרה. הקובץ עצמו באחסון פרטי. 30 יום אחרי מחיקה ידנית גם השורה וגם הקובץ נמחקים לצמיתות |

**אם הגן:** לכל משמרת, העובדת שמשובצת בשיבוץ הקבוע בתפקיד "אם" במספר הימים הגדול ביותר. שיבוץ של מחליפה לתקופת חופשה ממושכת לא נספר. אם אין כזאת, מוצג "לא הוגדרה".

**בחירת אם הגן מתוך כרטיס הגן:** בשדה "אם הגן" בוחרים מתוך העובדות הפעילות שהתפקיד שלהן "אם", ומסמנים ימים ותאריך התחלה. המערכת יוצרת מזה שיבוצים קבועים, ומסיימת את השיבוצים של הקודמת באותם ימים. הבחירה עצמה לא נשמרת בטבלת הגן, ולכן אין כפילות.

### 6.4 שיבוץ, חריגות והיעדרויות

| טבלה | שדות | הערות |
|---|---|---|
| StaffAssignment | StaffId, GardenShiftId, Weekday, PositionId, StartTime?, EndTime?, ValidFrom, ValidTo?, AbsenceId?, ChangeSetId | שורה לכל יום בשבוע. שעות ריקות = שעות המשמרת. AbsenceId מלא = מחליפה לכל תקופת חופשה ממושכת |
| Absence | StaffId, DateFrom, DateTo?, GardenShiftId?, PartialStart?, PartialEnd?, AbsenceReasonId, ReasonDetail?, ManagerNote?, StaffNote?, ChangeSetId | GardenShiftId ריק = כל המשמרות שלה. DateTo ריק רק בחופשה ממושכת בלי תאריך חזרה. ReasonDetail הוא הפירוט של "אחר". אין שדה סטטוס: שורה נוצרת רק כשההיעדרות מאושרת |
| ScheduleException | Date, GardenShiftId, StaffId, Action (Add / Remove / ChangeHours), PositionId?, StartTime?, EndTime?, AbsenceId?, Note?, ChangeSetId | AbsenceId מקשר מחליפה להיעדרות |
| ChangeSet | Source (UI / AI / Import / Request), Scope (OneTime / Permanent), EffectiveFrom, EffectiveTo?, Description, Status (Committed / Pending / Rejected / Cancelled), Payload (JSON), RelatedAbsenceId?, DecidedBy?, DecidedAt?, DecisionNote?, DecisionSeenAt? | מקבץ את כל השינויים שנשמרו יחד. בקשה של עובדת היא סט שינויים במצב Pending, והוא לא משפיע על המערכת. DecisionSeenAt ריק = ההודעה עוד מוצגת לעובדת |
| OutgoingMessage | StaffId, ChangeSetId, Channel (Email / WhatsApp), Recipient, Body, Status (Queued / Sent / Failed / Opened), Attempts, SentAt? | הודעה למחליפה. שירות רקע שולח את המיילים מכאן ומנסה שוב אם נכשל. Opened = נפתח בוואטסאפ, בלי לדעת אם נשלח |
| AuditLog | EntityName, EntityId, Action, OldValues (JSON), NewValues (JSON), UserId, Timestamp, ChangeSetId? | נכתב אוטומטית בכל שמירה, וגם בצפייה במסמך או בפרטי בנק. ת.ז ומספר חשבון נשמרים בו מוסתרים. לא נרשמות פעולות טכניות של כניסה: טוקנים, FailedAttempts, LockedUntil ו-LastLoginAt. שינוי או איפוס סיסמה, השבתה והפעלה של משתמש ושינוי הרשאות כן נרשמים, בלי הערך של הסיסמה |

### 6.5 אילוצים במסד הנתונים

- אותה עובדת לא יכולה להיות משובצת פעמיים לאותה משמרת באותו יום בשבוע בתקופות תוקף חופפות.
- ValidFrom קטן או שווה ל-ValidTo, ו-DateFrom קטן או שווה ל-DateTo. DateTo ריק מותר רק לסיבה שמסומנת IsLongLeave.
- תקופות העסקה של אותה עובדת לא חופפות. לכל עובדת יש לכל היותר חשבון בנק אחד.
- לכל היעדרות יש לכל היותר בקשה אחת במצב Pending.
- לכל תאריך יש לכל היותר יום מיוחד (סגור או מקוצר) אחד לכל הגנים, ולכל היותר אחד לכל גן.
- ייחודיות תמיד בתוך הארגון: ת.ז, שם משתמש, שם גן ושם סוג משמרת. בת.ז האינדקס חל גם על עובדות לא פעילות, אבל לא על עובדת שנמחקה (DeletedAt): עובדת שנוספה בטעות ונמחקה, אפשר להוסיף שוב את אותה ת.ז.
- אינדקסים על: StaffAssignment (StaffId, Weekday), StaffAssignment (GardenShiftId, Weekday), ScheduleException (Date), Absence (StaffId, DateFrom, DateTo), ChangeSet (Status), Document (StaffId), Document (AbsenceId). כולם מתחילים ב-OrganizationId.
- חפיפת תקופות נחסמת גם במסד הנתונים עצמו, ב-exclusion constraints של PostgreSQL, שחלים רק על שורות שלא נמחקו. חפיפת שעות נבדקת בשכבת הלוגיקה (סעיף 5.6), בתוך אותה טרנזקציה של השמירה.

### 6.6 שלב 2

AttendanceImport ו-AttendanceRecord (השוואת נוכחות), ו-LeaveEntitlement (כמה ימי חופשה ומחלה מגיעים לעובדת). היתרה עצמה תחושב מההיעדרויות ולא תישמר. התראות במייל למנהל ישתמשו בטבלה OutgoingMessage הקיימת.
