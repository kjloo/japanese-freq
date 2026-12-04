import { render, screen, waitFor } from "@testing-library/react";
import axios from "axios";
import { afterEach, describe, expect, it, vi } from "vitest";
import App from "../App";

vi.mock("../components/Chat/Chat", () => ({
  default: () => <div>Chat page</div>,
}));
vi.mock("../components/TTS/TTS", () => ({
  default: () => <div>TTS page</div>,
}));

describe("configured features", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    window.history.replaceState({}, "", "/");
  });

  it("keeps Mine and hides Chat and TTS in word-frequency mode", async () => {
    const response = vi.spyOn(axios, "get").mockResolvedValue({
      data: { chat: false, tts: false },
    });
    render(<App />);
    await waitFor(() =>
      expect(response).toHaveBeenCalledWith("/api/system/capabilities"),
    );
    expect(screen.getByRole("button", { name: "Mine" })).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "Chat" }),
    ).not.toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "TTS" }),
    ).not.toBeInTheDocument();
  });

  it.each(["/chat", "/tts"])(
    "does not render a disabled route at %s",
    async (path) => {
      vi.spyOn(axios, "get").mockResolvedValue({
        data: { chat: false, tts: false },
      });
      window.history.replaceState({}, "", path);
      render(<App />);
      expect(await screen.findByText("Page not found")).toBeInTheDocument();
    },
  );

  it("shows Chat and TTS for a configured provider", async () => {
    vi.spyOn(axios, "get").mockResolvedValue({
      data: { chat: true, tts: true },
    });
    render(<App />);
    expect(
      await screen.findByRole("button", { name: "Chat" }),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "TTS" })).toBeInTheDocument();
  });

  it.each([
    ["/chat", "Chat page"],
    ["/tts", "TTS page"],
  ])("renders the enabled route at %s", async (path, page) => {
    vi.spyOn(axios, "get").mockResolvedValue({
      data: { chat: true, tts: true },
    });
    window.history.replaceState({}, "", path);
    render(<App />);
    expect(await screen.findByText(page)).toBeInTheDocument();
  });

  it("only shows features whose own capability is true", async () => {
    vi.spyOn(axios, "get").mockResolvedValue({
      data: { chat: true },
    });
    render(<App />);
    expect(
      await screen.findByRole("button", { name: "Chat" }),
    ).toBeInTheDocument();
    expect(
      screen.queryByRole("button", { name: "TTS" }),
    ).not.toBeInTheDocument();
  });

  it("does not render a feature if its capability could not be fetched", async () => {
    vi.spyOn(axios, "get").mockRejectedValue(new Error("Unavailable"));
    window.history.replaceState({}, "", "/chat");
    render(<App />);
    expect(await screen.findByText("Page not found")).toBeInTheDocument();
  });
});
