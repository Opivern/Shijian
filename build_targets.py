"""Build target configuration for supported Windows variants."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BuildTarget:
    key: str
    display_name: str
    qt_backend: str
    python_version: str
    requirements_file: str
    artifact_name: str
    window_title: str


TARGETS: dict[str, BuildTarget] = {
    "win7": BuildTarget(
        key="win7",
        display_name="Windows 7",
        qt_backend="pyside2",
        python_version="3.8",
        requirements_file="requirements/win7.txt",
        artifact_name="ShijianWin7",
        window_title="史鉴 (for Windows 7)",
    ),
    "win10": BuildTarget(
        key="win10",
        display_name="Windows 10/11",
        qt_backend="pyside6",
        python_version="3.12",
        requirements_file="requirements/win10.txt",
        artifact_name="ShijianWin10",
        window_title="史鉴 (for Windows 10/11)",
    ),
}


def get_target(key: str) -> BuildTarget:
    try:
        return TARGETS[key]
    except KeyError as exc:
        valid = ", ".join(sorted(TARGETS))
        raise ValueError(f"Unknown build target {key!r}. Valid targets: {valid}") from exc
