import { describe, expect, test } from "vitest";
import { loadRelease, ReleaseError } from "./release";
import { releaseSchemas, syntheticFiles } from "../../test/fixture";

const schemas = releaseSchemas();
type Files = ReturnType<typeof syntheticFiles>;

function problemsAfter(change: (f: Files) => void): string[] {
  const files = syntheticFiles();
  change(files);
  try {
    loadRelease(files, schemas, { allowSynthetic: true });
  } catch (e) {
    if (e instanceof ReleaseError) return e.problems;
    throw e;
  }
  return [];
}

const day = (f: Files, date: string) => f.tithis.days.find((d: any) => d.source_date === date);

describe("loadRelease", () => {
  test("loads the synthetic fixture when synthetic data is allowed", () => {
    const release = loadRelease(syntheticFiles(), schemas, { allowSynthetic: true });
    expect(release.pakshas.map((p) => p.id)).toEqual(["P01", "P02"]);
    expect(release.days).toHaveLength(9);
  });

  test("refuses synthetic data unless allowed", () => {
    expect(() => loadRelease(syntheticFiles(), schemas)).toThrow(/synthetic/);
  });

  test("refuses a released manifest without an approval date", () => {
    const problems = problemsAfter((f) => (f.manifest.status = "released"));
    expect(problems).toContainEqual(expect.stringMatching(/released without an approval date/));
  });

  test("refuses a Tithi file from another stream", () => {
    const problems = problemsAfter((f) => (f.tithis.stream = "ONTIKOPPAL_DRIGGANITA"));
    expect(problems.some((p) => p.startsWith("tithis:"))).toBe(true);
  });

  test("refuses files from different editions", () => {
    expect(problemsAfter((f) => (f.pakshas.edition_id = "other-edition"))).toContainEqual(expect.stringMatching(/edition/));
  });

  test("refuses a covered date with no Tithi record", () => {
    const problems = problemsAfter((f) => (f.tithis.days = f.tithis.days.filter((d: any) => d.source_date !== "2099-03-09")));
    expect(problems).toContainEqual(expect.stringMatching(/missing.*2099-03-09/));
  });

  test("refuses a Tithi record inside a declared gap", () => {
    const problems = problemsAfter((f) => f.tithis.days.push({ ...structuredClone(day(f, "2099-03-07")), source_date: "2099-03-08" }));
    expect(problems).toContainEqual(expect.stringMatching(/gap.*2099-03-08/));
  });

  test("refuses a Tithi record outside coverage", () => {
    const problems = problemsAfter((f) => f.tithis.days.push({ ...structuredClone(day(f, "2099-03-10")), source_date: "2099-03-11" }));
    expect(problems).toContainEqual(expect.stringMatching(/outside coverage.*2099-03-11/));
  });

  test("refuses two Tithi records for one date", () => {
    const problems = problemsAfter((f) => f.tithis.days.push(structuredClone(day(f, "2099-03-02"))));
    expect(problems).toContainEqual(expect.stringMatching(/duplicate.*2099-03-02/));
  });

  test("refuses a day filed under a paksha that doesn't contain it", () => {
    const problems = problemsAfter((f) => (day(f, "2099-03-06").paksha_id = "P01"));
    expect(problems).toContainEqual(expect.stringMatching(/2099-03-06.*P01/));
  });

  test("refuses overlapping pakshas", () => {
    const problems = problemsAfter((f) => (f.pakshas.pakshas[1].first_source_date = "2099-03-05"));
    expect(problems).toContainEqual(expect.stringMatching(/2099-03-05.*more than one paksha/));
  });

  test("refuses a covered date that no paksha holds", () => {
    const problems = problemsAfter((f) => (f.pakshas.pakshas[0].last_source_date = "2099-03-04"));
    expect(problems).toContainEqual(expect.stringMatching(/2099-03-05.*no paksha/));
  });

  test("refuses paksha sequence numbers that don't follow the dates", () => {
    const problems = problemsAfter((f) => {
      f.pakshas.pakshas[0].sequence = 2;
      f.pakshas.pakshas[1].sequence = 1;
    });
    expect(problems).toContainEqual(expect.stringMatching(/P01.*starts before.*P02/));
  });

  test("refuses pakshas out of sequence", () => {
    expect(problemsAfter((f) => (f.pakshas.pakshas[1].sequence = 3))).toContainEqual(expect.stringMatching(/sequence/));
  });

  test("refuses an item dated outside its paksha", () => {
    const problems = problemsAfter((f) => (f.pakshas.pakshas[0].items[0].source_date = "2099-03-07"));
    expect(problems).toContainEqual(expect.stringMatching(/P01-I01.*outside/));
  });

  test("refuses duplicate item IDs", () => {
    const problems = problemsAfter((f) => (f.pakshas.pakshas[1].items[1].id = "P02-I01"));
    expect(problems).toContainEqual(expect.stringMatching(/duplicate item P02-I01/));
  });

  test.each([
    ["coverage end", (f: Files) => (f.manifest.coverage.tithis.last = "2099-02-30")],
    ["item date", (f: Files) => (f.pakshas.pakshas[0].items[0].source_date = "2099-03-32")],
    ["IST time date", (f: Files) => (f.pakshas.pakshas[0].items[1].printed_time.ist.date = "2099-02-29")],
    ["approval date", (f: Files) => Object.assign(f.manifest, { status: "released", approved_on: "2099-02-30" })],
  ])("refuses an impossible calendar date in the %s", (_label, change) => {
    expect(problemsAfter(change)).toContainEqual(expect.stringMatching(/not a calendar date/));
  });

  test("refuses coverage that ends before it starts", () => {
    const problems = problemsAfter((f) => (f.manifest.coverage.pakshas.first = "2099-03-11"));
    expect(problems).toContainEqual(expect.stringMatching(/pakshas coverage.*before/));
  });
});
