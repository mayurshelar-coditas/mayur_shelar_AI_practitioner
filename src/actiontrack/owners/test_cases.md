# `owners` — test cases

| | |
|---|---|
| **Spec** | [specification.md](specification.md) |
| **Tasks** | [tasks.md](tasks.md) |
| **Requirements** | OWN-1..9, FUP-5, Q3, Q7 ([requirements.md](../../../requirements.md) §6) |

## How to read this file

- **ID** `TC-OWN-nn` is stable. Never renumber. Use it as the pytest id.
- **Type:** U unit · G golden (uses the real attendee lists in `notes/`).
- **Status:** `READY` can be implemented once `OWN-T0` is checked. `BLOCKED(OI n)` depends on open item *n* in the spec; the value shown is the *proposed* answer.
- Notation: `Person(X)`, `Group(X)`, `Unassigned`, `Ambiguous(A, B)` (candidates sorted alphabetically). Owner lists are shown in brackets.
- **Roster R9** (the real corpus roster): Anita Desai, Karan Joshi, Lena Fischer, Meera Iyer, Priya Nair, Priya Shah, Rahul Mehta, Rahul Verma, Sam Okafor.
- **Attendee sets** (copied from the real notes):

| Name | Attendees |
|---|---|
| ATT-0901 | Priya Nair, Rahul Mehta, Anita Desai, Sam Okafor |
| ATT-0903 | Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah |
| ATT-0916 | Anita Desai, Lena Fischer, Meera Iyer |
| ATT-0917 | Karan Joshi, Sam Okafor, Rahul Verma, Priya Shah, Priya Nair |
| ATT-0918 | Anita Desai, Rahul Mehta, Priya Nair, Lena Fischer |
| ATT-0925 | Priya Shah, Rahul Verma |
| ATT-1007 | Rahul Mehta, Rahul Verma, Anita Desai |
| ATT-ALL | all nine people of R9 (`…09-30-q4-offsite`) |
| ATT-NONE | no attendees (`…09-23-standup`, `untitled.md`) |

## A. A first name with one match among the attendees — OWN-1, OWN-2

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-01 | OWN-2 | `Priya` | ATT-0901 | `Person(Priya Nair)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-02 | OWN-2 | `Priya` | ATT-0903 | `Person(Priya Shah)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-03 | OWN-2 | `Rahul` | ATT-0901 | `Person(Rahul Mehta)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-04 | OWN-2 | `Rahul` | ATT-0903 | `Person(Rahul Verma)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-05 | OWN-2 | `Priya` and `Rahul` | ATT-0925 | `Person(Priya Shah)` and `Person(Rahul Verma)`: the attendees decide even though R9 has two of each | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-06 | OWN-2 | `Anita` | ATT-0901 | `Person(Anita Desai)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |

## B. Ambiguity — OWN-3

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-07 | OWN-3 | `Priya` | ATT-0917 | `Ambiguous(Priya Nair, Priya Shah)` | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |
| TC-OWN-08 | OWN-3 | `Rahul` | ATT-1007 | `Ambiguous(Rahul Mehta, Rahul Verma)` | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |
| TC-OWN-09 | OWN-3 | `Priya` | ATT-ALL | `Ambiguous(Priya Nair, Priya Shah)` | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |
| TC-OWN-10 | OWN-3 | `Rahul` | ATT-ALL | `Ambiguous(Rahul Mehta, Rahul Verma)` | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |
| TC-OWN-11 | OWN-3 | `Priya` | ATT-0917 listed in each of its 120 orderings | the same `Ambiguous(Priya Nair, Priya Shah)` every time; candidates are always sorted | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |
| TC-OWN-12 | OWN-3 | the result for TC-OWN-07 | holds **no** chosen person: there is no "best guess" field, and it compares unequal to both `Person(Priya Nair)` and `Person(Priya Shah)` | `test_OWN_3_two_priyas_is_ambiguous` | U | READY |

## C. Qualifiers and full names — OWN-1, OWN-4

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-13 | OWN-4 | `Priya N.` and `Priya S.` | ATT-0917 | `Person(Priya Nair)` and `Person(Priya Shah)` | `test_OWN_4_qualifier_resolves` | U | READY |
| TC-OWN-14 | OWN-4 | `priya n.`, `PRIYA S.` | ATT-0917 | `Person(Priya Nair)`, `Person(Priya Shah)` (case-insensitive) | `test_OWN_4_qualifier_resolves` | U | READY |
| TC-OWN-15 | OWN-4 | `Rahul M.` and `Rahul V.` | ATT-1007 | `Person(Rahul Mehta)` and `Person(Rahul Verma)` | `test_OWN_4_qualifier_resolves` | U | READY |
| TC-OWN-16 | OWN-1 | `Priya Shah`, `Priya Nair`, `priya shah` | ATT-0917 | `Person(Priya Shah)`, `Person(Priya Nair)`, `Person(Priya Shah)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-17 | OWN-1 | `Anita Desai`, `anita desai` | ATT-0901 | `Person(Anita Desai)` both | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-18 | OWN-4 | in one meeting (ATT-0917): resolve `Priya N.` first, then `Priya` | the second call is still `Ambiguous(Priya Nair, Priya Shah)`. Naming Priya Nair on another line does **not** make the bare `Priya` mean Priya Shah (no elimination) | `test_OWN_4_no_resolution_by_elimination` | U | READY |
| TC-OWN-19 | OWN-4 | in ATT-0917: `Priya N.` three times, then `Priya` once | the single `Priya` is `Ambiguous(Priya Nair, Priya Shah)` | `test_OWN_4_no_resolution_by_elimination` | U | READY |
| TC-OWN-20 | OWN-4 | `Priya S.` then `Priya N.` then `Priya` in ATT-ALL (every candidate named) | still `Ambiguous` | `test_OWN_4_no_resolution_by_elimination` | U | READY |

## D. Attendees first, then the roster — OWN-2

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-21 | OWN-2 | `Rahul` | ATT-NONE, roster R9 | `Ambiguous(Rahul Mehta, Rahul Verma)` (Corpus `…09-23-standup`) | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-22 | OWN-2 | `Sam` | ATT-NONE, roster R9 | `Person(Sam Okafor)` (Corpus `…09-23-standup`) | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-23 | OWN-2 | `Sam` | ATT-0916 (attendees exist but none is a Sam), roster R9 | `Person(Sam Okafor)`: no attendee match, so the roster is used | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-24 | OWN-2 | `Priya` | ATT-0903, roster R9 | `Person(Priya Shah)`. An attendee matches, so the roster (which also has Priya Nair) is **not** consulted | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-25 | OWN-2 | `Priya N.` | ATT-0903, roster R9 | `Person(Priya Nair)`: the only attendee Priya (Shah) does not match the qualifier, so the roster step applies (OWN-2 read literally) | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-26 | OWN-2 | `Karan` | ATT-NONE, roster R9 | `Person(Karan Joshi)` | `test_OWN_2_attendees_before_roster` | U | READY |

## E. Handles — OWN-1

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-27 | OWN-1 | `@anita` | ATT-0918 | `Person(Anita Desai)` (Corpus `…09-18-design-review`) | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-28 | OWN-1 | `@Anita` and `@ANITA` | ATT-0918 | `Person(Anita Desai)` | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |
| TC-OWN-29 | OWN-1 | `@anita` | ATT-0903 (Anita is not there), roster R9 | `Person(Anita Desai)` through the roster | `test_OWN_2_attendees_before_roster` | U | READY |
| TC-OWN-30 | OWN-1 | `@priya` | ATT-0917 | proposed: `Ambiguous(Priya Nair, Priya Shah)`, same as the bare name | `test_OWN_1_first_name_initial_handle_full_name` | U | READY |

## F. Groups and unassigned — OWN-1, OWN-5, OWN-7, Q7

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-31 | OWN-5 | `Everyone`, `everyone`, `EVERYONE` | any | `Group(Everyone)`, `owner_kind = group` | `test_OWN_5_group_kind` | U | READY |
| TC-OWN-32 | OWN-5 | `Team`, `team` | any | `Group(Team)` (Corpus `…10-01-quote-portal-weekly`) | `test_OWN_5_group_kind` | U | READY |
| TC-OWN-33 | OWN-5 | `Everyone` | ATT-NONE and an empty roster | `Group(Everyone)`: a group needs no roster | `test_OWN_5_group_kind` | U | READY |
| TC-OWN-34 | OWN-7 | `Someone`, `TBD`, `tbd` | any | `Unassigned` | `test_OWN_7_unassigned` | U | READY |
| TC-OWN-35 | OWN-7 | no owner phrase (`None`) and `""` | any | `Unassigned` | `test_OWN_7_unassigned` | U | READY |
| TC-OWN-36 | Q7 | `Everyone`, `Team` | any | the result carries nothing that lets a caller fan the item out to attendees; the type has no attendee list | `test_OWN_5_group_kind` | U | READY |

## G. Several owners and supporters — OWN-6

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-37 | OWN-6 | `Anita & Rahul` | ATT-0918 | owners `[Person(Anita Desai), Person(Rahul Mehta)]`, no collaborators (Corpus) | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-38 | OWN-6 | `Anita & Rahul` | ATT-1007 | owners `[Person(Anita Desai), Ambiguous(Rahul Mehta, Rahul Verma)]`: each owner is resolved on its own | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-39 | OWN-6 | `Priya N. & Priya S.` | ATT-0917 | owners `[Person(Priya Nair), Person(Priya Shah)]` | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-40 | OWN-6 | `Lena (with Priya)` | ATT-0918 | owners `[Person(Lena Fischer)]`, collaborators `[Person(Priya Nair)]` (Corpus) | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-41 | OWN-6 | `Lena (with Priya N.)` | ATT-0917 | owners `[Person(Lena Fischer)]`, collaborators `[Person(Priya Nair)]` | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-42 | OWN-6 | `Lena (with Priya)` | ATT-0918 | exactly **one** owner. Priya is never an owner | `test_OWN_6_multi_owner_and_supporter` | U | READY |
| TC-OWN-43 | OWN-6 | `Lena (with Priya)` | ATT-0917 (two Priyas) | owners `[Person(Lena Fischer)]`, collaborators `[Ambiguous(Priya Nair, Priya Shah)]` | `test_OWN_6_multi_owner_and_supporter` | U | READY |

## H. Aliases — Q3

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-OWN-44 | Q3 | no alias map; `Priya` in ATT-0917 | `Ambiguous(Priya Nair, Priya Shah)` | `test_Q3_no_alias_stays_ambiguous` | U | READY |
| TC-OWN-45 | Q3 | alias `Priya → Priya Nair`; `Priya` in ATT-0917 | `Person(Priya Nair)` | `test_Q3_alias_resolves_ambiguity` | U | READY |
| TC-OWN-46 | Q3 | the same alias; `Priya` in ATT-0903 (only Priya Shah present) | `Person(Priya Shah)`: an alias is applied only where the phrase would otherwise be ambiguous | `test_Q3_alias_resolves_ambiguity` | U | READY |
| TC-OWN-47 | Q3 | the same alias; `Priya S.` in ATT-0917 | `Person(Priya Shah)`: an explicit qualifier beats an alias | `test_Q3_alias_resolves_ambiguity` | U | READY |
| TC-OWN-48 | Q3 | the same alias; `Rahul` in ATT-1007 | `Ambiguous(Rahul Mehta, Rahul Verma)`: the alias does not touch another name | `test_Q3_no_alias_stays_ambiguous` | U | READY |

## I. A phrase that matches nobody — OWN-7

| ID | Req | Phrase | Attendees | Then | Test | Type | Status |
|---|---|---|---|---|---|---|---|
| TC-OWN-49 | OWN-7 | `Zed` | ATT-0901, roster R9 | `Unassigned` with the raw text `Zed` kept and a warning `owner-not-in-roster` | `test_OWN_7_unassigned` | U | READY |
| TC-OWN-50 | OWN-7 | each of `Everybody`, `Anita and Rahul`, `Desai` | ATT-0901, roster R9 | the same as TC-OWN-49; never the closest name | `test_OWN_7_unassigned` | U | READY |
| TC-OWN-51 | OWN-7 | `Priya Z.` (a qualifier that matches nobody) | ATT-0917, roster R9 | the same as TC-OWN-49 | `test_OWN_7_unassigned` | U | READY |

## J. The roster — OWN-2

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-OWN-52 | OWN-2 | the attendee lists of the 33 readable notes, no config names | roster equals R9 exactly (9 names, sorted) | `test_OWN_2_roster_is_union_of_attendees_and_config` | G | READY |
| TC-OWN-53 | OWN-2 | the same plus a config name `Zed Config` | 10 names, sorted | `test_OWN_2_roster_is_union_of_attendees_and_config` | U | READY |
| TC-OWN-54 | OWN-2 | a config name `Priya Nair` that is already an attendee | still 9 names, no duplicate | `test_OWN_2_roster_is_union_of_attendees_and_config` | U | READY |
| TC-OWN-55 | OWN-2 | no attendees anywhere and an empty config | an empty roster | `test_OWN_2_roster_is_union_of_attendees_and_config` | U | READY |
| TC-OWN-56 | OWN-2 | the same inputs in a different order | the same roster | `test_OWN_2_roster_is_union_of_attendees_and_config` | U | READY |

## K. The command-line argument — OWN-8, FUP-5

Roster R9 unless stated.

| ID | Req | Argument | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-OWN-57 | OWN-8 | `Priya Nair`, `priya nair`, `PRIYA NAIR`, `  Priya Nair  ` | `Person(Priya Nair)` each | `test_OWN_8_argument_case_insensitive` | U | READY |
| TC-OWN-58 | OWN-8 | `Sam`, `sam` | `Person(Sam Okafor)` | `test_OWN_8_argument_exact_match` | U | READY |
| TC-OWN-59 | OWN-8 | each of `Anita`, `Karan`, `Lena`, `Meera` | the one matching person | `test_OWN_8_argument_exact_match` | U | READY |
| TC-OWN-60 | OWN-8 | `Priya` | raises `AmbiguousOwner` with candidates `[Priya Nair, Priya Shah]` (sorted); the message names both | `test_OWN_8_argument_ambiguous_lists_candidates` | U | READY |
| TC-OWN-61 | OWN-8 | `Rahul` | raises `AmbiguousOwner` with `[Rahul Mehta, Rahul Verma]` | `test_OWN_8_argument_ambiguous_lists_candidates` | U | READY |
| TC-OWN-62 | OWN-8 | `Priya` | the exception holds the candidates only: no picked person, no union of results | `test_OWN_8_argument_ambiguous_lists_candidates` | U | READY |
| TC-OWN-63 | FUP-5 | `Priya` through `followup` | the same `AmbiguousOwner`; `cli` prints both candidates and exits 2 (see `cli`) | `test_OWN_8_argument_ambiguous_lists_candidates` | U | READY |
| TC-OWN-64 | OWN-8 | `Zed` | raises `UnknownOwner` (the type is READY; its exit code is `cli`'s decision) | `test_OWN_8_argument_exact_match` | U | READY |
| TC-OWN-65 | OWN-8 | `Priya N.` | proposed: raises `UnknownOwner`: qualifier forms are not accepted as arguments | `test_OWN_8_argument_exact_match` | U | READY |
| TC-OWN-66 | OWN-8 | `Zed` with a config roster containing `Zed Config` | `Person(Zed Config)` | `test_OWN_8_argument_exact_match` | U | READY |
| TC-OWN-67 | OWN-8 | `""` and `"   "` | raises `UnknownOwner`, never a match on an empty string | `test_OWN_8_argument_exact_match` | U | READY |

## L. Identity and purity — OWN-9

| ID | Req | Given | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-OWN-68 | OWN-9 | `Priya N.` resolved, then `Priya S.` resolved, in both orders | `Priya Nair` and `Priya Shah` every time; the first call never changes the second | `test_OWN_9_resolution_does_not_change_identity` | U | READY |
| TC-OWN-69 | OWN-9 | `Person(Priya Nair)` and `Person(Priya Shah)` | unequal, each hashable; two `Person(Priya Nair)` are equal | `test_OWN_9_resolution_does_not_change_identity` | U | READY |
| TC-OWN-70 | OWN-9 | `Ambiguous(Priya Nair, Priya Shah)` built from two different candidate orders | equal (a set of candidates, stored sorted) | `test_OWN_9_resolution_does_not_change_identity` | U | READY |
| TC-OWN-71 | OWN-9 | the same call made 100 times; the attendee list and the roster passed in | identical result every time; the input lists are unchanged afterwards | `test_OWN_9_resolution_does_not_change_identity` | U | READY |

## M. Golden corpus — OWN-1..9 (requirements §12 rows)

Owner phrase and attendees come from the real notes. "Roster" is R9.

| ID | Req | Fixture | Then | Test | Type | Status |
|---|---|---|---|---|---|---|
| TC-OWN-72 | OWN-2 | `…09-01-quote-portal-kickoff` | `Priya` → Priya Nair; `Rahul` → Rahul Mehta; `Anita` → Anita Desai; `Sam` → Sam Okafor | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-73 | OWN-2 | `…09-03-billing-migration-sync` | `Karan` → Karan Joshi; `Rahul` → Rahul Verma; `Priya` → Priya Shah; `Sam` → Sam Okafor | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-74 | OWN-3 | `…09-17-billing-migration-sync` | `Priya` → `Ambiguous(Priya Nair, Priya Shah)`; `Rahul` → Rahul Verma (Mehta is not there); `Sam`, `Karan` resolve | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-75 | OWN-1, 5, 6, 7 | `…09-18-design-review` | `@anita` → Anita Desai; `Anita & Rahul` → `[Anita Desai, Rahul Mehta]`; `Lena (with Priya)` → Lena Fischer with collaborator Priya Nair; `Everyone` → `Group(Everyone)`; `TBD` → `Unassigned` | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-76 | OWN-2, 4 | `…09-23-standup` (no attendees) | `Rahul` → `Ambiguous(Rahul Mehta, Rahul Verma)`; `Sam` → Sam Okafor | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-77 | OWN-4 | `…09-29-billing-cutover-planning` | `Priya S.` → Priya Shah; `Priya N.` → Priya Nair | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-78 | OWN-3, 5 | `…09-30-q4-offsite` | `Priya` and `Rahul` → ambiguous; `Everyone` → group; table `Anita` → Anita Desai; `ACTION: Karan` → Karan Joshi; `Meera`, `Lena`, `Sam`, `Karan` resolve | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-79 | OWN-5 | `…10-01-quote-portal-weekly` | `Team` → `Group(Team)` | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-80 | OWN-3 | `…10-07-standup` | `Rahul` → `Ambiguous(Rahul Mehta, Rahul Verma)`; `Anita` → Anita Desai | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-81 | OWN-3, 4 | `…10-08-billing-go-no-go` | `Priya` → ambiguous; `Priya N.` → Priya Nair | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-82 | OWN-2, 3 | `untitled.md` (no attendees) | `Sam` → Sam Okafor; `Priya` → `Ambiguous(Priya Nair, Priya Shah)` | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-83 | OWN-2 | `…09-25-qa-sync` | `Priya` → Priya Shah; `Rahul` → Rahul Verma | `test_OWN_golden_corpus_rows` | G | READY |
| TC-OWN-84 | OWN-3, 5, 7 | the whole corpus (all 120 occurrences after fan-out) | exactly 7 ambiguous (`…09-17` Priya; `…09-23` Rahul; `…09-30` Priya and Rahul; `…10-07` Rahul; `…10-08` Priya; `untitled` Priya), 2 unassigned (`Someone` in `…09-10`, `TBD` in `…09-18`), 3 group (`Everyone` in `…09-18` and `…09-30`, `Team` in `…10-01`) | `test_OWN_golden_corpus_rows` | G | READY |

## Coverage

| Requirement | Cases |
|---|---|
| OWN-1 | TC-OWN-01 to 06, 16, 17, 27 to 31, 75 |
| OWN-2 | TC-OWN-01 to 06, 21 to 26, 29, 52 to 56, 72, 73, 76, 82, 83 |
| OWN-3 | TC-OWN-07 to 12, 74, 78, 80, 81, 82, 84 |
| OWN-4 | TC-OWN-13 to 15, 18 to 20, 77, 81 |
| OWN-5 | TC-OWN-31 to 33, 36, 78, 79, 84 |
| OWN-6 | TC-OWN-37 to 43, 75 |
| OWN-7 | TC-OWN-34, 35, 49 to 51, 75, 84 |
| OWN-8 | TC-OWN-57 to 67 |
| OWN-9 | TC-OWN-68 to 71 |
| FUP-5 | TC-OWN-63 |
| Q3 | TC-OWN-44 to 48 |
| Q7 | TC-OWN-36 |
