# העיצוב

נחמה אישרה את ההדמיה. המסכים במערכת צריכים להיראות כמוה: סידור, טקסטים, צבעים ומרווחים.

| מה | איפה | איך משתמשים |
|---|---|---|
| ההדמיה עצמה | `demo.html` | נפתחת בדפדפן ועובדת בלי אינטרנט. לא לקרוא אותה כטקסט: היא גדולה מאוד |
| צילומי מסך | `png/` | מה שמשווים אליו בסוף כל משימת מסך |
| מבנה המסכים | `screens/` | הסדר, הטקסטים והמחלקות של כל מסך. לא קוד להעתקה |
| חלונות משותפים | `shared/` | חלון שכמה מסכים פותחים. נכתב פעם אחת במערכת |
| צבעים ועיצוב | `styles.css` | משתני העיצוב בראש הקובץ הם הצבעים של המערכת |
| הודעות שגיאה | `field-checks.js` | הנוסח שאושר לכל שדה |

## מה קובע כשיש הבדל

- **מה קורה** (כללים, שדות, הרשאות): האפיון.
- **איך זה נראה**: ההדמיה.
- אם הם סותרים, או שמשהו חסר בשניהם: שואלים את נחמה ולא מנחשים.
- השמות והמספרים בהדמיה מומצאים.

## צילומי המסך

| קובץ | מה רואים |
|---|---|
| `png/absence-dialog.png` | חלון היעדרות והחלפה |
| `png/absence-dialog--day-off.png` | נבחרה עובדת ביום החופשי שלה |
| `png/absence-dialog--temp.png` | עובדות זמניות והוספה מהירה |
| `png/absences.png` | מסך היעדרויות |
| `png/after-save.png` | ההודעה בראש המסך אחרי שמירה |
| `png/audit.png` | יומן שינויים |
| `png/board.png` | לוח שיבוץ |
| `png/board--conflict.png` | התנגשות בשמירה |
| `png/board--menu.png` | לחיצה על שם בלוח |
| `png/dark-absence-dialog.png` | חלון היעדרות, כהה |
| `png/dark-board.png` | לוח שיבוץ, כהה |
| `png/dark-garden-day.png` | כרטיס גן, כהה |
| `png/dark-home.png` | דף הבית, כהה |
| `png/garden-day.png` | כרטיס גן, לשונית יום |
| `png/garden-day--open.png` | אחרי לחיצה על +, שהפך ל-− |
| `png/garden-day--remove.png` | שאלת אישור להסרה |
| `png/garden-details.png` | כרטיס גן, לשונית פרטים, עם שעות שונות פתוחות |
| `png/garden-week.png` | כרטיס גן, לשונית שבוע |
| `png/gardens.png` | רשימת גנים, כרטיסים |
| `png/gardens--table.png` | רשימת גנים, טבלה |
| `png/home.png` | דף הבית |
| `png/login-manager.png` | כניסה, מנהל |
| `png/login-staff.png` | כניסה, עובדת |
| `png/messages-alerts.png` | הודעות, התראות |
| `png/messages-requests.png` | הודעות, בקשות לאישור, עם דחייה פתוחה |
| `png/nav-collapsed.png` | תפריט מצומצם |
| `png/phone-manager-absence.png` | טלפון, המנהל: חלון היעדרות |
| `png/phone-manager-garden.png` | טלפון, המנהל: גן |
| `png/phone-manager-home.png` | טלפון, המנהל: דף הבית |
| `png/phone-manager-menu.png` | טלפון, המנהל: תפריט פתוח |
| `png/phone-month.png` | טלפון, העובדת: חודש |
| `png/phone-report.png` | טלפון, העובדת: הדיווח שלי |
| `png/phone-report-absence.png` | טלפון, העובדת: דיווח היעדרות |
| `png/phone-schedule.png` | טלפון, העובדת: המערכת שלי |
| `png/replacement-message.png` | הודעה מוכנה למחליפה |
| `png/report-garden.png` | דוח גן |
| `png/report-staff.png` | דוח עובדת |
| `png/settings--search.png` | חיפוש בהגדרות |
| `png/settings-alerts.png` | הגדרות, התראות |
| `png/settings-import.png` | הגדרות, ייבוא מאקסל אחרי בדיקת קובץ |
| `png/settings-lists.png` | הגדרות, רשימות |
| `png/settings-managers.png` | הגדרות, מנהלים, הוספה פתוחה |
| `png/settings-months.png` | הגדרות, נעילת חודשים |
| `png/settings-network.png` | הגדרות, פרטי הרשת |
| `png/settings-shifts.png` | הגדרות, סוגי משמרות, עריכה פתוחה |
| `png/settings-special-day-dialog.png` | חלון יום סגור או מקוצר |
| `png/settings-special-days.png` | הגדרות, ימים סגורים ומקוצרים |
| `png/staff-card-absences.png` | כרטיס עובדת, היעדרויות |
| `png/staff-card-assignments.png` | כרטיס עובדת, שיבוצים קבועים |
| `png/staff-card-calendar.png` | כרטיס עובדת, יומן חודשי |
| `png/staff-card-details.png` | כרטיס עובדת, פרטים |
| `png/staff-card-file.png` | כרטיס עובדת, תיק עובדת, עם מסמכים שנמחקו |
| `png/staff-card-week.png` | כרטיס עובדת, שבוע לעריכה |
| `png/staff-list.png` | רשימת עובדות |
| `png/staff-new.png` | עובדת חדשה |
| `png/staff-new--errors.png` | עובדת חדשה, אחרי שמירה עם שדות חסרים |
| `png/staff-picker.png` | בחירת עובדת |
| `png/staff-status-dialog.png` | שינוי סטטוס |
| `png/user-menu.png` | תפריט משתמש |
