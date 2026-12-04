import { createDomainClient } from "../client";

const wordClient = createDomainClient("word");

export interface SyncIgnoreListPayload {
  deck_id: number;
  field_name: string;
}

export async function syncIgnoreList(
  payload: SyncIgnoreListPayload,
): Promise<string[]> {
  const data = await wordClient.post<
    { ignore_list?: string[] },
    SyncIgnoreListPayload
  >("ignore-list/sync", payload);
  return data.ignore_list ?? [];
}

export async function exportIgnoreList(): Promise<string[]> {
  const data = await wordClient.post<{ ignore_list?: string[] }>(
    "ignore-list/export",
  );
  return data.ignore_list ?? [];
}
