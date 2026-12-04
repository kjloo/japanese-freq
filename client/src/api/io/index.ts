import { createDomainClient } from "../client";

const ioClient = createDomainClient("io");

export async function fetchInputs(): Promise<string[]> {
  const data = await ioClient.get<{ inputs?: string[] }>("inputs");
  return data.inputs ?? [];
}
