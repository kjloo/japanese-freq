# Plan: One-of example config for LLM providers

- **Status:** proposed
- **Created:** 2026-12-04
- **PR:** https://github.com/kjloo/japanese-tutor/pull/49

The app defaults to word frequency only. An opt-in example config or env
file should make it easy to select one LLM provider without suggesting
that users must configure all of them.

Design a copy-and-edit example for people enabling MLX, Ollama, or
OpenRouter. Show only the chosen provider's required values and optional
overrides, use the current environment variable names, and keep secrets
out of tracked files. Document local and Compose startup with the example.
Verify that each provider can be selected from a fresh checkout, that
conflicting selections receive an actionable error, and that mining still
starts without copying a file.
