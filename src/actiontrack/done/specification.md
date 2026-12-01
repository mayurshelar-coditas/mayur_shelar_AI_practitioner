# `done` — specification

| | |
|---|---|
| **Status** | Draft v0.1 — pending approval |
| **Serves** | DONE-1, DONE-2, STAT-3 |
| **Depends on** | `store` (and the `status` clock for the date) |
| **Source of truth** | [requirements.md](../../../requirements.md) §9 `done` |

## 1. Purpose

Mark one item done by id and remember when.

## 2. Scope

**In:** the `done <id>` operation.
**Out:** re-opening items (not in the spec; STAT-3 says the tool never un-does a done), bulk done, done-by-note (that is `ingest`).

## 3. Rules

- **DONE-1** Marks the item done and records when. Marking an already-done item is a **no-op**: it prints a message and exits 0. The original "when" is not overwritten.
- **DONE-2** An unknown id exits 1 with a message that **names the id**, and says what to do next (e.g. run `actiontrack list` to see ids).
- **STAT-3** A manual done survives re-ingest. The tool never un-does it.
- A non-integer id is a usage error (exit 2, NFR-3).
- Works on any item, including group, unowned and ambiguous ones. Fan-out items (`A & B`) are marked individually (OWN-6).
- The record notes that the done was `manual` (distinct from done derived from a ticked box).

## 4. Tests required

`test_DONE_1_marks_done_and_records_date`, `test_DONE_1_already_done_is_noop_exit_0`, `test_DONE_1_does_not_overwrite_original_date`, `test_DONE_2_unknown_id_exit_1_names_id`, `test_STAT_3_manual_done_survives_reingest` (shared with `store`), `test_done_non_integer_id_exit_2`, `test_done_fanout_items_are_independent`.

## 5. Module practices

- A thin function: validate input, call one `store` method, return a result the CLI prints. No SQL here.
- Use the injected clock for the date (NFR-1). Never read the system date.

## 6. Open items

1. **What "records when" means**: date only (A2) from the clock, or also a time? Proposed: date only, from the injected clock.
2. Does `done` need an "undo"? Not in the spec; STAT-3 says never. Left out.
