import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { fetchLlmStatus, generateLlmResponse } from "../index";

describe("api/llm", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("posts prompt to /api/llm/generate and returns response text", async () => {
    const postSpy = vi
      .spyOn(httpClient, "post")
      .mockResolvedValueOnce({ data: { response: "こんにちは" } });

    const text = await generateLlmResponse({
      prompt: "Hello",
      system_prompt: "You are a helpful assistant.",
      max_tokens: 1000,
    });

    expect(text).toBe("こんにちは");
    expect(postSpy).toHaveBeenCalledWith(
      "/api/llm/generate",
      {
        prompt: "Hello",
        system_prompt: "You are a helpful assistant.",
        max_tokens: 1000,
      },
      undefined,
    );
  });

  it("fetches status from /api/llm/status", async () => {
    const status = {
      provider: "ollama",
      available: true,
      config: { temperature: 0.7, max_tokens: 512, timeout: 120 },
    };
    const getSpy = vi
      .spyOn(httpClient, "get")
      .mockResolvedValueOnce({ data: status });

    expect(await fetchLlmStatus()).toEqual(status);
    expect(getSpy).toHaveBeenCalledWith("/api/llm/status", undefined);
  });
});
