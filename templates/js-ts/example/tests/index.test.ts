import { describe, expect, it } from "vitest";

import { clampValue, MAX_ABS_VALUE, RangeLimiter } from "../src/index.js";

describe("clampValue", () => {
  it.each([
    [5, 0, 10, 5],
    [-1, 0, 10, 0],
    [11, 0, 10, 10],
    [0, 0, 0, 0],
    [-5, -10, -1, -5],
  ])("clampValue(%d, %d, %d) === %d", (value, min_value, max_value, expected) => {
    expect(clampValue(value, min_value, max_value)).toBe(expected);
  });

  it("never exceeds MAX_ABS_VALUE", () => {
    expect(clampValue(Infinity, 0, Infinity)).toBe(MAX_ABS_VALUE);
  });

  it("throws when min_value > max_value", () => {
    expect(() => clampValue(1, 5, 0)).toThrow(RangeError);
  });

  it("throws on NaN input", () => {
    expect(() => clampValue(Number.NaN, 0, 1)).toThrow(/NaN/);
  });
});

describe("RangeLimiter", () => {
  it("limits values to its range", () => {
    const range_limiter = new RangeLimiter(-1, 1);
    expect(range_limiter.limit(3)).toBe(1);
    expect(range_limiter.limit(-3)).toBe(-1);
    expect(range_limiter.limit(0.5)).toBe(0.5);
  });
});
