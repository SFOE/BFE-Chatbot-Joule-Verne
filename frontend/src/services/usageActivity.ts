// Statistics for a selectable time range, derived from the activity rows the
// usage-report Lambda writes (one row per ISO week and anonymous user number).

/** [year, week, user, abteilung, sektion, events] - abteilung/sektion empty if unknown. */
export type ActivityRow = [number, number, number, string, string, number]

export interface WeekStat {
  year: number
  week: number
  events: number
  unique_users: number
  new_users: number
}

export interface OrgRow {
  abteilung: string
  events: number
  users: number
}

export interface SektionRow extends OrgRow {
  sektion: string
}

export interface RangeStats {
  weeks: WeekStat[]
  total: { events: number; unique_users: number; new_users: number }
  abteilungen: OrgRow[]
  sektionen: SektionRow[]
  unmatched: { events: number; users: number }
}

/** Sortable week number, e.g. 2026-W05 -> 202605. */
export const weekKey = (year: number, week: number): number => year * 100 + week

export const weekKeyLabel = (key: number): string =>
  `${Math.floor(key / 100)}-W${String(key % 100).padStart(2, '0')}`

const DAY_MS = 86_400_000

function isoWeekMonday(year: number, week: number): number {
  const jan4 = Date.UTC(year, 0, 4)
  const dow = new Date(jan4).getUTCDay() || 7
  return jan4 - (dow - 1) * DAY_MS + (week - 1) * 7 * DAY_MS
}

function isoWeekOf(ms: number): { year: number; week: number } {
  const d = new Date(ms)
  d.setUTCDate(d.getUTCDate() + 4 - (d.getUTCDay() || 7)) // Thursday of that week
  const yearStart = Date.UTC(d.getUTCFullYear(), 0, 1)
  return {
    year: d.getUTCFullYear(),
    week: Math.ceil(((d.getTime() - yearStart) / DAY_MS + 1) / 7),
  }
}

/** All week keys from the first to the last week in the data (weeks without usage included). */
export function allWeekKeys(rows: ActivityRow[]): number[] {
  if (!rows.length) return []
  let min = Infinity
  let max = -Infinity
  for (const [y, w] of rows) {
    const k = weekKey(y, w)
    if (k < min) min = k
    if (k > max) max = k
  }
  const keys: number[] = []
  const end = isoWeekMonday(Math.floor(max / 100), max % 100)
  for (let ms = isoWeekMonday(Math.floor(min / 100), min % 100); ms <= end; ms += 7 * DAY_MS) {
    const { year, week } = isoWeekOf(ms)
    keys.push(weekKey(year, week))
  }
  return keys
}

/** Statistics for the weeks from `fromKey` to `toKey` (inclusive). */
export function computeRange(rows: ActivityRow[], fromKey: number, toKey: number): RangeStats {
  // A user is "new" in the week of their first activity overall, not just in the range.
  const firstKey = new Map<number, number>()
  for (const [y, w, user] of rows) {
    const k = weekKey(y, w)
    const cur = firstKey.get(user)
    if (cur === undefined || k < cur) firstKey.set(user, k)
  }

  const eventsPerWeek = new Map<number, number>()
  const usersPerWeek = new Map<number, Set<number>>()
  const rangeUsers = new Set<number>()
  let rangeEvents = 0

  const abtEvents = new Map<string, number>()
  const abtUsers = new Map<string, Set<number>>()
  const sekEvents = new Map<string, SektionRow>()
  const sekUsers = new Map<string, Set<number>>()
  const unmatchedUsers = new Set<number>()
  let unmatchedEvents = 0

  for (const [y, w, user, abt, sek, events] of rows) {
    const k = weekKey(y, w)
    if (k < fromKey || k > toKey) continue
    eventsPerWeek.set(k, (eventsPerWeek.get(k) ?? 0) + events)
    if (!usersPerWeek.has(k)) usersPerWeek.set(k, new Set())
    usersPerWeek.get(k)!.add(user)
    rangeUsers.add(user)
    rangeEvents += events

    if (!abt) {
      unmatchedEvents += events
      unmatchedUsers.add(user)
      continue
    }
    abtEvents.set(abt, (abtEvents.get(abt) ?? 0) + events)
    if (!abtUsers.has(abt)) abtUsers.set(abt, new Set())
    abtUsers.get(abt)!.add(user)
    const sk = `${abt}\u0000${sek}`
    const cur = sekEvents.get(sk) ?? {
      abteilung: abt,
      sektion: sek,
      events: 0,
      users: 0,
    }
    cur.events += events
    sekEvents.set(sk, cur)
    if (!sekUsers.has(sk)) sekUsers.set(sk, new Set())
    sekUsers.get(sk)!.add(user)
  }

  const weeks: WeekStat[] = allWeekKeys(rows)
    .filter((k) => k >= fromKey && k <= toKey)
    .map((k) => {
      const users = usersPerWeek.get(k) ?? new Set<number>()
      let fresh = 0
      for (const u of users) if (firstKey.get(u) === k) fresh++
      return {
        year: Math.floor(k / 100),
        week: k % 100,
        events: eventsPerWeek.get(k) ?? 0,
        unique_users: users.size,
        new_users: fresh,
      }
    })

  let newInRange = 0
  for (const u of rangeUsers) {
    const f = firstKey.get(u)!
    if (f >= fromKey && f <= toKey) newInRange++
  }

  return {
    weeks,
    total: {
      events: rangeEvents,
      unique_users: rangeUsers.size,
      new_users: newInRange,
    },
    abteilungen: [...abtEvents.entries()]
      .map(([abteilung, events]) => ({
        abteilung,
        events,
        users: abtUsers.get(abteilung)!.size,
      }))
      .sort((a, b) => b.events - a.events),
    sektionen: [...sekEvents.entries()]
      .map(([k, s]) => ({ ...s, users: sekUsers.get(k)!.size }))
      .sort((a, b) => a.abteilung.localeCompare(b.abteilung) || b.events - a.events),
    unmatched: { events: unmatchedEvents, users: unmatchedUsers.size },
  }
}
