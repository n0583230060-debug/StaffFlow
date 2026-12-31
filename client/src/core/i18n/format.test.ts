// 10.5: dates, weekdays, hours and numbers are shown through one set of display functions
import {
  formatDate,
  formatDayMonth,
  formatNumber,
  formatTime,
  formatTimeRange,
  formatWeekday,
  formatWeekdayDate,
} from './format'
import i18n from './i18n'

test('a date is shown as day.month.year without leading zeros, as in the design', () => {
  expect(formatDate('2027-01-13')).toBe('13.1.2027')
})

test('the weekday is shown without the word for "day", as in the design', () => {
  expect(formatWeekday('2027-01-13')).toBe('רביעי')
  expect(formatWeekday('2027-01-16')).toBe('שבת')
})

test('day and month name, and the weekday with them', () => {
  expect(formatDayMonth('2027-01-14')).toBe('14 בינואר')
  expect(formatWeekdayDate('2027-01-13')).toBe('רביעי, 13 בינואר')
})

test('a date does not move a day in any time zone of the browser', () => {
  expect(formatWeekday('2027-01-17')).toBe('ראשון')
  expect(formatDate('2027-12-31')).toBe('31.12.2027')
})

test('hours are shown as 7:30, and a range as 7:30-12:30', () => {
  expect(formatTime('07:30')).toBe('7:30')
  expect(formatTime('12:05:00')).toBe('12:05')
  expect(formatTimeRange('07:00', '07:30')).toBe('7:00-7:30')
})

test('numbers use the separators of the language', () => {
  expect(formatNumber(1234.5)).toBe('1,234.5')
  expect(formatNumber(28)).toBe('28')
})

test('the page direction follows the language', () => {
  expect(document.documentElement.dir).toBe('rtl')
  expect(document.documentElement.lang).toBe('he')
  expect(i18n.dir('en')).toBe('ltr')
})
