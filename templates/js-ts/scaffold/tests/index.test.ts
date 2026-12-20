import { describe, expect, it } from "vitest";

import { clamp } from "../src/index.js";

describe("clamp", () => {
  it.each([
    [5, 0, 10, 5],
    [-1, 0, 10, 0],
    [11, 0, 10, 10],
    [0, 0, 0, 0],
    [-5, -10, -1, -5],
  ])("clamp(%d, %d, %d) === %d", (value, min, max, expected) => {
    expect(clamp(value, min, max)).toBe(expected);
  });

  it("throws when min > max", () => {
    expect(() => clamp(1, 5, 0)).toThrow(RangeError);
  });

  it("throws on NaN input", () => {
    expect(() => clamp(Number.NaN, 0, 1)).toThrow(/NaN/);
  });
});
