"""owners module: OWN-1..9, FUP-5, Q3, Q7. Cases come from src/actiontrack/owners/test_cases.md."""

from __future__ import annotations

import dataclasses
from collections import Counter
from itertools import permutations

import pytest

from actiontrack.metadata import extract_metadata
from actiontrack.owners import (
    Ambiguous,
    AmbiguousOwner,
    Group,
    Person,
    Resolution,
    Unassigned,
    UnknownOwner,
    build_roster,
    resolve,
    resolve_argument,
)
from actiontrack.parser import parse_items
from conftest import NOTES_DIR

R9 = ["Anita Desai", "Karan Joshi", "Lena Fischer", "Meera Iyer", "Priya Nair", "Priya Shah",
      "Rahul Mehta", "Rahul Verma", "Sam Okafor"]
ATT = {
    "0901": ["Priya Nair", "Rahul Mehta", "Anita Desai", "Sam Okafor"],
    "0903": ["Karan Joshi", "Sam Okafor", "Rahul Verma", "Priya Shah"],
    "0916": ["Anita Desai", "Lena Fischer", "Meera Iyer"],
    "0917": ["Karan Joshi", "Sam Okafor", "Rahul Verma", "Priya Shah", "Priya Nair"],
    "0918": ["Anita Desai", "Rahul Mehta", "Priya Nair", "Lena Fischer"],
    "0925": ["Priya Shah", "Rahul Verma"],
    "1007": ["Rahul Mehta", "Rahul Verma", "Anita Desai"],
    "ALL": list(R9),
    "NONE": [],
}


def case(id_: str, *values: object) -> object:
    return pytest.param(*values, id=id_)


def amb(*names: str) -> Ambiguous:
    return Ambiguous(tuple(names))


def res(phrase: str | None, att: str, roster: list[str] | None = None,
        aliases: dict[str, str] | None = None) -> Resolution:
    return resolve(phrase, ATT[att], R9 if roster is None else roster, aliases)


def one(phrase: str | None, att: str, roster: list[str] | None = None,
        aliases: dict[str, str] | None = None) -> object:
    result = res(phrase, att, roster, aliases)
    assert len(result.owners) == 1, result
    return result.owners[0]


# --- A. a first name with one match among the attendees --------------------------------------------

@pytest.mark.parametrize(
    ("phrase", "att", "expected"),
    [
        case("TC-OWN-01", "Priya", "0901", Person("Priya Nair")),
        case("TC-OWN-02", "Priya", "0903", Person("Priya Shah")),
        case("TC-OWN-03", "Rahul", "0901", Person("Rahul Mehta")),
        case("TC-OWN-04", "Rahul", "0903", Person("Rahul Verma")),
        case("TC-OWN-06", "Anita", "0901", Person("Anita Desai")),
        case("TC-OWN-16", "Priya Shah", "0917", Person("Priya Shah")),
        case("TC-OWN-16", "Priya Nair", "0917", Person("Priya Nair")),
        case("TC-OWN-16", "priya shah", "0917", Person("Priya Shah")),
        case("TC-OWN-17", "Anita Desai", "0901", Person("Anita Desai")),
        case("TC-OWN-17", "anita desai", "0901", Person("Anita Desai")),
        case("TC-OWN-27", "@anita", "0918", Person("Anita Desai")),
        case("TC-OWN-28", "@Anita", "0918", Person("Anita Desai")),
        case("TC-OWN-28", "@ANITA", "0918", Person("Anita Desai")),
        case("TC-OWN-30", "@priya", "0917", amb("Priya Nair", "Priya Shah")),
    ],
)
def test_OWN_1_first_name_initial_handle_full_name(phrase: str, att: str, expected: object) -> None:
    assert one(phrase, att) == expected


# --- B. ambiguity ---------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("phrase", "att", "expected"),
    [
        case("TC-OWN-07", "Priya", "0917", amb("Priya Nair", "Priya Shah")),
        case("TC-OWN-08", "Rahul", "1007", amb("Rahul Mehta", "Rahul Verma")),
        case("TC-OWN-09", "Priya", "ALL", amb("Priya Nair", "Priya Shah")),
        case("TC-OWN-10", "Rahul", "ALL", amb("Rahul Mehta", "Rahul Verma")),
    ],
)
def test_OWN_3_two_priyas_is_ambiguous(phrase: str, att: str, expected: Ambiguous) -> None:
    assert one(phrase, att) == expected
    result = one(phrase, att)
    assert isinstance(result, Ambiguous)  # TC-OWN-12: no chosen person, unequal to every candidate
    assert all(result != Person(name) for name in result.candidates)
    assert [f.name for f in dataclasses.fields(result)] == ["candidates"]
    assert list(result.candidates) == sorted(result.candidates)
    if att == "0917":  # TC-OWN-11: every one of the 120 attendee orderings gives the same result
        orderings = {resolve(phrase, list(order), R9).owners[0] for order in permutations(ATT["0917"])}
        assert orderings == {expected}


# --- C. qualifiers and elimination ------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("phrase", "att", "expected"),
    [
        case("TC-OWN-13", "Priya N.", "0917", Person("Priya Nair")),
        case("TC-OWN-13", "Priya S.", "0917", Person("Priya Shah")),
        case("TC-OWN-14", "priya n.", "0917", Person("Priya Nair")),
        case("TC-OWN-14", "PRIYA S.", "0917", Person("Priya Shah")),
        case("TC-OWN-15", "Rahul M.", "1007", Person("Rahul Mehta")),
        case("TC-OWN-15", "Rahul V.", "1007", Person("Rahul Verma")),
    ],
)
def test_OWN_4_qualifier_resolves(phrase: str, att: str, expected: Person) -> None:
    assert one(phrase, att) == expected


@pytest.mark.parametrize(
    ("earlier", "att"),
    [
        case("TC-OWN-18", ["Priya N."], "0917"),
        case("TC-OWN-19", ["Priya N."] * 3, "0917"),
        case("TC-OWN-20", ["Priya S.", "Priya N."], "ALL"),
    ],
)
def test_OWN_4_no_resolution_by_elimination(earlier: list[str], att: str) -> None:
    for phrase in earlier:
        assert isinstance(one(phrase, att), Person)
    assert one("Priya", att) == amb("Priya Nair", "Priya Shah")  # stateless: earlier lines change nothing


# --- D. attendees first, then the roster ---------------------------------------------------------------------

@pytest.mark.parametrize(
    ("phrase", "att", "expected"),
    [
        case("TC-OWN-05", "Priya", "0925", Person("Priya Shah")),
        case("TC-OWN-05", "Rahul", "0925", Person("Rahul Verma")),
        case("TC-OWN-21", "Rahul", "NONE", amb("Rahul Mehta", "Rahul Verma")),
        case("TC-OWN-22", "Sam", "NONE", Person("Sam Okafor")),
        case("TC-OWN-23", "Sam", "0916", Person("Sam Okafor")),
        case("TC-OWN-24", "Priya", "0903", Person("Priya Shah")),
        case("TC-OWN-25", "Priya N.", "0903", Person("Priya Nair")),
        case("TC-OWN-26", "Karan", "NONE", Person("Karan Joshi")),
        case("TC-OWN-29", "@anita", "0903", Person("Anita Desai")),
    ],
)
def test_OWN_2_attendees_before_roster(phrase: str, att: str, expected: object) -> None:
    assert one(phrase, att) == expected


# --- F. groups and unassigned ------------------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("phrase", "expected"),
    [case("TC-OWN-31", "Everyone", Group("Everyone")), case("TC-OWN-31", "everyone", Group("Everyone")),
     case("TC-OWN-31", "EVERYONE", Group("Everyone")), case("TC-OWN-32", "Team", Group("Team")),
     case("TC-OWN-32", "team", Group("Team"))],
)
def test_OWN_5_group_kind(phrase: str, expected: Group) -> None:
    assert one(phrase, "0901") == expected
    assert one(phrase, "NONE", roster=[]) == expected  # TC-OWN-33: a group needs no roster
    assert [f.name for f in dataclasses.fields(Group)] == ["name"]  # TC-OWN-36: nothing to fan out


@pytest.mark.parametrize(
    ("phrase", "att", "warned"),
    [
        case("TC-OWN-34", "Someone", "0901", False), case("TC-OWN-34", "TBD", "0901", False),
        case("TC-OWN-34", "tbd", "0901", False), case("TC-OWN-35", None, "0901", False),
        case("TC-OWN-35", "", "0901", False), case("TC-OWN-35", "   ", "0901", False),
        case("TC-OWN-49", "Zed", "0901", True), case("TC-OWN-50", "Everybody", "0901", True),
        case("TC-OWN-50", "Anita and Rahul", "0901", True), case("TC-OWN-50", "Desai", "0901", True),
        case("TC-OWN-51", "Priya Z.", "0917", True),
    ],
)
def test_OWN_7_unassigned(phrase: str | None, att: str, warned: bool) -> None:
    result = res(phrase, att)
    assert result.owners == (Unassigned(),)
    if not warned:
        assert result.warnings == ()
        return
    only = result.owners[0]  # D-OWN-6: raw phrase kept, warning raised, never the closest name
    assert isinstance(only, Unassigned) and only.raw_phrase == phrase
    assert [w.code for w in result.warnings] == ["owner-not-in-roster"]
    assert phrase is not None and phrase in result.warnings[0].message


# --- G. several owners and supporters -------------------------------------------------------------------------------

def test_OWN_6_multi_owner_and_supporter() -> None:
    anita_rahul = res("Anita & Rahul", "0918")  # TC-OWN-37
    assert anita_rahul.owners == (Person("Anita Desai"), Person("Rahul Mehta"))
    assert anita_rahul.collaborators == ()
    both = res("Anita & Rahul", "1007")  # TC-OWN-38: each owner is resolved on its own
    assert both.owners == (Person("Anita Desai"), amb("Rahul Mehta", "Rahul Verma"))
    assert res("Priya N. & Priya S.", "0917").owners == (Person("Priya Nair"), Person("Priya Shah"))  # 39
    lena = res("Lena (with Priya)", "0918")  # TC-OWN-40, TC-OWN-42
    assert lena.owners == (Person("Lena Fischer"),) and lena.collaborators == (Person("Priya Nair"),)
    lena_n = res("Lena (with Priya N.)", "0917")  # TC-OWN-41
    assert lena_n.owners == (Person("Lena Fischer"),) and lena_n.collaborators == (Person("Priya Nair"),)
    ambiguous = res("Lena (with Priya)", "0917")  # TC-OWN-43: never guessed
    assert ambiguous.owners == (Person("Lena Fischer"),)
    assert ambiguous.collaborators == (amb("Priya Nair", "Priya Shah"),)
    nobody = res("Lena (with Zed)", "0918")  # a collaborator who matches nobody is only a warning
    assert nobody.collaborators == () and [w.code for w in nobody.warnings] == ["owner-not-in-roster"]


# --- H. aliases -----------------------------------------------------------------------------------------------------------

def test_Q3_no_alias_stays_ambiguous() -> None:
    assert one("Priya", "0917") == amb("Priya Nair", "Priya Shah")  # TC-OWN-44
    alias = {"Priya": "Priya Nair"}
    assert one("Rahul", "1007", aliases=alias) == amb("Rahul Mehta", "Rahul Verma")  # TC-OWN-48


def test_Q3_alias_resolves_ambiguity() -> None:
    alias = {"Priya": "Priya Nair"}
    assert one("Priya", "0917", aliases=alias) == Person("Priya Nair")  # TC-OWN-45
    assert one("Priya", "0903", aliases=alias) == Person("Priya Shah")  # TC-OWN-46: only if ambiguous
    assert one("Priya S.", "0917", aliases=alias) == Person("Priya Shah")  # TC-OWN-47: qualifier wins
    assert one("priya", "0917", aliases={"PRIYA": "Priya Nair"}) == Person("Priya Nair")  # keys case-fold
    # Design D-11: an alias whose target is not among the candidates never invents a match.
    assert one("Priya", "0917", aliases={"Priya": "Sam Okafor"}) == amb("Priya Nair", "Priya Shah")


# --- J. the roster -----------------------------------------------------------------------------------------------------------

def readable_attendees() -> list[list[str]]:
    lists: list[list[str]] = []
    for path in sorted(NOTES_DIR.glob("*.md")):
        data = path.read_bytes()
        if data and b"\x00" not in data:
            lists.append(list(extract_metadata(path.name, data.decode("utf-8")).attendees))
    return lists


def test_OWN_2_roster_is_union_of_attendees_and_config() -> None:
    assert list(build_roster(readable_attendees(), [])) == R9  # TC-OWN-52
    assert len(build_roster(readable_attendees(), ["Zed Config"])) == 10  # TC-OWN-53
    assert "Zed Config" in build_roster(readable_attendees(), ["Zed Config"])
    assert len(build_roster(readable_attendees(), ["Priya Nair"])) == 9  # TC-OWN-54
    assert build_roster([], []) == ()  # TC-OWN-55
    forward = build_roster([["B Two", "A One"], ["C Three"]], ["D Four"])  # TC-OWN-56
    backward = build_roster([["C Three"], ["A One", "B Two"]], ["D Four"])
    assert forward == backward == ("A One", "B Two", "C Three", "D Four")


# --- K. the command-line argument ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("text", ["Priya Nair", "priya nair", "PRIYA NAIR", "  Priya Nair  "],
                         ids=["TC-OWN-57:a", "TC-OWN-57:b", "TC-OWN-57:c", "TC-OWN-57:d"])
def test_OWN_8_argument_case_insensitive(text: str) -> None:
    assert resolve_argument(text, R9) == Person("Priya Nair")


def test_OWN_8_argument_exact_match() -> None:
    assert resolve_argument("Sam", R9) == resolve_argument("sam", R9) == Person("Sam Okafor")  # TC-OWN-58
    for first, full in [("Anita", "Anita Desai"), ("Karan", "Karan Joshi"), ("Lena", "Lena Fischer"),
                        ("Meera", "Meera Iyer")]:  # TC-OWN-59
        assert resolve_argument(first, R9) == Person(full)
    with pytest.raises(UnknownOwner):  # TC-OWN-64
        resolve_argument("Zed", R9)
    with pytest.raises(UnknownOwner):  # TC-OWN-65: qualifier forms are not accepted (D-OWN-3)
        resolve_argument("Priya N.", R9)
    assert resolve_argument("Zed", [*R9, "Zed Config"]) == Person("Zed Config")  # TC-OWN-66
    for empty in ("", "   "):  # TC-OWN-67
        with pytest.raises(UnknownOwner):
            resolve_argument(empty, R9)


@pytest.mark.parametrize(
    ("text", "names"),
    [case("TC-OWN-60", "Priya", ["Priya Nair", "Priya Shah"]),
     case("TC-OWN-61", "Rahul", ["Rahul Mehta", "Rahul Verma"])],
)
def test_OWN_8_argument_ambiguous_lists_candidates(text: str, names: list[str]) -> None:
    with pytest.raises(AmbiguousOwner) as info:
        resolve_argument(text, R9)
    assert info.value.candidates == tuple(names)  # sorted (TC-OWN-60, 61)
    assert all(name in str(info.value) for name in names)
    assert [f for f in vars(info.value) if f not in {"candidates", "args"}] == []  # TC-OWN-62, 63


# --- L. identity and purity -----------------------------------------------------------------------------------------------------

def test_OWN_9_resolution_does_not_change_identity() -> None:
    for first, second in (("Priya N.", "Priya S."), ("Priya S.", "Priya N.")):  # TC-OWN-68
        a, b = one(first, "0917"), one(second, "0917")
        assert {a, b} == {Person("Priya Nair"), Person("Priya Shah")}
    assert Person("Priya Nair") != Person("Priya Shah")  # TC-OWN-69
    assert len({Person("Priya Nair"), Person("Priya Shah"), Person("Priya Nair")}) == 2
    assert amb("Priya Shah", "Priya Nair") == amb("Priya Nair", "Priya Shah")  # TC-OWN-70
    attendees, roster = list(ATT["0917"]), list(R9)  # TC-OWN-71
    results = {resolve("Priya", attendees, roster).owners[0] for _ in range(100)}
    assert len(results) == 1 and attendees == ATT["0917"] and roster == R9


# --- M. golden corpus --------------------------------------------------------------------------------------------------------------

def note_resolutions(name: str) -> list[tuple[str | None, Resolution]]:
    text = (NOTES_DIR / name).read_text(encoding="utf-8")
    meta = extract_metadata(name, text)
    roster = list(build_roster(readable_attendees(), []))
    return [(item.owner_phrase, resolve(item.owner_phrase, meta.attendees, roster))
            for item in parse_items(text, meta.end_line).items]


def by_phrase(name: str) -> dict[str, tuple[object, ...]]:
    return {phrase or "": r.owners for phrase, r in note_resolutions(name)}


def test_OWN_golden_corpus_rows() -> None:
    p = by_phrase("2026-09-01-quote-portal-kickoff.md")  # TC-OWN-72
    assert p == {"Priya": (Person("Priya Nair"),), "Rahul": (Person("Rahul Mehta"),),
                 "Anita": (Person("Anita Desai"),), "Sam": (Person("Sam Okafor"),)}
    p = by_phrase("2026-09-03-billing-migration-sync.md")  # TC-OWN-73
    assert p["Karan"] == (Person("Karan Joshi"),) and p["Rahul"] == (Person("Rahul Verma"),)
    assert p["Priya"] == (Person("Priya Shah"),) and p["Sam"] == (Person("Sam Okafor"),)
    p = by_phrase("2026-09-17-billing-migration-sync.md")  # TC-OWN-74
    assert p["Priya"] == (amb("Priya Nair", "Priya Shah"),) and p["Rahul"] == (Person("Rahul Verma"),)
    assert p["Sam"] == (Person("Sam Okafor"),) and p["Karan"] == (Person("Karan Joshi"),)
    p = by_phrase("2026-09-18-design-review.md")  # TC-OWN-75
    assert p["@anita"] == (Person("Anita Desai"),)
    assert p["Anita & Rahul"] == (Person("Anita Desai"), Person("Rahul Mehta"))
    assert p["Lena (with Priya)"] == (Person("Lena Fischer"),)
    collaborators = [r.collaborators for ph, r in note_resolutions("2026-09-18-design-review.md")
                     if ph == "Lena (with Priya)"]
    assert collaborators == [(Person("Priya Nair"),)]
    assert p["Everyone"] == (Group("Everyone"),) and p["TBD"] == (Unassigned(),)
    p = by_phrase("2026-09-23-standup.md")  # TC-OWN-76
    assert p == {"Rahul": (amb("Rahul Mehta", "Rahul Verma"),), "Sam": (Person("Sam Okafor"),)}
    p = by_phrase("2026-09-29-billing-cutover-planning.md")  # TC-OWN-77
    assert p["Priya S."] == (Person("Priya Shah"),) and p["Priya N."] == (Person("Priya Nair"),)
    p = by_phrase("2026-09-30-q4-offsite.md")  # TC-OWN-78
    assert p["Priya"] == (amb("Priya Nair", "Priya Shah"),) and p["Rahul"] == (amb("Rahul Mehta", "Rahul Verma"),)
    assert p["Everyone"] == (Group("Everyone"),) and p["Anita"] == (Person("Anita Desai"),)
    assert p["Karan"] == (Person("Karan Joshi"),) and p["Meera"] == (Person("Meera Iyer"),)
    assert p["Lena"] == (Person("Lena Fischer"),) and p["Sam"] == (Person("Sam Okafor"),)
    assert by_phrase("2026-10-01-quote-portal-weekly.md")["Team"] == (Group("Team"),)  # TC-OWN-79
    p = by_phrase("2026-10-07-standup.md")  # TC-OWN-80
    assert p == {"Rahul": (amb("Rahul Mehta", "Rahul Verma"),), "Anita": (Person("Anita Desai"),)}
    p = by_phrase("2026-10-08-billing-go-no-go.md")  # TC-OWN-81
    assert p["Priya"] == (amb("Priya Nair", "Priya Shah"),) and p["Priya N."] == (Person("Priya Nair"),)
    p = by_phrase("untitled.md")  # TC-OWN-82
    assert p["Sam"] == (Person("Sam Okafor"),) and p["Priya"] == (amb("Priya Nair", "Priya Shah"),)
    p = by_phrase("2026-09-25-qa-sync.md")  # TC-OWN-83
    assert p["Priya"] == (Person("Priya Shah"),) and p["Rahul"] == (Person("Rahul Verma"),)

    kinds: Counter[str] = Counter()  # TC-OWN-84: all 120 occurrences after fan-out
    total = 0
    for path in sorted(NOTES_DIR.glob("*.md")):
        data = path.read_bytes()
        if not data or b"\x00" in data:
            continue
        for _, resolution in note_resolutions(path.name):
            for owner in resolution.owners:
                total += 1
                kinds[type(owner).__name__] += 1
    assert total == 120
    assert (kinds["Ambiguous"], kinds["Unassigned"], kinds["Group"]) == (7, 2, 3)
    assert kinds["Person"] == 108
