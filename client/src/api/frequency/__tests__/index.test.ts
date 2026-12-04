import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { startFrequencyProcess } from "../index";

describe("api/frequency", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("posts settings and optional word_check_sid to /api/frequency/process", async () => {
    const postSpy = vi
      .spyOn(httpClient, "post")
      .mockResolvedValueOnce({ data: { status: "started" } });

    const settings = {
      inputs: ["ep1"],
      word_check: true,
      freq_min: 2,
      requires_definition: true,
      min_word_length: 1,
    };

    const result = await startFrequencyProcess(settings, "sid-123");
    expect(result).toEqual({ status: "started" });
    expect(postSpy).toHaveBeenCalledWith(
      "/api/frequency/process",
      { ...settings, word_check_sid: "sid-123" },
      undefined,
    );
  });
});
