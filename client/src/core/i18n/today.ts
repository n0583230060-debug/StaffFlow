import { today } from '@internationalized/date'

/** The system works in Israel time, like the server's Clock. */
export const TIME_ZONE = 'Asia/Jerusalem'

/** Today's date, 'YYYY-MM-DD'. Only for display: decisions about dates are made by the server. */
export function todayIso(): string {
  return today(TIME_ZONE).toString()
}
