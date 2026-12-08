import test from "node:test";
import assert from "node:assert/strict";
import { detectLanguage, translateText } from "../../translation.js";

test("detectLanguage distinguishes Russian and English", () => {
  assert.equal(detectLanguage("Привет, как дела?"), "ru");
  assert.equal(detectLanguage("Hello, how are you?"), "en");
  assert.equal(detectLanguage("12345"), "unknown");
  assert.equal(detectLanguage("Привет @craftoryxbot"), "ru");
});

test("translateText preserves code, URLs and Telegram handles", async () => {
  const calls = [];
  const fetch = async (url) => {
    calls.push(String(url));
    return {
      ok: true,
      json: async () => ({
        responseStatus: 200,
        responseData: { translatedText: "Hello there" }
      })
    };
  };
  const result = await translateText("Привет @craftoryxbot https://example.com `const x = 1;`", "ru", "en", { fetch });
  assert.equal(result, "Hello there @craftoryxbot https://example.com `const x = 1;`");
  assert.equal(calls.length, 1);
});

test("translateText splits MyMemory requests below the byte limit", async () => {
  const lengths = [];
  const fetch = async (url) => {
    const parsed = new URL(String(url));
    lengths.push(Buffer.byteLength(parsed.searchParams.get("q"), "utf8"));
    return {
      ok: true,
      json: async () => ({ responseStatus: 200, responseData: { translatedText: "ok" } })
    };
  };
  await translateText("Привет ".repeat(120), "ru", "en", { fetch, maxBytes: 430 });
  assert.ok(lengths.length > 1);
  assert.ok(lengths.every(length => length <= 430));
});

test("translateText fails clearly when the provider rejects a request", async () => {
  const fetch = async () => ({
    ok: true,
    json: async () => ({ responseStatus: 403, responseDetails: "quota" })
  });
  await assert.rejects(() => translateText("Привет", "ru", "en", { fetch }), /MyMemory/);
});
