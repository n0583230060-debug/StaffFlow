# 1c-04 · כרטיס גן: לשונית יום

**ענף:** `task/1c-04-garden-day`  ·  **אחרי:** 1c-03

## המטרה

מי נמצאת בגן בכל תאריך, ושינוי מהיר לאותו יום.

## מה לקרוא

- `docs/spec/09-screens.md`: S4 יום
- `docs/spec/05-absence-replacement.md`: "הסרה" אינה היעדרות
- `docs/spec/13-components.md`: ShiftCard, StaffChip, StaffPicker, DateNavigator

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/screens/garden.html`
- `docs/design/shared/staff-picker.html`
- `docs/design/png/garden-day.png`
- `docs/design/png/garden-day--open.png`
- `docs/design/png/garden-day--remove.png`
- `docs/design/png/dark-garden-day.png`
- `docs/design/png/staff-picker.png`
- `docs/design/png/phone-manager-garden.png`

## מה לבנות

- [ ] DateNavigator שמסתנכרן עם כתובת הדף. ShiftCard לכל משמרת, וכולן יחד על המסך. StaffChip עם תפקיד ומקור.
- [ ] "החלפת עובדת" (יחובר לחלון ההיעדרות ב-1c-05), ואייקון + שהופך ל-− ופותח וסוגר: שינוי שעות, הוספת עובדת למשמרת, הסרה מהמשמרת.
- [ ] ברירת המחדל "רק בתאריך הזה", עם מעבר ל"קבוע". הסרה מזכירה שהיא לא נרשמת כהיעדרות.
- [ ] יום סגור ויום מקוצר עם השם שלהם. משמרת חסרה עם אייקון וטקסט.
- [ ] StaffPicker אחד לכל המערכת: רק הרשימה נגללת, והאזהרה מופיעה בתיבה בולטת מתחת לשם.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [ ] הכפתורים + ו-− עובדים גם במקלדת, וקורא מסך אומר אם זה פתוח.
- [ ] כל פתיחה של אפשרות אחת סוגרת את הקודמת.

## מה נחמה בודקת

1. לבחור תאריך בשבוע הבא, להוסיף עובדת, להסיר אותה, ולבדוק ששבוע אחר לא השתנה.
