import { describe, it, expect } from "vitest";
import { fetchLanguages, fetchCharacters, generateSpeech } from "../index";

describe("API exports", () => {
  it("exports all api functions", () => {
    expect(fetchLanguages).toBeDefined();
    expect(fetchCharacters).toBeDefined();
    expect(generateSpeech).toBeDefined();
  });
});
