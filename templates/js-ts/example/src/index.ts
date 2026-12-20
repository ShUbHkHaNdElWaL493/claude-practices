/** Example module: replace it with real code and keep tests/index.test.ts in step. */

export const MAX_ABS_VALUE = 1e9;

export function clampValue(value: number, min_value: number, max_value: number): number {
  if (Number.isNaN(value) || Number.isNaN(min_value) || Number.isNaN(max_value)) {
    throw new RangeError("arguments must not be NaN");
  }
  if (min_value > max_value) {
    throw new RangeError("min_value must be <= max_value");
  }
  return Math.min(Math.max(value, min_value), max_value, MAX_ABS_VALUE);
}

export class RangeLimiter {
  constructor(
    readonly min_value: number,
    readonly max_value: number,
  ) {}

  limit(value: number): number {
    return clampValue(value, this.min_value, this.max_value);
  }
}
