import { createDomainClient } from "../client";
import type { AnkiConfig } from "../../types/AnkiTypes";

const ankiClient = createDomainClient("anki");

export interface SaveAnkiConfigPayload {
  id?: string;
  name: string | null;
  deck_id: number;
  deck_name: string;
  model_id: number;
  model_name: string;
  settings: Record<string, string>;
}

export async function fetchAnkiDecks(): Promise<Record<string, number>> {
  const data = await ankiClient.get<{ decks?: Record<string, number> }>(
    "decks",
  );
  return data.decks ?? {};
}

export async function fetchAnkiModels(): Promise<Record<string, number>> {
  const data = await ankiClient.get<{ models?: Record<string, number> }>(
    "models",
  );
  return data.models ?? {};
}

export async function fetchAnkiModelFields(modelId: number): Promise<string[]> {
  const data = await ankiClient.get<{ fields?: string[] }>(
    `models/${modelId}/fields`,
  );
  return data.fields ?? [];
}

export async function fetchAnkiConfigFields(): Promise<string[]> {
  const data = await ankiClient.get<{ fields?: string[] }>("configs/fields");
  return data.fields ?? [];
}

export async function fetchAnkiConfigs(): Promise<AnkiConfig[]> {
  const data = await ankiClient.get<{ configs?: AnkiConfig[] }>("configs");
  return data.configs ?? [];
}

export async function fetchAnkiConfig(configId: string): Promise<AnkiConfig> {
  const data = await ankiClient.get<{ config: AnkiConfig }>(
    `configs/${encodeURIComponent(configId)}`,
  );
  return data.config;
}

export async function saveAnkiConfig(
  payload: SaveAnkiConfigPayload,
): Promise<{ message: string }> {
  return ankiClient.post<{ message: string }, SaveAnkiConfigPayload>(
    "configs",
    payload,
  );
}

export async function fetchAnkiDeckCards(deckId: number): Promise<string[]> {
  const data = await ankiClient.get<{ cards?: string[] }>(
    `decks/${deckId}/cards`,
  );
  return data.cards ?? [];
}

export async function createAnkiDeckCard(
  deckId: number,
  payload: AnkiConfig,
): Promise<{ note: unknown }> {
  return ankiClient.post<{ note: unknown }, AnkiConfig>(
    `decks/${deckId}/cards`,
    payload,
  );
}
