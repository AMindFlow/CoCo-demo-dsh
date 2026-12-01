"""Black-box acceptance tests for the installed ``coco-add`` command.

Run these in a fresh virtual environment after installing the built wheel, for
example with ``python -m pytest tests/test_coco_add.py``.  The implementation
under test is never imported: every case invokes the executable found on PATH.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from collections.abc import Callable


def _run_coco_add(*args: str) -> subprocess.CompletedProcess[str]:
    """Run the installed command, with a clear diagnostic if it is unavailable."""
    executable = shutil.which("coco-add")
    if executable is None:
        raise AssertionError(
            "cannot execute acceptance case: 'coco-add' was not found on PATH; "
            "install the built wheel into the active fresh environment first"
        )
    return subprocess.run(
        [executable, *args],
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )


def _assert_sum(args: tuple[str, str], expected: str) -> None:
    result = _run_coco_add(*args)
    assert result.returncode == 0, (
        f"coco-add {args!r} should exit 0; got {result.returncode}; "
        f"stdout={result.stdout!r}, stderr={result.stderr!r}"
    )
    assert result.stdout == f"{expected}\n", (
        f"coco-add {args!r} should write exactly {expected!r} plus newline; "
        f"got stdout={result.stdout!r}"
    )


def _assert_usage_error(*args: str) -> None:
    result = _run_coco_add(*args)
    assert result.returncode != 0, (
        f"coco-add {args!r} should reject invalid input with nonzero status; "
        f"got 0; stdout={result.stdout!r}, stderr={result.stderr!r}"
    )
    assert result.stdout == "", (
        f"coco-add {args!r} must not emit a result on invalid input; "
        f"got stdout={result.stdout!r}"
    )
    assert result.stderr.strip(), (
        f"coco-add {args!r} should explain the input error on stderr; "
        "stderr was empty"
    )


def test_add_positive_integers() -> None:
    _assert_sum(("2", "3"), "5")


def test_add_signed_integer() -> None:
    _assert_sum(("-2", "3"), "1")


def test_reject_non_integer_letters() -> None:
    _assert_usage_error("a", "3")


def test_reject_non_integer_decimal() -> None:
    _assert_usage_error("2", "3.5")


def test_reject_one_missing_argument() -> None:
    _assert_usage_error("2")


def test_reject_extra_argument() -> None:
    _assert_usage_error("2", "3", "4")


def _run_without_pytest() -> int:
    cases: tuple[Callable[[], None], ...] = (
        test_add_positive_integers,
        test_add_signed_integer,
        test_reject_non_integer_letters,
        test_reject_non_integer_decimal,
        test_reject_one_missing_argument,
        test_reject_extra_argument,
    )
    failures = 0
    for case in cases:
        try:
            case()
        except Exception as exc:  # report every case, rather than stopping early
            failures += 1
            print(f"FAIL {case.__name__}: {type(exc).__name__}: {exc}")
        else:
            print(f"PASS {case.__name__}")
    print(f"{len(cases) - failures}/{len(cases)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(_run_without_pytest())
