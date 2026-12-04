import { afterEach, describe, expect, it, vi } from "vitest";
import axios from "axios";
import {
  ApiError,
  buildApiPath,
  createDomainClient,
  fetchBlob,
  httpClient,
  toApiError,
} from "../client";

describe("api/client", () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  describe("buildApiPath", () => {
    it("formats /api/domain/resource and trims extra slashes", () => {
      expect(buildApiPath("speech", "languages")).toBe("/api/speech/languages");
      expect(buildApiPath("/anki/", "/decks/1/cards/")).toBe(
        "/api/anki/decks/1/cards",
      );
    });

    it("rejects empty domain or resource", () => {
      expect(() => buildApiPath("", "languages")).toThrow();
      expect(() => buildApiPath("speech", "")).toThrow();
      expect(() => buildApiPath("speech", "/")).toThrow();
    });
  });

  describe("toApiError", () => {
    it("returns an existing ApiError unchanged", () => {
      const existing = new ApiError("Already normalized", { status: 400 });
      expect(toApiError(existing)).toBe(existing);
    });

    it("extracts server error message and status from AxiosError", () => {
      vi.spyOn(axios, "isAxiosError").mockReturnValue(true);
      const axiosError = Object.assign(new Error("Request failed"), {
        isAxiosError: true,
        response: {
          status: 422,
          data: {
            error: "Unprocessable entity",
            detail: [{ loc: ["body"], msg: "missing" }],
          },
        },
      });

      const err = toApiError(axiosError);
      expect(err).toBeInstanceOf(ApiError);
      expect(err.message).toBe("Unprocessable entity");
      expect(err.status).toBe(422);
      expect(err.detail).toEqual([{ loc: ["body"], msg: "missing" }]);
    });

    it("falls back to detail string or axios message when error field is absent", () => {
      vi.spyOn(axios, "isAxiosError").mockReturnValue(true);
      const withDetail = Object.assign(new Error("Request failed"), {
        isAxiosError: true,
        response: { status: 404, data: { detail: "Not found" } },
      });
      expect(toApiError(withDetail).message).toBe("Not found");

      const noBody = Object.assign(new Error("Network Error"), {
        isAxiosError: true,
      });
      expect(toApiError(noBody).message).toBe("Network Error");
    });

    it("wraps standard Errors and unknown values", () => {
      vi.spyOn(axios, "isAxiosError").mockReturnValue(false);
      expect(toApiError(new Error("Boom")).message).toBe("Boom");
      expect(toApiError("unexpected", "Fallback").message).toBe("Fallback");
    });
  });

  describe("createDomainClient", () => {
    it("rejects empty domain", () => {
      expect(() => createDomainClient("")).toThrow();
    });

    it("dispatches GET, POST, PUT, DELETE under /api/<domain>/<resource>", async () => {
      const getSpy = vi
        .spyOn(httpClient, "get")
        .mockResolvedValueOnce({ data: { ok: "get" } });
      const postSpy = vi
        .spyOn(httpClient, "post")
        .mockResolvedValueOnce({ data: { ok: "post" } });
      const putSpy = vi
        .spyOn(httpClient, "put")
        .mockResolvedValueOnce({ data: { ok: "put" } });
      const delSpy = vi
        .spyOn(httpClient, "delete")
        .mockResolvedValueOnce({ data: { ok: "delete" } });

      const api = createDomainClient("anki");
      expect(api.url("decks")).toBe("/api/anki/decks");
      expect(await api.get("decks")).toEqual({ ok: "get" });
      expect(await api.post("configs", { name: "x" })).toEqual({ ok: "post" });
      expect(await api.put("configs/1", { name: "y" })).toEqual({ ok: "put" });
      expect(await api.delete("configs/1")).toEqual({ ok: "delete" });

      expect(getSpy).toHaveBeenCalledWith("/api/anki/decks", undefined);
      expect(postSpy).toHaveBeenCalledWith(
        "/api/anki/configs",
        { name: "x" },
        undefined,
      );
      expect(putSpy).toHaveBeenCalledWith(
        "/api/anki/configs/1",
        { name: "y" },
        undefined,
      );
      expect(delSpy).toHaveBeenCalledWith("/api/anki/configs/1", undefined);
    });

    it("normalizes thrown errors into ApiError", async () => {
      vi.spyOn(axios, "isAxiosError").mockReturnValue(true);
      const axiosError = Object.assign(new Error("Request failed"), {
        isAxiosError: true,
        response: { status: 500, data: { error: "Internal model error" } },
      });
      vi.spyOn(httpClient, "post").mockRejectedValueOnce(axiosError);

      const api = createDomainClient("llm");
      await expect(api.post("generate", {})).rejects.toMatchObject({
        name: "ApiError",
        message: "Internal model error",
        status: 500,
      });
    });
  });

  describe("fetchBlob", () => {
    it("requests a path with responseType blob", async () => {
      const blob = new Blob(["audio"], { type: "audio/mpeg" });
      const getSpy = vi
        .spyOn(httpClient, "get")
        .mockResolvedValueOnce({ data: blob });

      const result = await fetchBlob("/api/speech/output/test.mp3");
      expect(result).toBe(blob);
      expect(getSpy).toHaveBeenCalledWith("/api/speech/output/test.mp3", {
        responseType: "blob",
      });
    });
  });
});
