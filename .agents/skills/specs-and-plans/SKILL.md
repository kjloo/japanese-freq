---
name: specs-and-plans
description: How to write, name, track, and retire spec docs vs plan docs in this repo — spec.md is current behavior, plans/ is unimplemented work with a Status field
triggers:
  - user
  - model
allowed-tools:
  - read
  - grep
  - glob
  - edit
  - write
---

# Specs & Plans

Two doc types, kept strictly separate:

## Specs — current behavior only

- `spec.md` (repo root) describes the project as it exists TODAY:
  architecture, capabilities, conventions.
- `server/spec.md` documents the API surface as implemented.
- Update a spec in the same change that alters behavior — never write
  future/aspirational behavior into a spec.

## Plans — unimplemented work only

- One file per unit of work: `plans/<kebab-case-slug>.md`, where the slug
  is a short, greppable name (e.g. `plans/fix-last-mora-clipping.md`,
  `plans/add-tail-energy-retry.md`). Well-named plans are how the work is
  tracked — name them after the feature/fix, not a date or PR number.
- Every plan starts with a header block:

  ```markdown
  # Plan: <title>

  - **Status:** proposed | in-progress | done | abandoned
  - **Created:** <YYYY-MM-DD>
  - **PR:** <link if any>
  - **Upstream:** <external links if relevant>
  ```

- Body: problem statement, what's already done, ranked options or steps,
  and how to validate the result.
- Update `Status:` as work moves. Keep exactly one status value.

## Lifecycle

- `proposed` → `in-progress` → `done` (or `abandoned`).
- When a plan is `done`: roll any durable behavior/conventions into the
  relevant `spec.md`, then **delete the plan file**. The spec remains the
  single source of truth for current behavior.
- `abandoned` plans may be deleted, or kept marked `abandoned` with a
  one-line reason if the context is worth preserving.
