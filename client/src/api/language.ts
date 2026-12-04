import axios from "axios";

export const fetchLanguages = async (): Promise<string[]> => {
  try {
    const response = await axios.get("/api/languages/");
    return response.data.languages || [];
  } catch {
    return [];
  }
};
