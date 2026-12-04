import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import { exportIgnoreList, syncIgnoreList } from "../index";

describe("api/word", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("posts sync and export requests to /api/word/ignore-list/*", async () => {
    const postSpy = vi
      .spyOn(httpClient, "post")
      .mockResolvedValueOnce({ data: { ignore_list: ["猫"] } })
      .mockResolvedValueOnce({ data: { ignore_list: ["猫", "犬"] } });

    expect(await syncIgnoreList({ deck_id: 1, field_name: "Kanji" })).toEqual([
      "猫",
    ]);
    expect(await exportIgnoreList()).toEqual(["猫", "犬"]);

    expect(postSpy).toHaveBeenNthCalledWith(
      1,
      "/api/word/ignore-list/sync",
      { deck_id: 1, field_name: "Kanji" },
      undefined,
    );
    expect(postSpy).toHaveBeenNthCalledWith(
      2,
      "/api/word/ignore-list/export",
      undefined,
      undefined,
    );
  });
});
