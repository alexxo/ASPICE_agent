"""Read JUnit XML test results and tie each result to its test file.

Every suite writes its results as JUnit XML (decision 4). A testcase belongs to
the test file its file attribute names; without one, its classname is read as a
path — com.acme.auth_service.CountFailuresTest is …/com/acme/auth_service/
CountFailuresTest.<ext> — dropping trailing parts until a test file matches, for
a test class inside a module (decision 11). A testcase without a classname is
a file that could not be collected — pytest names its module in name — and
belongs to that file (FB-81). Maven Surefire and pytest (whose default xunit2
format writes only classname and name) need nothing more.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

__all__ = ["TestResult", "map_to_file", "read_results", "ResultsError"]


class ResultsError(Exception):
    """A results file that is not JUnit XML."""


@dataclass(frozen=True)
class TestResult:
    __test__ = False  # not a pytest test class

    classname: str
    name: str
    file: str | None  # the file attribute, when the runner writes one
    outcome: str  # passed, failed, error or skipped
    seconds: float | None = None  # the time attribute, when the runner writes one

    @property
    def label(self) -> str:
        return f"{self.classname}.{self.name}" if self.classname else self.name


def read_results(paths: list[Path]) -> list[TestResult]:
    results: list[TestResult] = []
    for path in paths:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as err:
            raise ResultsError(f"{path.name} is not XML: {err}") from err
        for case in root.iter("testcase"):
            results.append(
                TestResult(
                    case.get("classname", ""),
                    case.get("name", ""),
                    case.get("file"),
                    _outcome(case),
                    _seconds(case.get("time")),
                )
            )
    return results


def _seconds(value: str | None) -> float | None:
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def _outcome(case: ET.Element) -> str:
    tags = {child.tag for child in case}
    if "error" in tags:
        return "error"
    if "failure" in tags:
        return "failed"
    if "skipped" in tags:
        return "skipped"
    return "passed"


def _stem(path: str) -> str:
    p = PurePosixPath(path)
    return p.with_suffix("").as_posix() if p.suffix else p.as_posix()


def _matches(test_file: str, wanted: str) -> bool:
    stem = _stem(test_file)
    return stem == wanted or stem.endswith("/" + wanted)


def map_to_file(result: TestResult, test_files: list[str]) -> str | None:
    """The test file a result belongs to, or None when none matches."""
    # the file attribute, else a classname that is a file path (vitest, FB-15)
    paths = [result.file, result.classname if "/" in (result.classname or "") else None]
    for path in filter(None, paths):
        wanted = _stem(path.replace("\\", "/").lstrip("./"))
        hits = [f for f in test_files if _matches(f, wanted)]
        if len(hits) == 1:
            return hits[0]
    # a collection error: no classname, the module in name (FB-81)
    parts = [p for p in (result.classname or result.name).split(".") if p]
    for end in range(len(parts), 0, -1):
        wanted = "/".join(parts[:end])
        hits = [f for f in test_files if _matches(f, wanted)]
        if len(hits) == 1:
            return hits[0]
    return None
