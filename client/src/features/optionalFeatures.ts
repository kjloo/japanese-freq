import { lazy } from "react";

export const optionalFeatures = [
  {
    path: "/chat",
    label: "Chat",
    capability: "chat",
    Page: lazy(() => import("../components/Chat/Chat")),
  },
  {
    path: "/tts",
    label: "TTS",
    capability: "tts",
    Page: lazy(() => import("../components/TTS/TTS")),
  },
];
