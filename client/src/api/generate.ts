import axios from "axios";

export interface GenerateSpeechPayload {
  mode: "clone" | "generate";
  text: string;
  lang: string;
  filename: string;
  name?: string;
  ref?: string;
  instruct?: string;
  temperature?: number;
  top_k?: number;
  top_p?: number;
  repetition_penalty?: number;
  max_tokens?: number;
}

export interface GenerateSpeechResult {
  url: string;
  filename: string;
}

export const generateSpeech = async (
  payload: GenerateSpeechPayload,
): Promise<GenerateSpeechResult> => {
  try {
    const response = await axios.post("/api/generate/", payload);
    const data = response.data;
    if (!data.filepath) throw new Error("No filepath in generation response");
    const fileResponse = await axios.get(data.filepath, {
      responseType: "blob",
    });
    return {
      url: URL.createObjectURL(fileResponse.data),
      filename: data.filename || data.filepath.split("/").pop() || "output.mp3",
    };
  } catch (error: unknown) {
    let message = "Generation failed";
    if (axios.isAxiosError(error)) {
      message =
        error.response?.data?.error ||
        error.response?.data?.detail ||
        error.message;
    } else if (error instanceof Error) {
      message = error.message;
    }
    throw new Error(message);
  }
};
