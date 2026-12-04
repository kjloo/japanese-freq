import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { fetchInputs } from "../index";

describe("api/io", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches input list from /api/io/inputs", async () => {
    const getSpy = vi
      .spyOn(httpClient, "get")
      .mockResolvedValueOnce({ data: { inputs: ["ep1", "ep2"] } });

    expect(await fetchInputs()).toEqual(["ep1", "ep2"]);
    expect(getSpy).toHaveBeenCalledWith("/api/io/inputs", undefined);
  });
});
