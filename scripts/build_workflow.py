#!/usr/bin/env python3
"""Write the Finder Quick Action from bin/unpack-asice.

The installed workflow has to be self-contained: double-click install copies
only the .workflow bundle. The script in bin/ is the source of truth. This
generator embeds it. Do not edit the workflow by hand.
"""

from __future__ import annotations

import argparse
import filecmp
import plistlib
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "bin" / "unpack-asice"
WORKFLOW_NAME = "Unpack ASiC-E.workflow"
MENU_NAME = "Unpack ASiC-E"

# Stable Automator identifiers. Regenerating the bundle must not churn them.
INPUT_UUID = "A1B2C3D4-0000-4000-8000-000000000001"
OUTPUT_UUID = "A1B2C3D4-0000-4000-8000-000000000002"
ACTION_UUID = "A1B2C3D4-0000-4000-8000-000000000003"


def command_string() -> str:
    text = SCRIPT.read_text(encoding="utf-8")
    if text.startswith("#!"):
        text = text.split("\n", 1)[1]
    if not text.endswith("\n"):
        text += "\n"
    return (
        "# Generated from bin/unpack-asice. Do not edit this copy.\n"
        "export ASICE_QUICK_ACTION=1\n"
        + text
    )


def info_plist() -> dict:
    return {
        "NSServices": [
            {
                "NSMenuItem": {"default": MENU_NAME},
                "NSMessage": "runWorkflowAsService",
                "NSRequiredContext": {
                    "NSApplicationIdentifier": "com.apple.finder"
                },
                # .asice has no system UTI, so the service is offered for files
                # in general. The script ignores every other extension.
                "NSSendFileTypes": ["public.item"],
            }
        ]
    }


def document() -> dict:
    return {
        "AMApplicationBuild": "523",
        "AMApplicationVersion": "2.10",
        "AMDocumentVersion": "2",
        "actions": [
            {
                "action": {
                    "AMAccepts": {
                        "Container": "List",
                        "Optional": True,
                        "Types": ["com.apple.cocoa.string"],
                    },
                    "AMActionVersion": "2.0.3",
                    "AMApplication": ["Automator"],
                    "AMParameterProperties": {
                        "COMMAND_STRING": {},
                        "CheckedForUserDefaultShell": {},
                        "inputMethod": {},
                        "shell": {},
                        "source": {},
                    },
                    "AMProvides": {
                        "Container": "List",
                        "Types": ["com.apple.cocoa.string"],
                    },
                    "ActionBundlePath": "/System/Library/Automator/Run Shell Script.action",
                    "ActionName": "Run Shell Script",
                    "ActionParameters": {
                        "COMMAND_STRING": command_string(),
                        "CheckedForUserDefaultShell": True,
                        "inputMethod": 1,
                        "shell": "/bin/bash",
                        "source": "",
                    },
                    "BundleIdentifier": "com.apple.RunShellScript",
                    "CFBundleVersion": "2.0.3",
                    "CanShowSelectedItemsWhenRun": False,
                    "CanShowWhenRun": True,
                    "Category": ["AMCategoryUtilities"],
                    "Class Name": "RunShellScriptAction",
                    "InputUUID": INPUT_UUID,
                    "Keywords": ["Shell"],
                    "OutputUUID": OUTPUT_UUID,
                    "UUID": ACTION_UUID,
                    "UnlocalizedApplications": ["Automator"],
                    "arguments": {},
                    "isViewVisible": 1,
                    "location": "309.5:253.0",
                },
                "isViewVisible": 1,
            }
        ],
        "connectors": {},
        "workflowMetaData": {
            "applicationBundleIDsByPath": {},
            "applicationPaths": [],
            "inputTypeIdentifier": "com.apple.Automator.fileSystemObject",
            "outputTypeIdentifier": "com.apple.Automator.nothing",
            "presentationMode": 15,
            "processesInput": False,
            "serviceApplicationBundleID": "com.apple.finder",
            "serviceApplicationPath": "/System/Library/CoreServices/Finder.app",
            "serviceInputTypeIdentifier": "com.apple.Automator.fileSystemObject",
            "serviceOutputTypeIdentifier": "com.apple.Automator.nothing",
            "serviceProcessesInput": False,
            "systemImageName": "NSActionTemplate",
            "useAutomaticInputType": False,
            "workflowTypeIdentifier": "com.apple.Automator.servicesMenu",
        },
    }


def write_plist(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("wb") as handle:
        plistlib.dump(value, handle, fmt=plistlib.FMT_XML, sort_keys=False)


def write_workflow(root: Path) -> None:
    bundle = root / WORKFLOW_NAME
    contents = bundle / "Contents"
    if bundle.exists():
        shutil.rmtree(bundle)
    write_plist(contents / "Info.plist", info_plist())
    write_plist(contents / "document.wflow", document())


def check() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        generated = Path(tmp)
        write_workflow(generated)
        committed = ROOT / WORKFLOW_NAME
        if not committed.is_dir():
            print(f"missing {committed}", file=sys.stderr)
            return 1
        same = True
        for name in ("Info.plist", "document.wflow"):
            left = committed / "Contents" / name
            right = generated / WORKFLOW_NAME / "Contents" / name
            if not left.is_file() or not filecmp.cmp(left, right, shallow=False):
                print(f"workflow out of date: {name}", file=sys.stderr)
                print("run: python3 scripts/build_workflow.py", file=sys.stderr)
                same = False
        return 0 if same else 1


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 if the committed workflow does not match the script",
    )
    args = parser.parse_args()
    if not SCRIPT.is_file():
        print(f"missing {SCRIPT}", file=sys.stderr)
        return 1
    if args.check:
        return check()
    write_workflow(ROOT)
    print(f"wrote {ROOT / WORKFLOW_NAME}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
