import assert from "node:assert/strict";
import test from "node:test";

import { apiFetch } from "../app/lib/api.js";

test("api fetch leaves multipart boundaries to the browser", async () => {
  const originalFetch = global.fetch;
  const calls = [];
  global.fetch = async (url, options) => {
    calls.push({ url, options });
    return { ok: true, json: async () => ({ id: 1 }) };
  };

  try {
    const body = new FormData();
    body.append("file", new Blob(["workbook"]), "learners.xlsx");
    const result = await apiFetch("/ops/grant-batches/preview/", {
      method: "POST",
      token: "access-token",
      body,
    });

    assert.deepEqual(result, { id: 1 });
    assert.equal(new Headers(calls[0].options.headers).has("Content-Type"), false);
    assert.equal(new Headers(calls[0].options.headers).get("Authorization"), "Bearer access-token");
  } finally {
    global.fetch = originalFetch;
  }
});

test("api fetch returns a binary response when requested", async () => {
  const originalFetch = global.fetch;
  global.fetch = async () => ({ ok: true, blob: async () => new Blob(["template"]) });

  try {
    const file = await apiFetch("/ops/grant-batches/template/", { responseType: "blob" });
    assert.equal(await file.text(), "template");
  } finally {
    global.fetch = originalFetch;
  }
});
