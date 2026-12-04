import axios from "axios";

export interface TTSCharacter {
  name: string;
  refs: string[];
}

export const fetchCharacters = async (): Promise<TTSCharacter[]> => {
  try {
    const response = await axios.get("/api/dataset/characters");
    return response.data.characters || [];
  } catch {
    return [];
  }
};
