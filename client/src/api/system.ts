import axios from "axios";

export type Capabilities = Readonly<Partial<Record<string, boolean>>>;

export async function fetchCapabilities(): Promise<Capabilities> {
  try {
    const { data } = await axios.get<Capabilities>("/api/system/capabilities");
    return data ?? {};
  } catch {
    return {};
  }
}
