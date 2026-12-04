import { createDomainClient } from "../client";
import type { ProcessVideoSettings } from "../../types/ProcessVideoSettings";

const videoClient = createDomainClient("video");

export interface VideoSubtitlesResponse {
  content: Record<string, unknown>;
  subtitles: string[];
}

export function getVideoStreamUrl(source: string): string {
  return videoClient.url(`stream/${encodeURIComponent(source)}`);
}

export async function fetchVideoSubtitles(
  source: string,
  settings: ProcessVideoSettings,
): Promise<VideoSubtitlesResponse> {
  return videoClient.post<VideoSubtitlesResponse, ProcessVideoSettings>(
    `subtitles/${encodeURIComponent(source)}`,
    settings,
  );
}
