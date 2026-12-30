# מערכת לניהול גנים ומעונות: מתחילים לבנות

החבילה הזו מכינה את Claude Code לבנות את המערכת לפי האפיון וההדמיה שאישרת, משימה אחרי משימה.

## א. הכנה, פעם אחת

כל הפקודות נכתבות ב-PowerShell.

1. **לפרוס את ה-ZIP** לתיקייה קצרה באנגלית, למשל `C:\dev\gan-system`. לא בתוך OneDrive.
2. **לבדוק מה מותקן:**

   ```powershell
   git --version
   node --version
   uv --version
   docker --version
   gh --version
   ```

   מה שחסר, מתקינים. את `gh` לא חייבים, אבל בעזרתו Claude Code פותח לבד את ה-Pull Request:

   ```powershell
   winget install Git.Git
   winget install OpenJS.NodeJS.LTS
   winget install astral-sh.uv
   winget install Docker.DockerDesktop
   winget install GitHub.cli
   ```

   אחרי ההתקנה פותחים חלון PowerShell חדש, ומפעילים את Docker Desktop. אם התקנת את `gh`, מריצים `gh auth login`.
3. **רק אם האינטרנט מסונן (נטפרי):** מורידים את התעודה מ-<http://netfree.link/netfree-ca.crt>, שמים אותה ב-`C:\dev\gan-system\docker\certs`, ומריצים:

   ```powershell
   setx NODE_EXTRA_CA_CERTS "C:\dev\gan-system\docker\certs\netfree-ca.crt"
   setx UV_SYSTEM_CERTS "true"
   ```

   פותחים שוב חלון חדש. בלי זה ההתקנות בתוך Docker ייכשלו עם שגיאת תעודה.
4. **לפתוח מאגר ב-GitHub:** New repository, שם `gan-system`, מסומן **Private**, בלי README ובלי gitignore.
5. **להעלות את החבילה.** במקום `USER` כותבים את שם המשתמש שלך:

   ```powershell
   cd C:\dev\gan-system
   git init -b main
   git add .
   git commit -m "Starter package"
   git remote add origin https://github.com/USER/gan-system.git
   git push -u origin main
   ```

6. **לפתוח את Claude Code** באותה תיקייה, ולאשר שסומכים עליה:

   ```powershell
   claude
   ```

   צריכה להופיע אצלו השורה "המשימה הבאה: 1a-01". אפשר לבדוק עם השאלה: "מה המשימה הבאה?"

## ב. כל משימה, תמיד אותו דבר

1. כותבים `/clear`, כדי להתחיל שיחה נקייה.
2. כותבים `/build-step 1a-01`, ובכל פעם את מספר המשימה הבאה. הרשימה נמצאת ב-`docs/tasks/README.md`.
3. קוראים את התוכנית, עונים על השאלות וכותבים "מאשרת".
4. בסוף מקבלים רשימה של מה לבדוק. עוברים עליה בדפדפן, ומשווים ל-`docs/design/demo.html`.
5. משהו לא בסדר? כותבים מה ראית ומה ציפית לראות. עדיף עם צילום מסך.
6. הכול טוב? מאשרים להעלות ל-GitHub. כשהסימן שם ירוק, לוחצים **Merge**.

## ג. דברים שכדאי לדעת

- **רוצה לשנות משהו שכבר אפיינו?** `/change` ואז מה לשנות. האפיון מתעדכן קודם, ואז הקוד.
- **נעצר באמצע**, או נגמרה המכסה של המנוי? חוזרים אחר כך ומריצים שוב את אותו `/build-step`. הוא ממשיך מהמקום שבו נעצר.
- **תיקן פעמיים ועדיין לא טוב?** `/clear`, ומתחילים שוב עם הסבר מדויק יותר. זה עובד טוב יותר מתיקון שלישי.
- **המשימות החשובות ביותר** הן 1a-04, 1c-01 ו-1c-02. כל השאר נשען עליהן, ולכן כדאי להריץ בסופן גם `/code-review`.
- **סיסמאות:** Claude Code לא רואה ולא כותב את הקובץ `.env`. במשימה הראשונה הוא יגיד לך מה למלא בו.
- **לא מכניסים שמות או מספרי זהות אמיתיים** עד שהמערכת באוויר.

## ד. מה יש בחבילה

| מה | איפה |
|---|---|
| ההוראות הקבועות ל-Claude Code | `CLAUDE.md`, `.claude/rules` |
| האפיון, מחולק לפי נושאים | `docs/spec` |
| ההדמיה, צילומי מסך וצבעים | `docs/design` |
| 41 משימות לפי הסדר | `docs/tasks` |
| שמירה אוטומטית על הכללים | `.claude/hooks`, `scripts/check.mjs` |
| שני בודקים: אחד מול האפיון, ואחד לכפילויות ובאגים | `.claude/agents` |

## ה. עוד לא הוחלט

ארבע השאלות הפתוחות נמצאות ב-`docs/spec/02-decisions.md`: נוכחות, שמירת מסמכים, משכורות ואירוח. הן לא מעכבות את תחילת הבנייה. את שאלת המשכורות כדאי לסגור לפני 1e-01, ואת השאר לפני 1e-09.
