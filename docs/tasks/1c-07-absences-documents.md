# 1c-07 · מסך היעדרויות ומסמכים להיעדרות

**ענף:** `task/1c-07-absences-documents`  ·  **אחרי:** 1c-06

## המטרה

כל ההיעדרויות במקום אחד, עם אישורים וייצוא לאקסל.

## מה לקרוא

- `docs/spec/09-screens.md`: S9, S7 היעדרויות
- `docs/spec/07-documents-import.md`: 5.14
- `docs/spec/10-reports.md`: 8.3, 8.4
- `docs/spec/11-api.md`: "היעדרויות"

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/screens/absences.html`
- `docs/design/screens/staff-card.html`
- `docs/design/png/absences.png`
- `docs/design/png/staff-card-absences.png`

## מה לבנות

- [ ] AbsencesTable אחת, למסך הראשי ולכרטיס העובדת. סינון שנשמר בכתובת הדף, כולל "רק בלי אישור".
- [ ] DocumentsPanel בתוך AbsenceDialog, עם צפייה, החלפה, מחיקה ושחזור. "עוד לא צורף אישור" ליד סיבה שמצפה לו.
- [ ] /admin/absences/:id פותח את המסך עם החלון.
- [ ] ייצוא לאקסל לפי הסינון, עם הלוגו ושם הרשת. ימי העבודה נספרים מ-ScheduleResolver.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [ ] יום חופשי ויום סגור בתוך שבוע מחלה לא נספרים.
- [ ] הקובץ והמסך מגיעים מאותה שאילתה.

## מה נחמה בודקת

1. לצרף אישור להיעדרות, לסנן "רק בלי אישור" ולייצא.
