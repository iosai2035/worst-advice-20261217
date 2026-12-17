"""Tests for the worst-advice one-liner entry."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

try:
    import pytest
except ModuleNotFoundError:  # plain-assert fallback, see __main__ below

    class _PytestStub:
        @staticmethod
        @contextmanager
        def raises(exc_type: type[BaseException]) -> Iterator[None]:
            try:
                yield
            except exc_type:
                return
            raise AssertionError(f"expected {exc_type.__name__}")

    pytest = _PytestStub()  # type: ignore[assignment]

from main import (
    CANDIDATES,
    MAX_CHARS,
    score_candidate,
    select_line,
    validate_candidate,
    write_entry,
)

HERE = Path(__file__).resolve().parent


def test_pool_has_at_least_eight_angles() -> None:
    angles = {angle.split(" /")[0] for angle, _ in CANDIDATES}
    assert len(CANDIDATES) >= 8
    assert len(angles) >= 6


def test_every_candidate_passes_the_gate() -> None:
    for _angle, line in CANDIDATES:
        validate_candidate(line)  # must not raise
        assert 1 <= len(line) <= MAX_CHARS
        assert line.strip()


def test_winner_length_gate() -> None:
    winner = select_line()
    assert 1 <= len(winner) <= 140


def test_winner_is_one_sentence_one_line() -> None:
    winner = select_line()
    assert "\n" not in winner
    assert winner.endswith(".")
    assert winner.count(".") == 1
    assert "!" not in winner and "?" not in winner


def test_winner_has_premise_and_damage() -> None:
    winner = select_line()
    assert "said" in winner  # the advice is named
    assert "so I" in winner  # the writer actually followed it
    assert any(
        word in winner.lower()
        for word in ("paid", "flooded", "$600", "sunday")
    )  # concrete damage, landing late


def test_winner_is_family_friendly() -> None:
    winner = select_line().lower()
    for word in ("damn", "hell", "shit", "fuck", "bitch", "bastard"):
        assert word not in winner.split()


def test_selection_is_deterministic() -> None:
    assert select_line() == select_line()
    reversed_pool = tuple(reversed(CANDIDATES))
    assert select_line(reversed_pool) == select_line()


def test_winner_outscores_every_other_candidate() -> None:
    winner = select_line()
    for _angle, line in CANDIDATES:
        if line != winner:
            assert score_candidate(winner) >= score_candidate(line)


def test_validate_rejects_bad_lines() -> None:
    with pytest.raises(ValueError):
        validate_candidate("x" * 141 + ".")
    with pytest.raises(ValueError):
        validate_candidate("Two sentences. Really.")
    with pytest.raises(ValueError):
        validate_candidate("   ")
    with pytest.raises(ValueError):
        validate_candidate("No terminal period")


def test_written_file_content(tmp_path: Path) -> None:
    target = tmp_path / "nested" / "entry.txt"
    written = write_entry(select_line(), output_path=target)
    assert written == target
    assert target.read_text(encoding="utf-8") == select_line() + "\n"


def test_fallback_on_unwritable_output(tmp_path: Path) -> None:
    blocker = tmp_path / "blocker"
    blocker.write_text("a file, not a directory", encoding="utf-8")
    unwritable = blocker / "entry.txt"  # parent is a file: mkdir fails
    fallback = tmp_path / "entry.txt"
    written = write_entry(
        select_line(), output_path=unwritable, fallback_path=fallback
    )
    assert written == fallback
    assert fallback.read_text(encoding="utf-8") == select_line() + "\n"


def test_winner_lands_damage_last_and_encodes_utf8() -> None:
    winner = select_line()
    # Length sweet spot: room for setup and cost, nothing dragging.
    assert 110 <= len(winner) <= 138
    # The punch word is the final word; nothing trails after it.
    assert winner.rsplit(" ", 1)[-1] == "Sunday."
    assert winner.encode("utf-8").decode("utf-8") == winner


def test_program_runs_and_prints_line(tmp_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, str(HERE / "main.py")],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    assert result.returncode == 0
    printed = result.stdout.strip()
    assert printed == select_line()
    assert len(printed) <= 140


if __name__ == "__main__":
    # Plain-assert runner for environments without pytest:
    #   python3 test_entry.py
    import inspect

    failures = 0
    for name, fn in sorted(globals().items()):
        if not name.startswith("test_") or not callable(fn):
            continue
        try:
            if "tmp_path" in inspect.signature(fn).parameters:
                with tempfile.TemporaryDirectory() as tmp:
                    fn(Path(tmp))
            else:
                fn()
        except Exception as error:  # noqa: BLE001 - report and continue
            failures += 1
            print(f"FAIL {name}: {error!r}")
        else:
            print(f"ok   {name}")
    raise SystemExit(1 if failures else 0)
