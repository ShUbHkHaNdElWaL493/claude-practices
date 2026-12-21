import { describe, expect, it } from "vitest";

import { clampValue, RangeLimiter } from "../src/index.js";

describe("clampValue", () => {
  it("keeps values inside the range", () => {
    expect(clampValue(-1, 0, 10)).toBe(0);
    expect(clampValue(5, 0, 10)).toBe(5);
    expect(clampValue(11, 0, 10)).toBe(10);
  });

  it("throws when min_value > max_value", () => {
    expect(() => clampValue(1, 5, 0)).toThrow(RangeError);
  });
});

describe("RangeLimiter", () => {
  it("limits values to its range", () => {
    expect(new RangeLimiter(-1, 1).limit(3)).toBe(1);
  });
});
