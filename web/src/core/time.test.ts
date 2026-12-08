import { describe, expect, test } from "vitest";
import { localDate, readerClock, wallTimeToInstant } from "./time";

describe("localDate", () => {
  test("uses the zone's own calendar day, not UTC's", () => {
    // 23:30 UTC is 00:30 next day in Stockholm (CET, +01:00).
    expect(localDate(new Date("2026-03-28T23:30:00Z"), "Europe/Stockholm")).toBe("2026-03-29");
  });

  test("local midnight starts the new day (half-open days)", () => {
    // 18:30 UTC is exactly 00:00 IST.
    expect(localDate(new Date("2026-03-28T18:30:00Z"), "Asia/Kolkata")).toBe("2026-03-29");
    expect(localDate(new Date("2026-03-28T18:29:59Z"), "Asia/Kolkata")).toBe("2026-03-28");
  });

  test("rejects an unknown zone", () => {
    expect(() => localDate(new Date("2026-03-28T00:00:00Z"), "Mars/Olympus")).toThrow(RangeError);
  });

  test.each(["+04:00", "-08:00", "+0530", "+05"])("rejects the fixed offset %s, which can't follow DST", (zone) => {
    expect(() => localDate(new Date("2026-03-28T00:00:00Z"), zone)).toThrow(RangeError);
    expect(() => readerClock({ date: "2026-12-09", time: "20:13" }, zone)).toThrow(RangeError);
  });
});

describe("wallTimeToInstant", () => {
  test("converts an IST wall time through the IANA zone", () => {
    expect(wallTimeToInstant("2026-12-09", "20:13", "Asia/Kolkata").toISOString()).toBe("2026-12-09T14:43:00.000Z");
  });

  test("refuses a wall time skipped by a DST change", () => {
    // Stockholm jumps from 02:00 to 03:00 on 29 Mar 2026.
    expect(() => wallTimeToInstant("2026-03-29", "02:30", "Europe/Stockholm")).toThrow(/nonexistent/);
  });

  test("refuses a wall time repeated by a DST change", () => {
    // Stockholm repeats 02:00-02:59 on 25 Oct 2026.
    expect(() => wallTimeToInstant("2026-10-25", "02:30", "Europe/Stockholm")).toThrow(/ambiguous/);
  });

  test.each([
    ["2026-02-30", "10:00"],
    ["2026-13-01", "10:00"],
    ["2026-12-09", "24:00"],
    ["2026-12-09", "9:05"],
    ["26-12-09", "09:05"],
  ])("rejects malformed date %s or time %s", (date, time) => {
    expect(() => wallTimeToInstant(date, time, "Asia/Kolkata")).toThrow(TypeError);
  });
});

describe("readerClock", () => {
  const mysuru = (date: string, time: string) => ({ date, time, zone: "Asia/Kolkata", offset: "+05:30" });

  test.each([
    // [IST date, IST time, reader zone, reader date, reader time, reader offset, day shift]
    ["2026-12-09", "20:13", "Europe/Stockholm", "2026-12-09", "15:43", "+01:00", 0],
    ["2026-12-10", "01:00", "Europe/Stockholm", "2026-12-09", "20:30", "+01:00", -1],
    ["2026-12-09", "20:13", "Asia/Dubai", "2026-12-09", "18:43", "+04:00", 0],
    ["2026-12-09", "20:13", "Asia/Kathmandu", "2026-12-09", "20:28", "+05:45", 0],
    ["2026-12-10", "01:00", "America/Los_Angeles", "2026-12-09", "11:30", "-08:00", -1],
    ["2026-12-09", "20:13", "Pacific/Kiritimati", "2026-12-10", "04:43", "+14:00", 1],
    ["2026-12-09", "20:13", "Asia/Kolkata", "2026-12-09", "20:13", "+05:30", 0],
  ] as const)("IST %s %s in %s is %s %s (%s)", (istDate, istTime, zone, date, time, offset, dayShift) => {
    expect(readerClock({ date: istDate, time: istTime }, zone)).toEqual({
      mysuru: mysuru(istDate, istTime),
      reader: { date, time, zone, offset },
      dayShift,
    });
  });

  test("follows Stockholm's spring DST change (29 Mar 2026, 01:00 UTC)", () => {
    // 06:00 IST = 00:30 UTC, still CET; 12:00 IST = 06:30 UTC, now CEST.
    expect(readerClock({ date: "2026-03-29", time: "06:00" }, "Europe/Stockholm").reader).toEqual({
      date: "2026-03-29", time: "01:30", zone: "Europe/Stockholm", offset: "+01:00",
    });
    expect(readerClock({ date: "2026-03-29", time: "12:00" }, "Europe/Stockholm").reader).toEqual({
      date: "2026-03-29", time: "08:30", zone: "Europe/Stockholm", offset: "+02:00",
    });
  });

  test("tells apart the two 02:30s of Stockholm's autumn DST change (25 Oct 2026)", () => {
    // 06:00 IST = 00:30 UTC (CEST); 07:00 IST = 01:30 UTC (CET). Same wall time, different offsets.
    expect(readerClock({ date: "2026-10-25", time: "06:00" }, "Europe/Stockholm").reader).toEqual({
      date: "2026-10-25", time: "02:30", zone: "Europe/Stockholm", offset: "+02:00",
    });
    expect(readerClock({ date: "2026-10-25", time: "07:00" }, "Europe/Stockholm").reader).toEqual({
      date: "2026-10-25", time: "02:30", zone: "Europe/Stockholm", offset: "+01:00",
    });
  });
});
