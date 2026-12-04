import { createDomainClient } from "../client";

const systemClient = createDomainClient("system");

export type Capabilities = Readonly<Partial<Record<string, boolean>>>;

export async function fetchCapabilities(): Promise<Capabilities> {
  try {
    const data = await systemClient.get<Capabilities>("capabilities");
    return data ?? {};
  } catch {
    return {};
  }
}
