import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { fetchVideoSubtitles, getVideoStreamUrl } from "../index";

describe("api/video", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("builds encoded stream URLs under /api/video/stream/:source", () => {
    expect(getVideoStreamUrl("episode 1")).toBe(
      "/api/video/stream/episode%201",
    );
  });

  it("posts settings to /api/video/subtitles/:source", async () => {
    const payload = {
      inputs: ["ep1"],
      word_check: false,
      freq_min: 1,
      requires_definition: false,
      min_word_length: 2,
    };
    const responseData = { content: {}, subtitles: ["WEBVTT"] };
    const postSpy = vi
      .spyOn(httpClient, "post")
      .mockResolvedValueOnce({ data: responseData });

    expect(await fetchVideoSubtitles("episode 1", payload)).toEqual(
      responseData,
    );
    expect(postSpy).toHaveBeenCalledWith(
      "/api/video/subtitles/episode%201",
      payload,
      undefined,
    );
  });
});
