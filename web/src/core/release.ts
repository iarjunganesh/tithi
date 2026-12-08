// Loads a v1 release (manifest, pakshas, tithis) and refuses anything that could hide a gap or mix data.
import Ajv2020, { type ValidateFunction } from "ajv/dist/2020";
import { addDays, parseDate, type WallTime } from "./time";

export interface Gap {
  first: string;
  last: string;
  reason: string;
}

export interface Coverage {
  first: string;
  last: string;
  gaps: Gap[];
}

export interface Manifest {
  schema_version: "0.1";
  release_id: string;
  edition_id: string;
  status: "synthetic" | "released";
  source_timezone: "Asia/Kolkata";
  coverage: { tithis: Coverage; pakshas: Coverage };
  rule_versions: Record<string, string>;
  approved_on: string | null;
}

export interface PrintedTime {
  raw: string;
  ist: WallTime | null; // null: printed, but no approved reading yet
}

export interface PakshaItem {
  id: string;
  source_date: string;
  where: "table" | "row" | "both";
  text_kn: string;
  text_en: string | null;
  printed_time: PrintedTime | null;
}

export interface Paksha {
  id: string;
  sequence: number;
  header: {
    samvatsara: string;
    ayana: string;
    rtu: string;
    month: string;
    month_label: "ಅಧಿಕ" | "ನಿಜ" | null;
    paksha: "SHUKLA" | "KRISHNA";
    raw: string;
  };
  first_source_date: string;
  last_source_date: string;
  items: PakshaItem[];
}

export interface TithiEntry {
  tithi_id: string;
  raw: string;
}

export interface Day {
  source_date: string;
  weekday_raw: string;
  paksha_id: string;
  tithis: TithiEntry[];
  pages: { pdf: number; printed: number | null };
}

export interface Release {
  manifest: Manifest;
  pakshas: Paksha[];
  days: Day[];
  dayByDate: ReadonlyMap<string, Day>;
  pakshaById: ReadonlyMap<string, Paksha>;
  pakshaByDate: ReadonlyMap<string, Paksha>;
}

export interface ReleaseFiles {
  manifest: unknown;
  pakshas: unknown;
  tithis: unknown;
}

export interface ReleaseSchemas {
  manifest: object;
  pakshas: object;
  tithis: object;
}

export class ReleaseError extends Error {
  readonly problems: string[];
  constructor(problems: string[]) {
    super(`release refused:\n${problems.join("\n")}`);
    this.name = "ReleaseError";
    this.problems = problems;
  }
}

const NAMES = ["manifest", "pakshas", "tithis"] as const;
const compiled = new WeakMap<ReleaseSchemas, Record<(typeof NAMES)[number], ValidateFunction>>();

function validators(schemas: ReleaseSchemas) {
  let v = compiled.get(schemas);
  if (!v) {
    const ajv = new Ajv2020({ allErrors: true, strict: true, allowUnionTypes: true });
    v = { manifest: ajv.compile(schemas.manifest), pakshas: ajv.compile(schemas.pakshas), tithis: ajv.compile(schemas.tithis) };
    compiled.set(schemas, v);
  }
  return v;
}

function* datesOf(first: string, last: string): Generator<string> {
  for (let d = first; d <= last; d = addDays(d, 1)) yield d;
}

function gapOf(coverage: Coverage, date: string): Gap | undefined {
  return coverage.gaps.find((g) => g.first <= date && date <= g.last);
}

function inRange(coverage: Coverage, date: string): boolean {
  return coverage.first <= date && date <= coverage.last;
}

function checkCoverage(name: string, c: Coverage, problems: string[]): void {
  if (c.last < c.first) problems.push(`${name} coverage: last ${c.last} is before first ${c.first}`);
  for (const g of c.gaps) {
    if (g.last < g.first) problems.push(`${name} coverage: gap ending ${g.last} is before its start ${g.first}`);
    if (!inRange(c, g.first) || !inRange(c, g.last)) problems.push(`${name} coverage: gap ${g.first}..${g.last} lies outside coverage`);
  }
}

function allDates(m: Manifest, pakshas: Paksha[], days: Day[]): [string, string][] {
  const out: [string, string][] = [];
  if (m.approved_on !== null) out.push(["manifest approval", m.approved_on]);
  for (const name of ["tithis", "pakshas"] as const) {
    const c = m.coverage[name];
    out.push([`${name} coverage first`, c.first], [`${name} coverage last`, c.last]);
    for (const g of c.gaps) out.push([`${name} gap`, g.first], [`${name} gap`, g.last]);
  }
  for (const p of pakshas) {
    out.push([`paksha ${p.id} first`, p.first_source_date], [`paksha ${p.id} last`, p.last_source_date]);
    for (const i of p.items) {
      out.push([`item ${i.id}`, i.source_date]);
      if (i.printed_time?.ist) out.push([`item ${i.id} IST time`, i.printed_time.ist.date]);
    }
  }
  for (const d of days) out.push(["Tithi record", d.source_date]);
  return out;
}

function checkSchemas(files: ReleaseFiles, schemas: ReleaseSchemas): void {
  const v = validators(schemas);
  const problems = NAMES.flatMap((name) =>
    v[name](files[name]) ? [] : (v[name].errors ?? []).map((e) => `${name}: ${e.instancePath || "/"} ${e.message ?? "invalid"}`),
  );
  if (problems.length) throw new ReleaseError(problems);
}

function checkManifest(manifest: Manifest, editions: Record<string, string>, allowSynthetic: boolean, problems: string[]): void {
  if (manifest.status === "synthetic" && !allowSynthetic) problems.push("manifest: synthetic data is not allowed here");
  if (manifest.status === "released" && manifest.approved_on === null) problems.push("manifest: released without an approval date");
  for (const [name, edition] of Object.entries(editions)) {
    if (edition !== manifest.edition_id) problems.push(`${name}: edition ${edition} differs from the manifest's ${manifest.edition_id}`);
  }
}

function checkCalendarDates(manifest: Manifest, pakshas: Paksha[], days: Day[], problems: string[]): void {
  const before = problems.length;
  for (const [where, date] of allDates(manifest, pakshas, days)) {
    try {
      parseDate(date);
    } catch {
      problems.push(`${where}: not a calendar date: ${date}`);
    }
  }
  // Later checks walk date ranges; stop here rather than walk impossible ones.
  if (problems.length > before) throw new ReleaseError(problems);
}

/** Pakshas run 1..n in date order; every covered date sits in exactly one paksha; none in a gap or outside coverage. */
function indexPakshas(pakshas: Paksha[], pc: Coverage, problems: string[]) {
  if (pakshas.some((p, i) => p.sequence !== i + 1)) problems.push("pakshas: sequence must run 1..n without gaps or repeats");
  pakshas.forEach((p, i) => {
    const prev = pakshas[i - 1];
    if (prev && p.first_source_date <= prev.last_source_date) {
      problems.push(`paksha ${p.id} (sequence ${p.sequence}) starts before paksha ${prev.id} (sequence ${prev.sequence}) ends`);
    }
  });
  const byId = new Map<string, Paksha>();
  const byDate = new Map<string, Paksha>();
  for (const p of pakshas) {
    if (byId.has(p.id)) problems.push(`duplicate paksha ${p.id}`);
    byId.set(p.id, p);
    if (p.last_source_date < p.first_source_date) problems.push(`paksha ${p.id}: last date is before first date`);
    for (const d of datesOf(p.first_source_date, p.last_source_date)) {
      if (!inRange(pc, d)) problems.push(`paksha ${p.id}: ${d} is outside pakshas coverage`);
      else if (gapOf(pc, d)) problems.push(`paksha ${p.id}: ${d} is inside a declared gap`);
      const other = byDate.get(d);
      if (other) problems.push(`${d} is in more than one paksha (${other.id}, ${p.id})`);
      else byDate.set(d, p);
    }
  }
  for (const d of datesOf(pc.first, pc.last)) {
    if (!gapOf(pc, d) && !byDate.has(d)) problems.push(`${d} is covered but in no paksha`);
  }
  return { byId, byDate };
}

/** Item IDs are unique and every item is dated inside its own paksha. */
function checkItems(pakshas: Paksha[], problems: string[]): void {
  const ids = new Set<string>();
  for (const p of pakshas) {
    for (const i of p.items) {
      if (ids.has(i.id)) problems.push(`duplicate item ${i.id}`);
      ids.add(i.id);
      if (i.source_date < p.first_source_date || i.source_date > p.last_source_date) {
        problems.push(`item ${i.id} (${i.source_date}) is outside paksha ${p.id}`);
      }
    }
  }
}

/** Exactly one Tithi record per covered date, none in a gap or outside coverage, each filed under its own paksha. */
function indexDays(days: Day[], tc: Coverage, pakshaById: ReadonlyMap<string, Paksha>, problems: string[]) {
  const byDate = new Map<string, Day>();
  for (const d of days) {
    const date = d.source_date;
    if (byDate.has(date)) problems.push(`duplicate Tithi record: ${date}`);
    byDate.set(date, d);
    const gap = gapOf(tc, date);
    if (!inRange(tc, date)) problems.push(`outside coverage: Tithi record ${date}`);
    else if (gap) problems.push(`declared gap (${gap.reason}) holds a Tithi record: ${date}`);
    const p = pakshaById.get(d.paksha_id);
    if (!p || date < p.first_source_date || date > p.last_source_date) {
      problems.push(`${date} is filed under ${d.paksha_id}, which doesn't contain it`);
    }
  }
  for (const d of datesOf(tc.first, tc.last)) {
    if (!gapOf(tc, d) && !byDate.has(d)) problems.push(`missing Tithi record for covered date ${d}`);
  }
  return byDate;
}

/** Validates the three release files and builds lookup indexes. Throws ReleaseError listing every problem found. */
export function loadRelease(files: ReleaseFiles, schemas: ReleaseSchemas, options: { allowSynthetic?: boolean } = {}): Release {
  checkSchemas(files, schemas);
  const manifest = files.manifest as Manifest;
  const pakshaFile = files.pakshas as { edition_id: string; pakshas: Paksha[] };
  const tithiFile = files.tithis as { edition_id: string; days: Day[] };
  const pakshas = [...pakshaFile.pakshas].sort((a, b) => a.sequence - b.sequence);
  const days = [...tithiFile.days].sort((a, b) => a.source_date.localeCompare(b.source_date));
  const problems: string[] = [];

  checkManifest(manifest, { pakshas: pakshaFile.edition_id, tithis: tithiFile.edition_id }, options.allowSynthetic ?? false, problems);
  checkCalendarDates(manifest, pakshas, days, problems);
  checkCoverage("tithis", manifest.coverage.tithis, problems);
  checkCoverage("pakshas", manifest.coverage.pakshas, problems);
  const { byId: pakshaById, byDate: pakshaByDate } = indexPakshas(pakshas, manifest.coverage.pakshas, problems);
  checkItems(pakshas, problems);
  const dayByDate = indexDays(days, manifest.coverage.tithis, pakshaById, problems);

  if (problems.length) throw new ReleaseError(problems);
  return { manifest, pakshas, days, dayByDate, pakshaById, pakshaByDate };
}
