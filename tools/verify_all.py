"""Run offline audit, build, and regression verification for the 宗门更新 adaptation."""

import hashlib
import subprocess
import sys
import time
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEPS = [
    ("audit 宗门更新", ["tools/audit_core_104.py"]),
    ("build 宗门更新", ["tools/build_core_104.py"]),
    ("test 道途 gameplay", ["tools/test_core_104.py", "--source", "src/main/java"]),
    ("check opening read-only", ["src/fixtureTest/check_opening_readonly.py"]),
]


def artifact() -> Path:
    metadata = ROOT / "src/main/resources/META-INF/neoforge.mods.toml"
    version = tomllib.loads(metadata.read_text(encoding="utf-8-sig"))["mods"][0]["version"]
    return ROOT / "build" / "libs" / f"道途-{version}.jar"


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    results = []
    for name, command in STEPS:
        print(f"\n>>> {name}", flush=True)
        start = time.perf_counter()
        result = subprocess.run([sys.executable, "-I", "-X", "utf8", *command], cwd=ROOT)
        elapsed = time.perf_counter() - start
        results.append((name, result.returncode, elapsed))
        if result.returncode:
            break
    print("\nVerification summary", flush=True)
    for name, code, elapsed in results:
        print(f"{name}: exit={code} elapsed={elapsed:.2f}s")
    if results[-1][1] != 0:
        return results[-1][1] if results[-1][1] > 0 else 1
    path = artifact()
    if not path.is_file():
        print(f"Missing artifact: {path}")
        return 1
    print(f"artifact: {path}")
    print(f"SHA-256: {hashlib.sha256(path.read_bytes()).hexdigest().upper()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
