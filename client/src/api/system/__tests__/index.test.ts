import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { fetchCapabilities } from "../index";

describe("api/system", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches capabilities from /api/system/capabilities", async () => {
    const getSpy = vi
      .spyOn(httpClient, "get")
      .mockResolvedValueOnce({ data: { chat: true, tts: false } });

    expect(await fetchCapabilities()).toEqual({ chat: true, tts: false });
    expect(getSpy).toHaveBeenCalledWith("/api/system/capabilities", undefined);
  });

  it("returns empty capabilities when the request fails", async () => {
    vi.spyOn(httpClient, "get").mockRejectedValueOnce(new Error("offline"));

    expect(await fetchCapabilities()).toEqual({});
  });
});
