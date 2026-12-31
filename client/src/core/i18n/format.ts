// The only place that turns dates, hours and numbers into text on the screen (spec 10.5).
// Dates come as 'YYYY-MM-DD' and hours as 'HH:MM' or 'HH:MM:SS', the way the server sends them.
import i18n from './i18n'

const LOCALES: Record<string, string> = { he: 'he-IL' }

function locale(): string {
  return LOCALES[i18n.language] ?? i18n.language
}

/** Noon UTC of the date, so the browser's time zone never moves it to another day. */
function toUtc(isoDate: string): Date {
  const [y, m, d] = isoDate.split('-').map(Number)
  return new Date(Date.UTC(y ?? 0, (m ?? 1) - 1, d ?? 1, 12))
}

function dateText(isoDate: string, options: Intl.DateTimeFormatOptions): string {
  return new Intl.DateTimeFormat(locale(), { ...options, timeZone: 'UTC' }).format(toUtc(isoDate))
}

/** 13.1.2027 */
export function formatDate(isoDate: string): string {
  return dateText(isoDate, { day: 'numeric', month: 'numeric', year: 'numeric' })
}

/** 13 בינואר */
export function formatDayMonth(isoDate: string): string {
  return dateText(isoDate, { day: 'numeric', month: 'long' })
}

/** רביעי. The names are in he.json, because the design shows them without the word for "day". */
export function formatWeekday(isoDate: string): string {
  return i18n.t(`format.weekday.${toUtc(isoDate).getUTCDay()}`)
}

/** רביעי, 13 בינואר */
export function formatWeekdayDate(isoDate: string): string {
  return i18n.t('format.weekdayDate', {
    weekday: formatWeekday(isoDate),
    date: formatDayMonth(isoDate),
  })
}

/** 7:30 */
export function formatTime(time: string): string {
  const [h, m] = time.split(':')
  return `${Number(h)}:${m ?? '00'}`
}

/** 7:30-12:30 */
export function formatTimeRange(start: string, end: string): string {
  return i18n.t('format.timeRange', { start: formatTime(start), end: formatTime(end) })
}

export function formatNumber(value: number): string {
  return new Intl.NumberFormat(locale(), { maximumFractionDigits: 2 }).format(value)
}
