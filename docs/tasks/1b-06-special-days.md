# 1b-06 · הגדרות: ימים סגורים ומקוצרים

**ענף:** `task/1b-06-special-days`  ·  **אחרי:** 1b-05

## המטרה

חגים, צומות וחופשות, פעם אחת לכל הגנים או לגן אחד.

## מה לקרוא

- `docs/spec/04-schedule-engine.md`: 5.9 יום מקוצר
- `docs/spec/08-data-model.md`: 6.2 SpecialDay, 6.5
- `docs/spec/09-screens.md`: S12
- `docs/spec/14-validation.md`: יום מקוצר

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/screens/settings.html`
- `docs/design/png/settings-special-days.png`
- `docs/design/png/settings-special-day-dialog.png`

## מה לבנות

- [ ] הטבלאות SpecialDay ו-SpecialDayHours, והפעולות AddSpecialDay ו-RemoveSpecialDay.
- [ ] חלון אחד להוספה ולעריכה: סגור או מקוצר, שם, איפה, טווח, ובמקוצר שעות לכל משמרת או "לא פועלת".
- [ ] MonthCalendar, שתשמש גם ב-1d-02 וב-1e-03. כאן היא מציגה את הימים המיוחדים.
- [ ] פונקציית השעות: יום של הגן גובר על יום כללי, והשעות של עובדת נחתכות לפי היום המקוצר.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [ ] בדיקה לדוגמה של ערב פסח מסעיף 5.9: מי שמתחילה ב-08:00 עובדת 08:00-11:00.
- [ ] שני ימים כלליים לאותו תאריך נחסמים.

## מה נחמה בודקת

1. להגדיר יום מקוצר לכל הגנים ויום סגור לגן אחד באותו תאריך.
