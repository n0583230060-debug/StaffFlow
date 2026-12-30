<!-- מקור האמת. משנים רק כשנחמה ביקשה. מספרי הסעיפים הם אלה של האפיון המלא. -->

## 9. API

REST תחת /api/v1. כל שינוי במערכת השעות עובר באותו שירות: בדיקה (validate) ושמירה (commit) של סט שינויים. גם אישור של בקשה מפעיל את אותה שמירה.

| קבוצה | Endpoint | תיאור |
|---|---|---|
| אימות | POST /auth/staff-login | עובדת: שם מלא ות.ז |
| | POST /auth/admin-login | מנהל: שם משתמש וסיסמה |
| | POST /auth/forgot-password, POST /auth/reset-password, POST /auth/change-password | סיסמת מנהל |
| | POST /auth/refresh, POST /auth/logout, GET /auth/me | חידוש טוקן, יציאה, פרטי המשתמש והרשאותיו |
| | PUT /auth/preferences | בהיר, כהה או לפי המכשיר, לכל משתמש |
| גנים | GET /gardens?search&active | רשימה. כוללת את אם הגן ומצב היום |
| | POST /gardens, GET/PUT /gardens/{id} | פרטי הגן |
| | GET /gardens/{id}/shifts?at= | המשמרות והשעות בתאריך. השינוי נעשה דרך סט שינויים |
| עובדות | GET /staff?search&type&positionId&gardenId&status&page | רשימה, עם סטטוס מחושב |
| | GET/PUT /staff/{id} | פרטי העובדת. הוספה ושינוי סטטוס נעשים דרך סט שינויים |
| | GET/PUT /staff/{id}/bank-account | פרטי בנק. דורש staff.private |
| | GET /staff/{id}/assignments?at= | שיבוצים קבועים שבתוקף בתאריך |
| מסמכים | GET /documents?staffId&absenceId, POST /documents, DELETE /documents/{id} | רשימה, העלאה ומחיקה, לתיק עובדת ולהיעדרות. הרשאה לפי סוג המסמך |
| | GET /documents/{id}/content?download | צפייה או הורדה. כל פתיחה נרשמת |
| | POST /documents/{id}/restore | שחזור מסמך שנמחק, עד 30 יום אחרי המחיקה |
| מערכת | GET /schedule?from&to&gardenId&staffId | המערכת המחושבת. כל מסכי המנהל קוראים מכאן |
| | GET /schedule/template?at&gardenId | השיבוץ הקבוע ללא חריגות, ללוח במצב "תבנית קבועה" |
| | GET /schedule/available-staff?date&gardenShiftId&from&to&type | עובדות עם מצב וסיבה, לפי הטבלה בסעיף 5.7 |
| | POST /schedule/changesets/validate | בדיקה בלי שמירה. מחזיר שגיאות, אזהרות ופתרונות מוצעים |
| | POST /schedule/changesets | שמירה. מחזיר 409 אם מישהו אחר שינה בינתיים |
| היעדרויות | GET /absences?from&to&staffId&gardenId&reasonId&missingDocument ו-/export | רשימה, וקובץ XLSX. הוספה, עריכה וביטול נעשים דרך סט שינויים |
| | GET /absences/{id} | היעדרות אחת עם ההחלפות והמסמכים |
| בקשות | GET /requests?status | לשונית "בקשות לאישור" במסך "הודעות" |
| | POST /requests/{id}/approve, POST /requests/{id}/reject | אישור, עם מחליפות אם צריך, או דחייה עם סיבה |
| התראות | GET /alerts?gardenId&code | ההתראות המחושבות, למסך "הודעות" |
| | GET /alerts/summary | מספר הבקשות וההתראות, לפעמון |
| הודעה למחליפה | POST /outgoing-messages | שליחת מייל, או רישום שההודעה נפתחה בוואטסאפ. הנמענת נלקחת מכרטיס העובדת ולא מהבקשה |
| דוחות | GET /reports/staff?staffId&from&to ו-/export | לתצוגה על המסך, וכקובץ XLSX |
| | GET /reports/garden?gardenId&from&to ו-/export | כנ״ל, לגן |
| הגדרות | /positions, /absence-reasons, /document-types, /shift-types, /users, /month-locks | קריאה, הוספה ועדכון במבנה אחיד. שעות של משמרות מתעדכנות דרך סט שינויים |
| | GET /special-days?from&to | ימים סגורים ומקוצרים. הוספה ומחיקה דרך סט שינויים |
| | GET/PUT /organization, PUT /organization/logo | פרטי הרשת, צבע וזמן ניתוק. השם, הלוגו והצבע פתוחים גם לפני כניסה, למסך ההתחברות |
| | GET/PUT /alert-settings | הגדרות התראות. כיבוי של התראת חובה נדחה |
| | GET /imports/{type}/template, POST /imports/{type}/validate, POST /imports/{type} | ייבוא מאקסל: תבנית, בדיקה ושמירה. type הוא gardens או staff |
| האזור האישי | GET /me/schedule?from&to, GET /me/report?from&to | המערכת והדיווח של העובדת המחוברת. המזהה נלקח מהטוקן ולא מהכתובת |
| | GET/POST /me/requests, PUT/DELETE /me/requests/{id}, POST /me/requests/{id}/seen | שליחה, תיקון וביטול של בקשה, וסגירת ההודעה על התשובה |
| יומן | GET /audit?from&to&userId&entity | יומן השינויים |

### 9.1 מבנה סט שינויים

הדוגמה: רישום היעדרות עם עובדת זמנית חדשה כמחליפה, בשמירה אחת. העובדת החדשה מקבלת מזהה זמני (ref), ושאר הפעולות מפנות אליו.

```json
{
  "scope": "OneTime",
  "effectiveFrom": "2027-01-17",
  "effectiveTo": null,
  "operations": [
    {
      "type": "AddStaff",
      "ref": "new-1",
      "employmentType": "Temporary",
      "firstName": "...",
      "lastName": "...",
      "identityNumber": "...",
      "phone": "..."
    },
    {
      "type": "AddAbsence",
      "staffId": 7,
      "dateFrom": "2027-01-17",
      "dateTo": "2027-01-17",
      "reasonId": 2,
      "reasonDetail": null,
      "managerNote": null,
      "documentIds": [],
      "replacements": [
        {
          "date": "2027-01-17",
          "gardenShiftId": 4,
          "staffRef": "new-1"
        }
      ]
    }
  ],
  "resolutions": [],
  "expectedVersion": "..."
}
```

**סוגי פעולות:**

- **עובדת:** AddStaff, EndEmployment, ReturnToWork, ChangeEmploymentType.
- **שיבוץ:** AddAssignment, RemoveAssignment, ChangeHours, ChangePosition, MoveAssignment, SwapAssignments, SetLead, EndStaffAssignments.
- **היעדרות:** AddAbsence, UpdateAbsence, CancelAbsence, SetReplacement. בחופשה ממושכת המחליפה נקבעת לפי יום בשבוע ולא לפי תאריך.
- **הגדרות שמשפיעות על המערכת:** SetShiftTypeHours, DeactivateShiftType, DeleteShiftType, SetGardenShiftHours, OpenGardenShift, CloseGardenShift, AddSpecialDay, RemoveSpecialDay.

בקשה של עובדת יכולה להכיל רק AddAbsence או UpdateAbsence על עצמה, בלי מחליפות. השרת דוחה כל פעולה אחרת.

### 9.2 מוסכמות

- שגיאות מוחזרות בפורמט ProblemDetails עם קוד שגיאה, למשל SCHEDULE_CONFLICT. הלקוח מתרגם את הקוד לטקסט, והשרת לא מחזיר טקסט בעברית.
- תאריכים בפורמט ISO (YYYY-MM-DD) ושעות בפורמט HH:mm. אזור הזמן של הארגון: Asia/Jerusalem.
- רשימות מחולקות לעמודים (page, pageSize).
- קובץ OpenAPI נוצר אוטומטית מ-FastAPI, וממנו נוצר קוד הלקוח ב-TypeScript. לא כותבים את אותו מבנה נתונים פעמיים.
