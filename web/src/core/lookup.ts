// v1 lookups: by source date and by paksha, with an explicit reason whenever data is unavailable.
import type { Coverage, Day, Paksha, PakshaItem, Release } from "./release";
import { addDays, parseDate, readerClock, type ReaderClock } from "./time";

export type Unavailable =
  | { status: "unavailable"; reason: "before_coverage" | "after_coverage" }
  | { status: "unavailable"; reason: "gap"; detail: string };

export type DayResult = { status: "available"; day: Day; paksha: Paksha } | Unavailable;
export type PakshaResult = { status: "available"; paksha: Paksha } | Unavailable;

export interface UpcomingItem {
  item: PakshaItem;
  paksha: Paksha;
}

/** A stretch of dates whose items are unknown, so "no items" there must not be shown as "none". */
export type UnknownSpan =
  | { first: string; last: string; reason: "before_coverage" }
  | { first: string; last: string; reason: "gap"; detail: string };

export interface Upcoming {
  items: UpcomingItem[];
  unknownSpans: UnknownSpan[]; // unknown stretches between `from` and the last item returned (or coverage end)
  reachedCoverageEnd: boolean; // fewer items than asked because paksha coverage ends
  coverageLast: string;
}

export type ItemClock =
  | { status: "available"; raw: string; clock: ReaderClock }
  | { status: "unread"; raw: string } // printed, but no approved reading: show the raw text only
  | { status: "none" };

function unavailable(coverage: Coverage, date: string): Unavailable | undefined {
  if (date < coverage.first) return { status: "unavailable", reason: "before_coverage" };
  if (date > coverage.last) return { status: "unavailable", reason: "after_coverage" };
  const gap = coverage.gaps.find((g) => g.first <= date && date <= g.last);
  return gap ? { status: "unavailable", reason: "gap", detail: gap.reason } : undefined;
}

/** The printed Tithi record of a source date, or why there is none. */
export function getDay(release: Release, date: string): DayResult {
  parseDate(date);
  const missing = unavailable(release.manifest.coverage.tithis, date);
  if (missing) return missing;
  const day = release.dayByDate.get(date)!; // loadRelease guarantees a record for every covered date
  return { status: "available", day, paksha: release.pakshaById.get(day.paksha_id)! };
}

/** The paksha holding a source date, or why there is none. */
export function pakshaForDate(release: Release, date: string): PakshaResult {
  parseDate(date);
  const missing = unavailable(release.manifest.coverage.pakshas, date);
  if (missing) return missing;
  return { status: "available", paksha: release.pakshaByDate.get(date)! };
}

export function getPaksha(release: Release, id: string): Paksha | undefined {
  return release.pakshaById.get(id);
}

/**
 * ಪಕ್ಷ ವಿಶೇಷ items dated on or after `from`, in date order (release order within a date), with every unknown
 * stretch passed on the way: before coverage, or a declared gap up to the last item returned (or coverage end).
 */
export function upcomingItems(release: Release, from: string, limit: number): Upcoming {
  parseDate(from);
  if (!Number.isInteger(limit) || limit < 1) throw new RangeError(`limit must be a positive integer: ${limit}`);
  const coverage = release.manifest.coverage.pakshas;
  const items = release.pakshas
    .flatMap((paksha) => paksha.items.map((item) => ({ item, paksha })))
    .filter(({ item }) => item.source_date >= from)
    .sort((a, b) => a.item.source_date.localeCompare(b.item.source_date)) // stable: release order within a date
    .slice(0, limit);
  const reachedCoverageEnd = items.length < limit;
  const scannedTo = reachedCoverageEnd ? coverage.last : items[items.length - 1]!.item.source_date;

  const unknownSpans: UnknownSpan[] = [];
  if (from < coverage.first) unknownSpans.push({ first: from, last: addDays(coverage.first, -1), reason: "before_coverage" });
  for (const g of [...coverage.gaps].sort((a, b) => a.first.localeCompare(b.first))) {
    if (g.last >= from && g.first <= scannedTo) unknownSpans.push({ first: g.first, last: g.last, reason: "gap", detail: g.reason });
  }
  return { items, unknownSpans, reachedCoverageEnd, coverageLast: coverage.last };
}

/** An item's printed IST time as printed (Mysuru) and on the reader's clock, only when its reading is approved. */
export function itemClock(item: PakshaItem, readerZone: string): ItemClock {
  const t = item.printed_time;
  if (!t) return { status: "none" };
  if (!t.ist) return { status: "unread", raw: t.raw };
  return { status: "available", raw: t.raw, clock: readerClock(t.ist, readerZone) };
}
