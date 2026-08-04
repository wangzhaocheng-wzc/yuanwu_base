import assert from "node:assert/strict";
import test from "node:test";

import { buildFreeClaimLoginPath, claimFreeCourse, getSafePostLoginPath } from "../app/lib/free-course-claim.js";

test("free course claim sends a visitor back to the same course with a claim intent", () => {
  assert.equal(
    buildFreeClaimLoginPath("free-ai-practice"),
    "/login?next=%2Fcourses%2Ffree-ai-practice%3Fclaim%3D1",
  );
});

test("post-login continuation accepts only safe internal paths", () => {
  assert.equal(getSafePostLoginPath("/courses/free-ai-practice?claim=1"), "/courses/free-ai-practice?claim=1");
  assert.equal(getSafePostLoginPath("https://example.com"), "/learning");
  assert.equal(getSafePostLoginPath("//example.com"), "/learning");
  assert.equal(getSafePostLoginPath("/\\example.com"), "/learning");
});

test("free course claim posts the current session token to the claim endpoint", async () => {
  const calls = [];
  const result = await claimFreeCourse({
    slug: "free-ai-practice",
    token: "access-token",
    request: async (path, options) => {
      calls.push({ path, options });
      return { already_claimed: false };
    },
  });

  assert.deepEqual(result, { already_claimed: false });
  assert.deepEqual(calls, [{
    path: "/courses/free-ai-practice/claim/",
    options: { method: "POST", token: "access-token" },
  }]);
});
