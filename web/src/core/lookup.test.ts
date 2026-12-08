import { describe, expect, test } from "vitest";
import { getDay, getPaksha, itemClock, pakshaForDate, upcomingItems } from "./lookup";
import { loadRelease } from "./release";
import { releaseSchemas, syntheticFiles } from "../../test/fixture";

const release = loadRelease(syntheticFiles(), releaseSchemas(), { allowSynthetic: true });

describe("getDay", () => {
  test("returns every printed Tithi of a date with its paksha (two Tithis on one date)", () => {
    const result = getDay(release, "2099-03-04");
    expect(result.status).toBe("available");
    if (result.status !== "available") return;
    expect(result.day.tithis.map((t) => t.tithi_id)).toEqual(["TITHI:SHUKLA:4", "TITHI:SHUKLA:5"]);
    expect(result.paksha.id).toBe("P01");
  });

  test.each([
    ["2099-02-28", { status: "unavailable", reason: "before_coverage" }],
    ["2099-03-11", { status: "unavailable", reason: "after_coverage" }],
    ["2099-03-08", { status: "unavailable", reason: "gap", detail: "SYNTHETIC GAP" }],
  ])("says why %s is unavailable", (date, expected) => {
    expect(getDay(release, date)).toEqual(expected);
  });

  test("rejects a malformed date instead of guessing", () => {
    expect(() => getDay(release, "2099-02-30")).toThrow(TypeError);
  });
});

describe("pakshas", () => {
  test("finds the paksha holding a date", () => {
    const result = pakshaForDate(release, "2099-03-06");
    expect(result.status === "available" && result.paksha.id).toBe("P02");
  });

  test("says a date after paksha coverage is unavailable", () => {
    expect(pakshaForDate(release, "2099-03-11")).toEqual({ status: "unavailable", reason: "after_coverage" });
  });

  test("looks a paksha up by ID and reports an unknown one as absent", () => {
    expect(getPaksha(release, "P02")?.header.paksha).toBe("KRISHNA");
    expect(getPaksha(release, "P99")).toBeUndefined();
  });
});

describe("upcomingItems", () => {
  test("lists items from a date onward, in date order, up to the limit", () => {
    const result = upcomingItems(release, "2099-03-04", 2);
    expect(result.items.map((i) => i.item.id)).toEqual(["P01-I02", "P02-I01"]);
    expect(result.items.map((i) => i.paksha.id)).toEqual(["P01", "P02"]);
    expect(result.reachedCoverageEnd).toBe(false);
  });

  test("includes an item on the starting date itself", () => {
    expect(upcomingItems(release, "2099-03-03", 1).items.map((i) => i.item.id)).toEqual(["P01-I01"]);
  });

  test("flags when coverage ends before the limit is reached", () => {
    const result = upcomingItems(release, "2099-03-08", 5);
    expect(result.items.map((i) => i.item.id)).toEqual(["P02-I02"]);
    expect(result).toMatchObject({ reachedCoverageEnd: true, coverageLast: "2099-03-10" });
  });

  test("rejects a limit below one", () => {
    expect(() => upcomingItems(release, "2099-03-04", 0)).toThrow(RangeError);
  });

  test("reports no unknown spans when every scanned date is covered", () => {
    expect(upcomingItems(release, "2099-03-04", 2).unknownSpans).toEqual([]);
  });

  test("reports the unknown span when starting before coverage", () => {
    const result = upcomingItems(release, "2099-02-25", 1);
    expect(result.items.map((i) => i.item.id)).toEqual(["P01-I01"]);
    expect(result.unknownSpans).toEqual([{ first: "2099-02-25", last: "2099-02-28", reason: "before_coverage" }]);
  });

  describe("with a declared gap in paksha coverage on 2099-03-06", () => {
    // P02 starts after the gap; the Tithi file leaves the gap date out too.
    const files = syntheticFiles();
    files.manifest.coverage.pakshas.gaps = [{ first: "2099-03-06", last: "2099-03-06", reason: "SYNTHETIC PAKSHA GAP" }];
    files.manifest.coverage.tithis.gaps.unshift({ first: "2099-03-06", last: "2099-03-06", reason: "SYNTHETIC PAKSHA GAP" });
    files.pakshas.pakshas[1].first_source_date = "2099-03-07";
    files.tithis.days = files.tithis.days.filter((d: any) => d.source_date !== "2099-03-06");
    const gapped = loadRelease(files, releaseSchemas(), { allowSynthetic: true });
    const gap = { first: "2099-03-06", last: "2099-03-06", reason: "gap", detail: "SYNTHETIC PAKSHA GAP" };

    test("reports the gap passed before the next item", () => {
      const result = upcomingItems(gapped, "2099-03-06", 1);
      expect(result.items.map((i) => i.item.id)).toEqual(["P02-I01"]);
      expect(result.unknownSpans).toEqual([gap]);
    });

    test("reports a gap between two returned items", () => {
      const result = upcomingItems(gapped, "2099-03-05", 2);
      expect(result.items.map((i) => i.item.id)).toEqual(["P01-I02", "P02-I01"]);
      expect(result).toMatchObject({ reachedCoverageEnd: false, unknownSpans: [gap] });
    });

    test("doesn't report a gap that lies after the last item returned", () => {
      const result = upcomingItems(gapped, "2099-03-03", 1);
      expect(result.items.map((i) => i.item.id)).toEqual(["P01-I01"]);
      expect(result.unknownSpans).toEqual([]);
    });

    test("reports a gap up to the end of coverage when fewer items than asked remain", () => {
      const result = upcomingItems(gapped, "2099-03-05", 10);
      expect(result.items.map((i) => i.item.id)).toEqual(["P01-I02", "P02-I01", "P02-I02"]);
      expect(result.reachedCoverageEnd).toBe(true);
      expect(result.unknownSpans).toEqual([gap]);
    });
  });
});

describe("itemClock", () => {
  const item = (id: string) => release.pakshas.flatMap((p) => p.items).find((i) => i.id === id)!;

  test("shows an approved printed time as printed (Mysuru) and on the reader's clock", () => {
    expect(itemClock(item("P01-I02"), "Europe/Stockholm")).toEqual({
      status: "available",
      raw: "SYNTHETIC 8-13 PM",
      clock: {
        mysuru: { date: "2099-03-05", time: "20:13", zone: "Asia/Kolkata", offset: "+05:30" },
        reader: { date: "2099-03-05", time: "15:43", zone: "Europe/Stockholm", offset: "+01:00" },
        dayShift: 0,
      },
    });
  });

  test("keeps a printed time without an approved reading as raw text only", () => {
    expect(itemClock(item("P02-I01"), "Europe/Stockholm")).toEqual({ status: "unread", raw: "SYNTHETIC UNREAD TIME" });
  });

  test("reports an item with no printed time", () => {
    expect(itemClock(item("P01-I01"), "Europe/Stockholm")).toEqual({ status: "none" });
  });
});
