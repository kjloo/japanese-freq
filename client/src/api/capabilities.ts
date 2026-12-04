import axios from "axios";

export type Capabilities = {
  chat: boolean;
  tts: boolean;
};

export async function fetchCapabilities(): Promise<Capabilities> {
  try {
    const { data } = await axios.get<Capabilities>("/api/capabilities");
    return { chat: data?.chat === true, tts: data?.tts === true };
  } catch {
    return { chat: false, tts: false };
  }
}
