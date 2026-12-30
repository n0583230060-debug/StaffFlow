# 1c-03 · שיבוץ קבוע: כרטיס עובדת, עובדת חדשה ואם הגן

**ענף:** `task/1c-03-fixed-assignments`  ·  **אחרי:** 1c-02

## המטרה

כאן נקבע מי עובדת איפה בכל שבוע.

## מה לקרוא

- `docs/spec/09-screens.md`: S7 שיבוצים קבועים ועובדת חדשה חלק 2, S4 פרטים
- `docs/spec/04-schedule-engine.md`: 5.3
- `docs/spec/08-data-model.md`: 6.3 אם הגן
- `docs/spec/13-components.md`: AssignmentDialog, StaffPlacementForm

העיצוב (הסבר ב-`docs/design/README.md`):

- `docs/design/screens/staff-card.html`
- `docs/design/screens/staff-new.html`
- `docs/design/screens/garden.html`
- `docs/design/png/staff-card-assignments.png`
- `docs/design/png/staff-new.png`
- `docs/design/png/garden-details.png`

## מה לבנות

- [ ] לשונית "שיבוצים קבועים": טבלה, שבוע לדוגמה, "+ שיבוץ", עריכה וסיום.
- [ ] StaffPlacementForm בעובדת חדשה: גן קבוע עם יום חופשי ומשלימה, או גן אחר בכל יום. כל החלקים נשמרים יחד, בסט אחד.
- [ ] שדה "אם הגן" בכרטיס הגן (SetLead). היא מחושבת ולא נשמרת.
- [ ] סיום העסקה, סגירת גן ומחיקת סוג משמרת מראים את השיבוצים העתידיים ומסיימים אותם.
- [ ] עמודת הגנים ברשימת העובדות, ושם אם הגן ברשימת הגנים.

## תנאי סיום

כל תנאי צריך בדיקה אוטומטית שמוכיחה אותו, או צילום מסך אם הוא על מראה.

- [ ] הדוגמה של רחל ולאה מסעיף 5.3 נוצרת ממסך אחד, ובכל שלישי מופיעה לאה.
- [ ] כשיש התנגשות באמצע, גם העובדת החדשה לא נוצרת עד שפותרים.

## מה נחמה בודקת

1. להוסיף עובדת עם יום חופשי ומשלימה, ולראות את "כך נראה שבוע רגיל".
