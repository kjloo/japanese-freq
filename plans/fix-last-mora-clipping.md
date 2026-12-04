# Plan: Fix last-mora clipping on short Japanese sentences

- **Status:** proposed
- **Created:** 2026-12-03
- **PR:** https://github.com/kjloo/tts/pull/10
- **Upstream:** https://github.com/QwenLM/Qwen3-TTS/issues/55

## Problem

Short sentences — typically the last mora of a Japanese utterance (e.g.
"分かった。" ends as "分かっ") — get clipped in generated audio. Two
distinct causes:

1. **mlx-audio decode-trim bug (fixed):** codebook-id-0 codec frames were
   counted as padding (`codes[..., 0] > 0`), trimming ~80 ms per frame off
   the audio tail — inside the last syllable. Fixed upstream in
   mlx-audio 0.6.5; we bumped the pin to 0.6.9. Measured impact in this
   repo's dataset: only `kaleb_angry` and `layla_normal` refs carry id-0
   frames, so this was a real but minor contributor.
2. **Early EOS in the model (open):** the talker emits EOS mid-final-
   syllable (QwenLM/Qwen3-TTS#55). Per-take, speaker-dependent (~4-20%
   reported for ICL clone). This is the dominant remaining cause and has
   no app-free fix.

## Done so far

- `requirements.txt`: `mlx-audio===0.6.3` → `0.6.9` (commit `ab9670c`).
- Reverted earlier silence-padding approach — it added dead air without
  restoring the clipped mora.

## Candidate mitigations (ranked by fit for the ICL clone path)

1. **Tail-energy check + retry** — if the last ~80 ms of output is still
   loud (e.g. RMS above -35 dBFS), regenerate with different sampling
   params; up to N retries, keep the quietest ending. App-level, works in
   both modes. Reference: `jinhwan000/qwen3-tts-1.7b-base-ov` model card,
   which recovered 97/104 flagged endings with in-decoder rewinding.
2. **In-decoder rewind-and-resample** — at EOS, if the last frame is
   loud, rewind ~3 codec frames and resample them. Highest fidelity but
   requires patching `mlx_audio`'s generation loop.
3. **Trailing text pad** — append an unspoken suffix (` ^.` or `………`) to
   short text. Works for x-vector/CustomVoice paths but delays EOS under
   ICL clone (~30% of takes gain a >=0.5 s silence tail) — only worth
   trying for voice-design mode.
4. **Sentence splitting for long input** — split on sentence boundaries,
   generate each, concatenate. Helps long inputs but does not fix the
   last sentence's ending.

**Avoid:** padding output with silence to a minimum duration (reverted;
only adds dead air) and `min_new_tokens`-style EOS suppression (reported
silently ineffective in community attempts).

## Supporting hygiene (also unimplemented)

- **Reference clips:** 3-10 s, low noise, ending in ~0.5 s clean silence
  (a mid-word ending bleeds its phoneme into the start of every take —
  "phoneme bleed-through"); accurate `ref_text` including punctuation;
  Japanese refs benefit from devoiced consonants (k/s/t/h/p), long
  vowels, geminate and nasal morae.
- **Japanese text preprocessing:** kanji input can be misread; optional
  MeCab/pyopenjtalk preprocessing (kanji to hiragana + accent marks), see
  community fork "Qwen3-TTS-JP-MeCab".

## Validation approach

Real-audio checks must run on the local Mac (MLX). Compare takes with the
same ref+text before/after a mitigation; measure last-80 ms RMS and
listen for the final mora. Codebook-level checks (counting id-0 frames)
can be scripted with `model.speech_tokenizer.encode`/`decode`.
