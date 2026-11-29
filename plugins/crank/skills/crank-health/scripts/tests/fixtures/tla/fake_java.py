"""Stand-in for `java` in the model check tests.

Run as `[sys.executable, fake_java.py, *java_argv]`. It answers `-version`,
and for a TLC run replays the recorded output and exit code of the fixture
whose `.tla` bytes equal the model it was handed (the last argument).
"""

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(argv):
    if argv[:1] == ["-version"]:
        print('openjdk version "27"', file=sys.stderr)
        return int(os.environ.get("FAKE_JAVA_VERSION_EXIT", "0"))

    model = Path(argv[-1])
    log = os.environ.get("FAKE_JAVA_LOG")
    if log:
        entry = {
            "argv": argv,
            "dir": sorted(os.listdir(model.parent)),
            "pid": os.getpid(),
        }
        with open(log, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")

    if model.stem == "Slow":
        time.sleep(30)
        return 0

    body = model.read_bytes()
    for fixture in sorted(HERE.glob("*.tla")):
        if fixture.read_bytes() == body:
            sys.stdout.write(fixture.with_suffix(".out").read_text(encoding="utf-8"))
            return int(fixture.with_suffix(".code").read_text(encoding="utf-8"))
    print("no fixture")
    return 255


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
