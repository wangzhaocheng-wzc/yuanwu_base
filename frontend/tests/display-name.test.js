import assert from "node:assert/strict";
import test from "node:test";

import { isDisplayNameValid, normalizeDisplayName } from "../app/lib/display-name.js";

test("display names allow Chinese, English, numbers, spaces, underscores and hyphens", () => {
  assert.equal(normalizeDisplayName("  AI 学习者 Team_01-  "), "AI 学习者 Team_01-");
  assert.equal(isDisplayNameValid("AI 学习者 Team_01-"), true);
});

test("display names reject unsupported characters and values longer than 30 characters", () => {
  assert.equal(isDisplayNameValid("Stage*C"), false);
  assert.equal(isDisplayNameValid("a".repeat(31)), false);
});
