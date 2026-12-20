/// <reference types="vite/client" />
// Mandatory smoke test (claude_practices): every source module under src/ loads without throwing.
import { describe, expect, it } from "vitest";

const module_loaders = import.meta.glob([
  "../src/**/*.{ts,tsx,js,mjs}",
  "!../src/**/*.test.*",
  "!../src/**/*.d.ts",
]);
const module_entries = Object.entries(module_loaders);

describe("smoke: source modules load", () => {
  it("finds source modules", () => {
    expect(module_entries.length).toBeGreaterThan(0);
  });

  it.each(module_entries)("%s", async (_module_path, loadModule) => {
    await expect(loadModule()).resolves.toBeDefined();
  });
});
