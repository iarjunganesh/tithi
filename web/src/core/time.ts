// Time helpers for v1: a reader's local date, and printed IST times on the reader's clock.
// Every conversion goes through IANA zones (Intl); no offset is ever hard-coded.

export const SOURCE_ZONE = "Asia/Kolkata";

export interface WallTime {
  date: string; // YYYY-MM-DD
  time: string; // HH:MM, 24-hour
}

export interface ZonedTime extends WallTime {
  zone: string;
  offset: string; // e.g. +05:30, -08:00
}

export interface ReaderClock {
  mysuru: ZonedTime;
  reader: ZonedTime;
  dayShift: -1 | 0 | 1; // reader's date relative to the printed (Mysuru) date
}

const DATE_RE = /^(\d{4})-(\d{2})-(\d{2})$/;
const TIME_RE = /^([01]\d|2[0-3]):([0-5]\d)$/;
const MINUTE = 60_000;
const DAY = 24 * 60 * MINUTE;

const formatters = new Map<string, Intl.DateTimeFormat>();

function formatter(zone: string): Intl.DateTimeFormat {
  let f = formatters.get(zone);
  if (!f) {
    // Throws RangeError for an unknown zone.
    f = new Intl.DateTimeFormat("en-US", {
      timeZone: zone,
      hourCycle: "h23",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
    });
    // Intl also accepts fixed offsets such as "+04:00"; they can't follow DST, so only IANA zone names pass.
    if (/^[+\-\u2212]/.test(f.resolvedOptions().timeZone)) throw new RangeError(`fixed offsets aren't time zones: ${zone}`);
    formatters.set(zone, f);
  }
  return f;
}

/** Wall-clock fields of an instant in a zone, as if they were UTC (milliseconds). */
function wallAsUtc(instant: number, zone: string): number {
  const parts: Record<string, number> = {};
  for (const p of formatter(zone).formatToParts(new Date(instant))) {
    if (p.type !== "literal") parts[p.type] = Number(p.value);
  }
  return Date.UTC(parts.year!, parts.month! - 1, parts.day!, parts.hour!, parts.minute!, parts.second!);
}

function offsetMinutes(instant: number, zone: string): number {
  return Math.round((wallAsUtc(instant, zone) - Math.floor(instant / 1000) * 1000) / MINUTE);
}

function formatOffset(minutes: number): string {
  const sign = minutes < 0 ? "-" : "+";
  const abs = Math.abs(minutes);
  return `${sign}${String(Math.floor(abs / 60)).padStart(2, "0")}:${String(abs % 60).padStart(2, "0")}`;
}

function pad(n: number): string {
  return String(n).padStart(2, "0");
}

function isoDate(ms: number): string {
  const d = new Date(ms);
  return `${d.getUTCFullYear()}-${pad(d.getUTCMonth() + 1)}-${pad(d.getUTCDate())}`;
}

/** Parses YYYY-MM-DD strictly (real calendar dates only) to UTC midnight in milliseconds. */
export function parseDate(date: string): number {
  const m = DATE_RE.exec(date);
  if (!m) throw new TypeError(`malformed date: ${date}`);
  const [y, mo, d] = [Number(m[1]), Number(m[2]), Number(m[3])];
  const ms = Date.UTC(y, mo - 1, d);
  if (isoDate(ms) !== date) throw new TypeError(`not a calendar date: ${date}`);
  return ms;
}

/** The calendar date `n` days after `date` (negative goes back). */
export function addDays(date: string, n: number): string {
  return isoDate(parseDate(date) + n * DAY);
}

function parseTime(time: string): number {
  const m = TIME_RE.exec(time);
  if (!m) throw new TypeError(`malformed time: ${time}`);
  return (Number(m[1]) * 60 + Number(m[2])) * MINUTE;
}

/** Calendar date of an instant in a zone. A local day is half-open: midnight belongs to the new day. */
export function localDate(instant: Date, zone: string): string {
  return isoDate(wallAsUtc(instant.getTime(), zone));
}

function zoned(instant: number, zone: string): ZonedTime {
  const wall = wallAsUtc(instant, zone);
  const d = new Date(wall);
  return {
    date: isoDate(wall),
    time: `${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`,
    zone,
    offset: formatOffset(offsetMinutes(instant, zone)),
  };
}

/** The instant a wall time names in a zone. Throws if a DST change skips or repeats it. */
export function wallTimeToInstant(date: string, time: string, zone: string): Date {
  const wall = parseDate(date) + parseTime(time);
  const offsets = new Set([wall - DAY, wall, wall + DAY].map((t) => offsetMinutes(t, zone)));
  const matches = [...offsets].map((o) => wall - o * MINUTE).filter((t) => wallAsUtc(t, zone) === wall);
  const unique = [...new Set(matches)];
  if (unique.length === 0) throw new Error(`nonexistent wall time ${date} ${time} in ${zone}`);
  if (unique.length > 1) throw new Error(`ambiguous wall time ${date} ${time} in ${zone}`);
  return new Date(unique[0]!);
}

/** A printed IST time, as printed (labelled Mysuru) and on the reader's clock. */
export function readerClock(ist: WallTime, readerZone: string): ReaderClock {
  const instant = wallTimeToInstant(ist.date, ist.time, SOURCE_ZONE).getTime();
  const mysuru = zoned(instant, SOURCE_ZONE);
  const reader = zoned(instant, readerZone);
  const shift = Math.round((parseDate(reader.date) - parseDate(mysuru.date)) / DAY);
  if (shift < -1 || shift > 1) throw new Error(`unexpected day shift ${shift}`);
  return { mysuru, reader, dayShift: shift as -1 | 0 | 1 };
}
