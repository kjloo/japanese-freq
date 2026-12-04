import { createDomainClient } from "../client";
import type { ProcessVideoSettings } from "../../types/ProcessVideoSettings";

const frequencyClient = createDomainClient("frequency");

export interface FrequencyProcessPayload extends ProcessVideoSettings {
  word_check_sid?: string;
}

export interface FrequencyProcessResponse {
  status: string;
}

export async function startFrequencyProcess(
  settings: ProcessVideoSettings,
  wordCheckSid?: string,
): Promise<FrequencyProcessResponse> {
  return frequencyClient.post<
    FrequencyProcessResponse,
    FrequencyProcessPayload
  >("process", {
    ...settings,
    word_check_sid: wordCheckSid,
  });
}
