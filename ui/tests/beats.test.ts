import { describe, expect, it } from "vitest";
import { beatTimes, beatsOf } from "../src/lib/beats";

describe("beats from letter states", () => {
  it("a moving letter before a still one is one long beat", () => expect(beatsOf("/0")).toEqual(["long"]));
  it("a moving letter alone is a short beat", () => expect(beatsOf("//0")).toEqual(["short", "long"]));
  it("a foot of the form /0/0//0", () => expect(beatsOf("/0/0//0")).toEqual(["long", "long", "short", "long"]));
  it("a second still letter lengthens the beat before it", () => expect(beatsOf("/00/")).toEqual(["long", "short"]));
  it("a leading still letter makes no beat", () => expect(beatsOf("0/")).toEqual(["short"]));
  it("an empty string makes no beat", () => expect(beatsOf("")).toEqual([]));
  it("long beats take twice the time of short ones", () => {
    const t = beatTimes(["short", "long", "short"]);
    expect(t[2] - t[1]).toBeCloseTo(2 * (t[1] - t[0]));
  });
});
