import { describe, it, expect, vi, beforeEach } from "vitest";
import axios from "axios";
import { fetchLanguages } from "../language";

vi.mock("axios");

describe("fetchLanguages", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("fetches languages successfully", async () => {
    const mockLanguages = [
      "English",
      "Chinese",
      "Japanese",
      "Korean",
      "German",
      "French",
      "Spanish",
      "Italian",
    ];

    vi.mocked(axios.get).mockResolvedValueOnce({
      data: { languages: mockLanguages },
    });

    const result = await fetchLanguages();
    expect(result).toEqual(mockLanguages);
    expect(axios.get).toHaveBeenCalledWith("/api/languages/");
  });

  it("returns empty list on failed fetch", async () => {
    vi.mocked(axios.get).mockRejectedValueOnce(new Error("HTTP 500"));

    const result = await fetchLanguages();
    expect(result).toEqual([]);
  });

  it("returns empty list on network error", async () => {
    vi.mocked(axios.get).mockRejectedValueOnce(new Error("ECONNREFUSED"));

    const result = await fetchLanguages();
    expect(result).toEqual([]);
  });

  it("returns empty list when no languages field present", async () => {
    vi.mocked(axios.get).mockResolvedValueOnce({ data: {} });

    const result = await fetchLanguages();
    expect(result).toEqual([]);
  });
});
