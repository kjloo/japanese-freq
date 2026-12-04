import { ApiError, createDomainClient, fetchBlob } from "../client";

const speechClient = createDomainClient("speech");

export interface TTSCharacter {
  name: string;
  refs: string[];
}

export interface GenerateSpeechPayload {
  mode: "clone" | "generate";
  text: string;
  lang: string;
  filename: string;
  name?: string;
  ref?: string;
  instruct?: string;
  temperature?: number;
  top_k?: number;
  top_p?: number;
  repetition_penalty?: number;
  max_tokens?: number;
}

export interface GenerateSpeechResult {
  url: string;
  filename: string;
}

export interface SpeechStatus {
  provider: string;
  available: boolean;
  model?: string;
}

interface GenerateSpeechApiResponse {
  filepath?: string;
  filename?: string;
  mode?: string;
}

export async function fetchLanguages(): Promise<string[]> {
  try {
    const data = await speechClient.get<{ languages?: string[] }>("languages");
    return data.languages ?? [];
  } catch {
    return [];
  }
}

export async function fetchCharacters(): Promise<TTSCharacter[]> {
  try {
    const data = await speechClient.get<{ characters?: TTSCharacter[] }>(
      "characters",
    );
    return data.characters ?? [];
  } catch {
    return [];
  }
}

export async function fetchSpeechStatus(): Promise<SpeechStatus> {
  return speechClient.get<SpeechStatus>("status");
}

export async function generateSpeech(
  payload: GenerateSpeechPayload,
): Promise<GenerateSpeechResult> {
  const data = await speechClient.post<
    GenerateSpeechApiResponse,
    GenerateSpeechPayload
  >("generate", payload);
  if (!data.filepath) {
    throw new ApiError("No filepath in generation response");
  }
  const blob = await fetchBlob(data.filepath);
  return {
    url: URL.createObjectURL(blob),
    filename: data.filename || data.filepath.split("/").pop() || "output.mp3",
  };
}
