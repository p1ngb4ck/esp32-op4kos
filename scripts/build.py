#!/usr/bin/env python3
"""build.py: the P4 max builds on the build server (run by the GitHub workflow on the self-hosted runner).

  python scripts/build.py check            stop when another compile runs on this machine
  python scripts/build.py compile CONFIG   compile config/CONFIG.yaml with this machine's ESPHome
  python scripts/build.py collect          copy firmware + that build's packages of every config into CONFIG/,
                                           write build-info.json, BUILDS.json and the commit message

Environment: ESPHOME (default ~/esphome_venv/bin/esphome), ESPHOME_SOURCE (the ESPHome checkout the builds use,
default ~/esphome-testing), COMMIT_MESSAGE (file the commit message is written to).
"""

from __future__ import annotations

import datetime
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config"
CONFIGS = ["esp32-p4-max-rev0", "esp32-p4-max-rev1", "esp32-p4-max-rev3"]
HOME = Path.home()
ESPHOME = os.environ.get("ESPHOME") or str(HOME / "esphome_venv" / "bin" / "esphome")
SOURCE = Path(os.environ.get("ESPHOME_SOURCE") or HOME / "esphome-testing")
FILES = [
    "build/firmware.factory.bin",
    "build/firmware.ota.bin",
    "build/partition_table/partition-table.bin",
    "component_libs/manifest.json",
    "build/packages/install_order.json",
    "build/packages/packages.tree",
]
PACKAGES = "build/packages"
OK_LINE = "Successfully compiled program"
APP_MAGIC = 0xE9
BUSY = r"pgrep -u \"$(id -un)\" -af '/esphome (.* )?(compile|run|upload)( |$)' | grep -v -- '--only-generate'"


def say(text: str) -> None:
    print(text, flush=True)


def busy() -> str:
    done = subprocess.run(["bash", "-c", BUSY], capture_output=True, text=True)
    return done.stdout.strip()


def cmd_check() -> int:
    running = busy()
    if running:
        say(f"another compile runs on this machine, start the workflow again when it has ended:\n{running}")
        return 3
    say("no other compile runs")
    return 0


def cmd_compile(config: str) -> int:
    say(f"compile {config} with {ESPHOME} (ESPHome checkout {fork()['commit'][:10]})")
    proc = subprocess.Popen([ESPHOME, "compile", f"{config}.yaml"], cwd=CONFIG, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT)
    ok = False
    for raw in proc.stdout:
        line = raw.decode("utf-8", "replace").rstrip("\r\n")
        say(line)
        ok = ok or OK_LINE in line
    proc.wait()
    say(f"{config}: {'compiled' if ok and proc.returncode == 0 else 'COMPILE FAILED'}")
    return 0 if ok and proc.returncode == 0 else 1


def fork() -> dict:
    done = subprocess.run(["git", "-C", str(SOURCE), "log", "-1", "--format=%H%n%cI%n%s"], capture_output=True,
                          text=True)
    lines = done.stdout.splitlines()
    if done.returncode != 0 or len(lines) < 3:
        raise RuntimeError(f"ESPHome checkout {SOURCE} not readable: {done.stderr.strip()}")
    return {"commit": lines[0], "date": lines[1], "subject": lines[2]}


def newest_packages(folder: Path, names: set[str]) -> list[str]:
    files: dict[str, Path] = {}
    for path in sorted(folder.glob("*.ipk"), key=lambda p: p.stat().st_mtime, reverse=True):
        stem = path.name.split("_", 1)[0].replace("-", "_")
        files.setdefault(stem, path)
    return [f"{PACKAGES}/{files[name].name}" for name in sorted(names) if name in files]


def revisions(firmware: Path) -> dict:
    header = firmware.read_bytes()[:24]
    if len(header) < 24 or header[0] != APP_MAGIC:
        raise RuntimeError(f"{firmware}: not an app image")
    low, high = struct.unpack_from("<HH", header, 15)
    return {"min": low, "max": high}


def collect_one(config: str, source: dict) -> dict:
    build = CONFIG / "build" / config
    tree = (build / PACKAGES / "packages.tree").read_text(encoding="utf-8")
    names = {line.split("\t", 1)[0].strip() for line in tree.splitlines() if line.strip()}
    wanted = FILES + newest_packages(build / PACKAGES, names)
    dest = ROOT / config
    if dest.exists():
        shutil.rmtree(dest)
    for rel in wanted:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(build / rel, target)
    info = {
        "config": config,
        "fork": source,
        "chip_revision": revisions(dest / "build/firmware.ota.bin"),
        "packages": sum(1 for rel in wanted if rel.endswith(".ipk")),
        "files": {rel: {"size": (dest / rel).stat().st_size,
                        "sha256": hashlib.sha256((dest / rel).read_bytes()).hexdigest()} for rel in wanted},
    }
    (dest / "build-info.json").write_text(json.dumps(info, indent=1) + "\n", encoding="utf-8", newline="\n")
    return info


def cmd_collect() -> int:
    source = fork()
    summary = {"fork": source, "built": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "builds": {}}
    for config in CONFIGS:
        info = collect_one(config, source)
        summary["builds"][config] = {"chip_revision": info["chip_revision"], "packages": info["packages"]}
        say(f"{config}: {info['packages']} packages, chip revision {info['chip_revision']}")
    (ROOT / "BUILDS.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8", newline="\n")
    message = os.environ.get("COMMIT_MESSAGE") or (
        str(Path(os.environ["RUNNER_TEMP"]) / "commit-message.txt") if os.environ.get("RUNNER_TEMP") else "")
    if message:
        Path(message).write_text(f"max builds of fork {source['commit'][:10]}: {source['subject']}\n",
                                 encoding="utf-8")
    return 0


def main(argv: list[str]) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    try:
        if argv[:1] == ["check"]:
            return cmd_check()
        if argv[:1] == ["compile"] and len(argv) == 2 and argv[1] in CONFIGS:
            return cmd_compile(argv[1])
        if argv[:1] == ["collect"]:
            return cmd_collect()
    except (RuntimeError, OSError) as err:
        say(str(err))
        return 1
    say(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
