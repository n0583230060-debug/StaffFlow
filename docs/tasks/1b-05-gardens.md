# 1b-05 · גנים: רשימה, גן חדש ופרטים

**ענף:** `task/1b-05-gardens`  ·  **אחרי:** 1b-04

## המטרה

ניהול הגנים והמשמרות של כל גן.

## מה לקרוא

- `docs/spec/09-screens.md`: S3, S4 לשונית פרטים, S5
- `docs/spec/08-data-model.md`: 6.3 Garden, GardenShift, GardenShiftDayHours
- `docs/spec/14-validation.md`: פרטי גן
- `docs/spec/11-api.md`: "גנים"

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/screens/gardens.html`
- `docs/design/screens/garden.html`
- `docs/design/png/gardens.png`
- `docs/design/png/gardens--table.png`
- `docs/design/png/garden-details.png`

## מה לבנות

- [ ] רשימה עם חיפוש ומעבר בין כרטיסים לטבלה. גן חדש. כרטיס גן עם לשונית "פרטים" בלבד.
- [ ] GardenForm אחד ליצירה ולעריכה. לכל סוג משמרת: מתג פעילה, מינימום עובדות ו"שעות שונות לגן הזה" עם ShiftHoursTable. מה שנפתח נסגר באותו כפתור.
- [ ] סגירת גן בתאריך, במקום מחיקה.
- [ ] הפעולות OpenGardenShift, CloseGardenShift ו-SetGardenShiftHours.
- [ ] "אם הגן" ו"מצב היום" יחוברו ב-1c-03 וב-1c-09. עד אז לא מציגים להם מקום ריק.
- [ ] הקישור (foreign key) מ-`user_garden_scope.garden_id` לטבלת Garden. העמודה כבר קיימת מ-1a-04. משתמשים ב-`tenant_fk`.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [ ] פונקציית השעות מחזירה את שעות הגן אם הוגדרו, ואחרת את השעות הכלליות.
- [ ] שם גן כפול נחסם בטופס, בשרת ובבסיס הנתונים.

## מה נחמה בודקת

1. להוסיף גן, להפעיל בו שתי משמרות ולתת לאחת שעות אחרות.
