import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import axios from "axios";
import { generateSpeech } from "../generate";

vi.mock("axios");

describe("generateSpeech", () => {
  const mockUrl = "blob:test-url";

  beforeEach(() => {
    vi.clearAllMocks();
    // jsdom does not implement URL.createObjectURL
    (URL as unknown as Record<string, unknown>).createObjectURL = vi
      .fn()
      .mockReturnValue(mockUrl);
  });

  afterEach(() => {
    delete (URL as unknown as Record<string, unknown>).createObjectURL;
  });

  it("generates speech successfully", async () => {
    const mockFilepath = "/api/output/Fiora_test.mp3";
    const mockFilename = "Fiora_test.mp3";
    const mockBlob = new Blob(["test audio content"], { type: "audio/mpeg" });

    vi.mocked(axios.post).mockResolvedValueOnce({
      data: { filepath: mockFilepath, filename: mockFilename },
    });
    vi.mocked(axios.get).mockResolvedValueOnce({ data: mockBlob });

    const result = await generateSpeech({
      mode: "clone",
      text: "Hello world",
      lang: "English",
      name: "Fiora",
      ref: "aggressive",
      filename: "test",
    });

    expect(result).toEqual({ url: mockUrl, filename: mockFilename });
    expect(axios.post).toHaveBeenCalledWith("/api/generate/", {
      mode: "clone",
      text: "Hello world",
      lang: "English",
      name: "Fiora",
      ref: "aggressive",
      filename: "test",
    });
    expect(axios.get).toHaveBeenCalledWith(mockFilepath, {
      responseType: "blob",
    });
  });

  it("throws a meaningful error when the API responds with an error", async () => {
    const axiosError = Object.assign(new Error("Request failed"), {
      response: { data: { error: "Clone mode requires: name, ref" } },
    });
    vi.mocked(axios.post).mockRejectedValueOnce(axiosError);
    vi.mocked(axios.isAxiosError).mockReturnValue(true);

    await expect(
      generateSpeech({
        mode: "clone",
        text: "Hello",
        lang: "English",
        name: "Fiora",
        filename: "test",
      }),
    ).rejects.toThrow("Clone mode requires: name, ref");
  });

  it("throws a generic error on network failure", async () => {
    vi.mocked(axios.post).mockRejectedValueOnce(new Error("Network Error"));
    vi.mocked(axios.isAxiosError).mockReturnValue(false);

    await expect(
      generateSpeech({
        mode: "generate",
        text: "Hello",
        lang: "English",
        instruct: "A calm voice",
        filename: "test",
      }),
    ).rejects.toThrow("Network Error");
  });
});
