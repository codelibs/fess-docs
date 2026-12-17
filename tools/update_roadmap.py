#!/usr/bin/env python3
"""Regenerate the version-dependent parts of <lang>/roadmap.rst from versions.json.

The roadmap went unchanged for years because no release step touched it. Two
things here keep that from happening again:

  * the released and in-development versions, and the links that depend on
    them, are generated, and
  * "roadmap_reviewed" in versions.json has to equal "release". Switching the
    documentation to a new release therefore fails --check until somebody has
    read the direction section again, edited it if needed, and said so.

The direction themes themselves are prose and are edited by hand in each
language, outside the GENERATED markers.

Usage:
    python3 tools/update_roadmap.py            rewrite the generated blocks
    python3 tools/update_roadmap.py --check    report what would change or is
                                               unreviewed, change nothing
"""
from __future__ import annotations

import argparse
import pathlib
import sys

from update_eol import ConfigError, load_versions

ROOT = pathlib.Path(__file__).resolve().parent.parent
RELEASE_URL = "https://github.com/codelibs/fess/releases/tag/fess-{version}.0"

LABELS = {
    "ja": {
        "latest": "最新版",
        "development": "開発中",
        "notes": "リリースノート",
        "eol": "サポート期間",
        "experimental": "実験的機能の一覧",
    },
    "en": {
        "latest": "Latest release",
        "development": "In development",
        "notes": "release notes",
        "eol": "Support periods",
        "experimental": "Experimental features",
    },
    "de": {
        "latest": "Neueste Version",
        "development": "In Entwicklung",
        "notes": "Versionshinweise",
        "eol": "Supportzeiträume",
        "experimental": "Experimentelle Funktionen",
    },
    "es": {
        "latest": "Última versión",
        "development": "En desarrollo",
        "notes": "notas de la versión",
        "eol": "Periodos de soporte",
        "experimental": "Funciones experimentales",
    },
    "fr": {
        "latest": "Dernière version",
        "development": "En développement",
        "notes": "notes de version",
        "eol": "Périodes de support",
        "experimental": "Fonctionnalités expérimentales",
    },
    "zh-cn": {
        "latest": "最新版本",
        "development": "开发中",
        "notes": "发布说明",
        "eol": "支持期限",
        "experimental": "实验性功能列表",
    },
    "ko": {
        "latest": "최신 버전",
        "development": "개발 중",
        "notes": "릴리스 노트",
        "eol": "지원 기간",
        "experimental": "실험적 기능 목록",
    },
}


def begin(name: str) -> str:
    return f".. GENERATED-BEGIN: {name} -- from versions.json via tools/update_roadmap.py"


def end(name: str) -> str:
    return f".. GENERATED-END: {name}"


def render_releases(data: dict, labels: dict) -> list:
    release = data["release"]
    url = RELEASE_URL.format(version=release)
    return [
        f"-  {labels['latest']}: {release} (`{labels['notes']} <{url}>`__)",
        f"-  {labels['development']}: {data['development']}",
    ]


def render_related(data: dict, labels: dict) -> list:
    return [
        f"-  `{labels['eol']} <eol.html>`__",
        f"-  `{labels['experimental']} <{data['release']}/config/experimental-features.html>`__",
    ]


def replace_block(text: str, name: str, body: list, path: pathlib.Path) -> str:
    if text.count(begin(name)) != 1 or text.count(end(name)) != 1:
        raise ConfigError(f"{path}: expected exactly one {name} marker pair")
    head, rest = text.split(begin(name), 1)
    _, tail = rest.split(end(name), 1)
    # The blank lines keep the list from being read as part of the marker comment.
    return head + begin(name) + "\n\n" + "\n".join(body) + "\n\n" + end(name) + tail


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="report what would change and change nothing")
    args = parser.parse_args(argv)

    stale = []
    try:
        data = load_versions(ROOT / "versions.json")
        reviewed = data.get("roadmap_reviewed")
        if not isinstance(reviewed, str):
            raise ConfigError(f"roadmap_reviewed is not a version: {reviewed!r}")
        for lang, labels in LABELS.items():
            path = ROOT / lang / "roadmap.rst"
            before = path.read_text(encoding="utf-8")
            after = replace_block(before, "releases", render_releases(data, labels), path)
            after = replace_block(after, "related", render_related(data, labels), path)
            if after == before:
                continue
            stale.append(lang)
            if not args.check:
                path.write_text(after, encoding="utf-8")
    except (ConfigError, OSError) as exc:
        sys.stderr.write(f"ERROR: {exc}\n")
        return 2

    unreviewed = reviewed != data["release"]
    if unreviewed:
        sys.stderr.write(
            f"[roadmap] reviewed for {reviewed}, but the release is {data['release']}. "
            "Read the direction section of every <lang>/roadmap.rst, edit it if needed, "
            "then set roadmap_reviewed in versions.json.\n")

    if args.check:
        if stale:
            sys.stderr.write("ERROR: out of date with versions.json: " + ", ".join(stale) + "\n")
            sys.stderr.write("       Run: python3 tools/update_roadmap.py\n")
        if stale or unreviewed:
            return 1
        print("[roadmap] every translation matches versions.json and has been reviewed")
        return 0

    print(f"[roadmap] updated {len(stale)} of {len(LABELS)} translations"
          + (": " + ", ".join(stale) if stale else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
