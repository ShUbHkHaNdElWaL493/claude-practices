/** Example module: replace it with real code and keep tests/index.test.ts in step. */

export function clamp(value: number, min: number, max: number): number {
  if (Number.isNaN(value) || Number.isNaN(min) || Number.isNaN(max)) {
    throw new RangeError("arguments must not be NaN");
  }
  if (min > max) {
    throw new RangeError("min must be <= max");
  }
  return Math.min(Math.max(value, min), max);
}
