#!/usr/bin/env python3
"""Slice a two-colour test print with each preset in presets/ and check the purges.

Usage: python3 tests/slice_test.py [path to the Snapmaker Orca executable]

The default path is the macOS app. On other systems pass the executable; the
stock profiles are looked up in the resources folder next to it.

The Orca command line does not resolve the "inherits" of a user preset, so the test
merges each preset into the stock U1 preset it inherits from, as the Orca app does,
and slices two 20 mm cubes printed by T0 and T1 with the prime tower turned off.
It passes when every tool change after the first layer has a purge block, the
G-code has no prime tower, and the prime tower setting really was off.
"""
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORCA = sys.argv[1] if len(sys.argv) > 1 else "/Applications/Snapmaker Orca.app/Contents/MacOS/Snapmaker_Orca"
def profiles_dir(orca):
    base = os.path.dirname(os.path.realpath(orca))
    for rel in (("..", "Resources"), ("resources",), ("..", "share", "SnapmakerOrca"), ("..", "resources")):
        path = os.path.join(base, *rel, "profiles", "Snapmaker")
        if os.path.isdir(path):
            return os.path.normpath(path)
    sys.exit("Snapmaker profiles not found next to %s" % orca)


PROFILES = profiles_dir(ORCA)
PROCESS = {
    "0.2": "0.12mm Standard @Snapmaker U1 (0.2 nozzle)",
    "0.4": "0.20mm Standard @Snapmaker U1 (0.4 nozzle)",
    "0.6": "0.30mm Standard @Snapmaker U1 (0.6 nozzle)",
    "0.8": "0.40mm Standard @Snapmaker U1 (0.8 nozzle)",
}
USER_KEYS = ("from", "inherits", "is_custom_defined", "name", "printer_settings_id", "version")


def load(kind, name):
    """A stock preset with its "inherits" chain merged in."""
    with open(os.path.join(PROFILES, kind, name + ".json"), encoding="utf-8-sig") as f:
        preset = json.load(f)
    merged = load(kind, preset["inherits"]) if preset.get("inherits") else {}
    merged.update(preset)
    merged.pop("inherits", None)
    return merged


def cube(path, size=20.0, height=10.0):
    v = [(x * size, y * size, z * height) for x in (0, 1) for y in (0, 1) for z in (0, 1)]
    faces = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1),
             (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    with open(path, "w") as f:
        f.write("solid cube\n")
        for face in faces:
            f.write(" facet normal 0 0 0\n  outer loop\n")
            for i in face:
                f.write("   vertex %g %g %g\n" % v[i])
            f.write("  endloop\n endfacet\n")
        f.write("endsolid cube\n")


def check(nozzle, preset_path, work):
    with open(preset_path) as f:
        user = json.load(f)
    machine = load("machine", user["inherits"])
    machine.update({k: v for k, v in user.items() if k not in USER_KEYS})
    process = load("process", PROCESS[nozzle])
    process.update({"enable_prime_tower": "0", "preheat_time": "60"})
    filament = load("filament", "Generic PLA @U1 %s nozzle" % nozzle)

    out = os.path.join(work, nozzle)
    os.makedirs(out)
    files = {}
    for kind, preset in (("machine", machine), ("process", process), ("filament", filament)):
        preset["type"] = kind
        files[kind] = os.path.join(out, kind + ".json")
        with open(files[kind], "w") as f:
            json.dump(preset, f)
    a, b = os.path.join(out, "a.stl"), os.path.join(out, "b.stl")
    cube(a)
    cube(b)
    run = subprocess.run(
        [ORCA, "--datadir", os.path.join(work, "datadir"),
         "--load-settings", files["machine"] + ";" + files["process"],
         "--load-filaments", files["filament"] + ";" + files["filament"],
         "--load-filament-ids", "1,2", "--arrange", "1", "--allow-multicolor-oneplate",
         "--outputdir", out, "--slice", "0", a, b],
        capture_output=True, text=True)
    gcodes = [n for n in os.listdir(out) if n.endswith(".gcode")]
    if run.returncode != 0 or not gcodes:
        errors = [l for l in (run.stdout + run.stderr).splitlines() if "[error]" in l]
        return "slicing failed (exit %d): %s" % (run.returncode, errors[-1:] or "no G-code")
    with open(os.path.join(out, gcodes[0])) as f:
        gcode = f.read()

    changes = len(re.findall(r"^T[0-9]$", gcode, re.M))
    purges = len(re.findall(r"^; NO_TOWER_PURGE T", gcode, re.M))
    ends = len(re.findall(r"^; NO_TOWER_PURGE_END", gcode, re.M))
    problems = []
    if "\n; enable_prime_tower = 0\n" not in gcode:
        problems.append("the prime tower was not off")
    if "; CP TOOLCHANGE" in gcode:
        problems.append("the G-code has a prime tower")
    # The start G-code picks tools up before the first layer: those changes are not purged.
    if purges < changes - 4 or purges == 0 or purges != ends:
        problems.append("%d tool changes but %d purges (%d ends)" % (changes, purges, ends))
    return "; ".join(problems) or "ok: %d tool changes, %d purged" % (changes, purges)


def main():
    work = tempfile.mkdtemp(prefix="u1-no-prime-tower-")
    failed = False
    for name in sorted(os.listdir(os.path.join(ROOT, "presets"))):
        match = re.search(r"\((0\.\d) nozzle\)", name)
        if not name.endswith(".json") or not match or match.group(1) not in PROCESS:
            print("%s: skipped, not a U1 nozzle preset" % name)
            continue
        nozzle = match.group(1)
        result = check(nozzle, os.path.join(ROOT, "presets", name), work)
        failed |= not result.startswith("ok")
        print("%s: %s" % (name, result))
    print("work files:", work)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
