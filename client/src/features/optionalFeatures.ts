import { lazy } from "react";

const llmSetup = {
  href: "https://github.com/kjloo/japanese-tutor#choosing-an-llm-mode",
  label: "Set up an LLM provider",
};

export const optionalFeatures = [
  {
    path: "/chat",
    label: "Chat",
    capability: "chat",
    setup: llmSetup,
    Page: lazy(() => import("../components/Chat/Chat")),
  },
  {
    path: "/tts",
    label: "TTS",
    capability: "tts",
    setup: llmSetup,
    Page: lazy(() => import("../components/TTS/TTS")),
  },
];
