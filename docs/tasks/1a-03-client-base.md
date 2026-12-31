# 1a-03 · בסיס המסכים: עיצוב, טקסטים ורכיבים משותפים

**ענף:** `task/1a-03-client-base`  ·  **אחרי:** 1a-02

## המטרה

כל הצבעים, הטקסטים ורכיבי הבסיס, פעם אחת, בדיוק במראה של ההדמיה.

## מה לקרוא

- `docs/spec/13-components.md`
- `docs/spec/12-architecture.md`: 10.5, 10.6
- `docs/spec/09-screens.md`: 7.1

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/styles.css`
- `docs/design/field-checks.js`
- `docs/design/shared/confirm-and-password.html`
- `docs/design/png/home.png`
- `docs/design/png/dark-home.png`
- `docs/design/png/staff-new--errors.png`

## מה לבנות

- [x] משתני העיצוב מתוך docs/design/styles.css, ב-client/src/core/theme: בהיר, כהה וארבעה צבעי רשת. גופן Rubik מותקן כחבילה (fontsource), לא מכתובת חיצונית.
- [x] i18next עם he.json בלבד. dir נקבע לפי השפה. פונקציות תצוגה לתאריך, יום, שעות ומספר במקום אחד.
- [x] רכיבים ב-client/src/shared/components על בסיס React Aria: Button, IconButton, FormField (כוכבית, הסבר, שגיאה), TextField, Select, ComboBox, DateField עם לוח שנה, TimeField, Switch, SegmentedControl, Tabs, Table, Card, Dialog, ConfirmDialog, EmptyState, AlertBanner, Toast, Skeleton, Tag, SearchField, PageHeader, FileButton.
- [x] Dialog אחד לכל החלונות: נסגר ב-X, ב"ביטול" וב-Esc, מחזיר את הפוקוס, והתוכן נגלל בין כותרת לכפתורים קבועים. עם שינויים שלא נשמרו הוא שואל לפני סגירה.
- [x] Toast נעלם אחרי 6 שניות, נשאר כשהעכבר או הפוקוס עליו, ויש בו סגירה.
- [x] דף /dev/components, רק בפיתוח, שמציג כל רכיב בכל מצב.
- [x] פקודה npm run shot -- <נתיב> <שם>, על בסיס Playwright, ששומרת ב-client/.shots צילומי מסך: מחשב בהיר, מחשב כהה וטלפון. היא משמשת בכל משימת מסך.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [x] דף הרכיבים נראה כמו ההדמיה, בבהיר, בכהה ובארבעת הצבעים.
- [x] axe לא מוצא שגיאות בדף, ואפשר לעבור על כולו במקלדת.
- [x] אין צבע, טקסט בעברית או margin-left/right בתוך רכיב.

## מה נחמה בודקת

1. לפתוח http://localhost:5173/dev/components ולעבור בין בהיר לכהה. להשוות ל-docs/design/demo.html.
