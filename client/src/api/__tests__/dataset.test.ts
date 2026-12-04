import { describe, it, expect, vi, beforeEach } from "vitest";
import axios from "axios";
import { fetchCharacters } from "../dataset";

vi.mock("axios");

describe("fetchCharacters", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("fetches characters successfully", async () => {
    const mockCharacters = [
      { name: "Fiora", refs: ["normal", "aggressive"] },
      { name: "Kaleb", refs: ["calm"] },
    ];

    vi.mocked(axios.get).mockResolvedValueOnce({
      data: { characters: mockCharacters },
    });

    const result = await fetchCharacters();
    expect(result).toEqual(mockCharacters);
    expect(axios.get).toHaveBeenCalledWith("/api/dataset/characters");
  });

  it("returns empty list on failed fetch", async () => {
    vi.mocked(axios.get).mockRejectedValueOnce(new Error("HTTP 500"));

    const result = await fetchCharacters();
    expect(result).toEqual([]);
  });

  it("returns empty list on network error", async () => {
    vi.mocked(axios.get).mockRejectedValueOnce(new Error("ECONNREFUSED"));

    const result = await fetchCharacters();
    expect(result).toEqual([]);
  });

  it("returns empty list when no characters field present", async () => {
    vi.mocked(axios.get).mockResolvedValueOnce({ data: {} });

    const result = await fetchCharacters();
    expect(result).toEqual([]);
  });
});
