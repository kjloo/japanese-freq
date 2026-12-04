import { afterEach, describe, expect, it, vi } from "vitest";
import { httpClient } from "../../client";
import {
  createAnkiDeckCard,
  fetchAnkiConfig,
  fetchAnkiConfigFields,
  fetchAnkiConfigs,
  fetchAnkiDeckCards,
  fetchAnkiDecks,
  fetchAnkiModelFields,
  fetchAnkiModels,
  saveAnkiConfig,
} from "../index";
import type { AnkiConfig } from "../../../types/AnkiTypes";

const sampleConfig: AnkiConfig = {
  _id: "cfg-1",
  name: "Default",
  deck_id: 10,
  deck_name: "Japanese",
  model_id: 20,
  model_name: "Basic",
  settings: { Front: "word" },
};

describe("api/anki", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it("fetches decks, models, fields, configs, and cards via /api/anki/*", async () => {
    const getSpy = vi
      .spyOn(httpClient, "get")
      .mockResolvedValueOnce({ data: { decks: { Japanese: 10 } } })
      .mockResolvedValueOnce({ data: { models: { Basic: 20 } } })
      .mockResolvedValueOnce({ data: { fields: ["Front", "Back"] } })
      .mockResolvedValueOnce({ data: { fields: ["word", "reading"] } })
      .mockResolvedValueOnce({ data: { configs: [sampleConfig] } })
      .mockResolvedValueOnce({ data: { config: sampleConfig } })
      .mockResolvedValueOnce({ data: { cards: ["猫"] } });

    expect(await fetchAnkiDecks()).toEqual({ Japanese: 10 });
    expect(await fetchAnkiModels()).toEqual({ Basic: 20 });
    expect(await fetchAnkiModelFields(20)).toEqual(["Front", "Back"]);
    expect(await fetchAnkiConfigFields()).toEqual(["word", "reading"]);
    expect(await fetchAnkiConfigs()).toEqual([sampleConfig]);
    expect(await fetchAnkiConfig("cfg-1")).toEqual(sampleConfig);
    expect(await fetchAnkiDeckCards(10)).toEqual(["猫"]);

    expect(getSpy.mock.calls.map(([url]) => url)).toEqual([
      "/api/anki/decks",
      "/api/anki/models",
      "/api/anki/models/20/fields",
      "/api/anki/configs/fields",
      "/api/anki/configs",
      "/api/anki/configs/cfg-1",
      "/api/anki/decks/10/cards",
    ]);
  });

  it("posts configs and deck cards via /api/anki/*", async () => {
    const postSpy = vi
      .spyOn(httpClient, "post")
      .mockResolvedValueOnce({ data: { message: "Saved" } })
      .mockResolvedValueOnce({ data: { note: 123 } });

    const payload = {
      name: "Default",
      deck_id: 10,
      deck_name: "Japanese",
      model_id: 20,
      model_name: "Basic",
      settings: { Front: "word" },
    };

    expect(await saveAnkiConfig(payload)).toEqual({ message: "Saved" });
    expect(await createAnkiDeckCard(10, sampleConfig)).toEqual({ note: 123 });

    expect(postSpy).toHaveBeenNthCalledWith(
      1,
      "/api/anki/configs",
      payload,
      undefined,
    );
    expect(postSpy).toHaveBeenNthCalledWith(
      2,
      "/api/anki/decks/10/cards",
      sampleConfig,
      undefined,
    );
  });
});
