#!/usr/bin/env python3
"""Behaviour tests for bin/unpack-asice. Run via tests/run.sh."""

from __future__ import annotations

import hashlib
import os
import plistlib
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNPACK = ROOT / "bin" / "unpack-asice"
WORKFLOW = ROOT / "Unpack ASiC-E.workflow"


def run(args, cwd, env=None):
    merged = os.environ.copy()
    merged.pop("ASICE_QUICK_ACTION", None)
    if env:
        merged.update(env)
    return subprocess.run(
        [str(UNPACK), *args],
        cwd=cwd,
        env=merged,
        text=True,
        capture_output=True,
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_asice(path: Path, members: list[tuple[str, bytes]], stored_mimetype: bytes | None = None) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        if stored_mimetype is not None:
            info = zipfile.ZipInfo("mimetype")
            info.compress_type = zipfile.ZIP_STORED
            archive.writestr(info, stored_mimetype)
        for name, data in members:
            archive.writestr(name, data)


def write_symlink_asice(path: Path) -> None:
    with zipfile.ZipFile(path, "w") as archive:
        info = zipfile.ZipInfo("link")
        info.create_system = 3
        info.external_attr = (0o120777 << 16)
        archive.writestr(info, "/etc/passwd")
        archive.writestr("ok.txt", b"ok")


def nfc_names(directory: Path) -> set[str]:
    return {unicodedata.normalize("NFC", path.name) for path in directory.iterdir()}


def fail(message: str) -> None:
    print(f"FAIL {message}", file=sys.stderr)
    raise SystemExit(1)


def expect(condition: bool, message: str) -> None:
    if not condition:
        fail(message)


def test_help() -> None:
    result = run(["--help"], ROOT)
    expect(result.returncode == 0, f"help exit {result.returncode}")
    expect("Usage:" in result.stdout, "help text missing")


def test_happy_path_and_collision() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "my decision.asice"
        mime = b"application/vnd.etsi.asic-e+zip"
        write_asice(
            source,
            [
                ("decision.pdf", b"%PDF-1.4\n"),
                ("META-INF/signatures001.xml", b"<XAdESSignatures/>"),
                ("META-INF/ASiCManifest001.xml", b"<ASiCManifest/>"),
                ("príloha.txt", "diacritics".encode()),
            ],
            stored_mimetype=mime,
        )
        before = sha256(source)
        result = run(["--no-open", str(source)], root)
        expect(result.returncode == 0, f"happy exit {result.returncode}: {result.stderr}")
        expect(sha256(source) == before, "original container was modified")
        dest = root / "my decision"
        expect(dest.is_dir(), "destination folder missing")
        expect((dest / "mimetype").read_bytes() == mime, "mimetype bytes changed")
        expect((dest / "decision.pdf").read_bytes() == b"%PDF-1.4\n", "pdf bytes changed")
        expect((dest / "META-INF" / "signatures001.xml").is_file(), "signature file missing")
        expect("príloha.txt" in nfc_names(dest), f"unicode name missing: {list(dest.iterdir())}")
        expect(not (dest / ".asice-unpack-incomplete").exists(), "incomplete marker left behind")

        again = run(["--no-open", str(source)], root)
        expect(again.returncode == 0, f"collision exit {again.returncode}: {again.stderr}")
        expect((root / "my decision-1").is_dir(), "collision suffix folder missing")
        expect((dest / "decision.pdf").read_bytes() == b"%PDF-1.4\n", "first folder was overwritten")


def test_case_and_ignored_extension() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "FILE.ASICE"
        write_asice(source, [("note.txt", b"note")], stored_mimetype=b"application/vnd.etsi.asic-e+zip")
        result = run(["--no-open", str(source)], root)
        expect(result.returncode == 0, f"uppercase exit {result.returncode}: {result.stderr}")
        expect((root / "FILE").is_dir(), "uppercase extension was not accepted")

        other = root / "notes.txt"
        other.write_text("nope")
        ignored = run(["--no-open", str(other)], root)
        expect(ignored.returncode == 2, f"ignored exit {ignored.returncode}")
        expect(not (root / "notes").exists(), "non-container was unpacked")


def test_corrupt_leaves_nothing() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "broken.asice"
        source.write_bytes(b"this is not a zip")
        result = run(["--no-open", str(source)], root)
        expect(result.returncode == 1, f"corrupt exit {result.returncode}: {result.stderr}")
        expect(not (root / "broken").exists(), "failed extract left a folder")
        expect("Could not read archive" in result.stderr, result.stderr)


def test_zip_slip_refused() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "slip.asice"
        write_asice(source, [("../evil.txt", b"pwned"), ("ok.txt", b"ok")])
        parent = root.parent
        before = {path.name for path in parent.iterdir()}
        result = run(["--no-open", str(source)], root)
        expect(result.returncode == 1, f"zip-slip exit {result.returncode}: {result.stderr}")
        expect(not (root / "slip").exists(), "zip-slip left a folder")
        expect(not (root / "evil.txt").exists(), "zip-slip wrote evil.txt beside the archive")
        expect("evil.txt" not in {path.name for path in parent.iterdir()} - before, "zip-slip escaped the temp dir")
        expect("Refusing unsafe path" in result.stderr, result.stderr)


def test_absolute_and_symlink_refused() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        absolute = root / "absolute.asice"
        write_asice(absolute, [("/tmp/asice-abs-evil.txt", b"abs")])
        result = run(["--no-open", str(absolute)], root)
        expect(result.returncode == 1, f"absolute exit {result.returncode}: {result.stderr}")
        expect(not Path("/tmp/asice-abs-evil.txt").exists(), "absolute entry was written")
        expect(not (root / "absolute").exists(), "absolute archive left a folder")

        linked = root / "linked.asice"
        write_symlink_asice(linked)
        result = run(["--no-open", str(linked)], root)
        expect(result.returncode == 1, f"symlink exit {result.returncode}: {result.stderr}")
        expect(not (root / "linked").exists(), "symlink archive left a folder")
        expect("symbolic link" in result.stderr.lower() or "unsafe path" in result.stderr.lower(), result.stderr)


def test_limits() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "big.asice"
        write_asice(source, [("a.txt", b"hello"), ("b.txt", b"world")])
        too_small = run(
            ["--no-open", str(source)],
            root,
            env={"ASICE_MAX_UNCOMPRESSED_BYTES": "1"},
        )
        expect(too_small.returncode == 1, f"size cap exit {too_small.returncode}: {too_small.stderr}")
        expect(not (root / "big").exists(), "over-limit extract left a folder")
        too_many = run(
            ["--no-open", str(source)],
            root,
            env={"ASICE_MAX_ENTRIES": "1"},
        )
        expect(too_many.returncode == 1, f"entry cap exit {too_many.returncode}: {too_many.stderr}")
        expect("Too many entries" in too_many.stderr, too_many.stderr)


def test_embedded_workflow_matches_and_runs() -> None:
    document = WORKFLOW / "Contents" / "document.wflow"
    info = WORKFLOW / "Contents" / "Info.plist"
    expect(document.is_file(), "workflow document missing")
    with document.open("rb") as handle:
        parsed = plistlib.load(handle)
    command = parsed["actions"][0]["action"]["ActionParameters"]["COMMAND_STRING"]
    expect("export ASICE_QUICK_ACTION=1" in command, "Quick Action flag not embedded")
    expect("inspect_archive" in command, "script body not embedded")
    with info.open("rb") as handle:
        menu = plistlib.load(handle)["NSServices"][0]["NSMenuItem"]["default"]
    expect(menu == "Unpack ASiC-E", f"menu name is {menu!r}")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "embedded.asice"
        write_asice(source, [("inside.txt", b"yes")], stored_mimetype=b"application/vnd.etsi.asic-e+zip")
        # --no-open is parsed by the embedded script. The Quick Action flag must
        # not pop a dialog on the success path.
        result = subprocess.run(
            ["/bin/bash", "-c", command, "unpack-asice", "--no-open", str(source)],
            cwd=root,
            text=True,
            capture_output=True,
        )
        expect(result.returncode == 0, f"embedded exit {result.returncode}: {result.stderr}")
        expect((root / "embedded" / "inside.txt").read_bytes() == b"yes", "embedded extract failed")


def main() -> int:
    test_help()
    test_happy_path_and_collision()
    test_case_and_ignored_extension()
    test_corrupt_leaves_nothing()
    test_zip_slip_refused()
    test_absolute_and_symlink_refused()
    test_limits()
    test_embedded_workflow_matches_and_runs()
    print("ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
