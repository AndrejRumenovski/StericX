"""Run the sealed numerical observers with the current production dependency pin."""

import json
import shutil
import sys

from requalify import LOCAL, OLD, ROOT, run

sys.path.insert(0, str(OLD))
import recheck_numerical_limits as limits


def main():
    observer = LOCAL / "observer"
    shutil.copytree(
        ROOT / "docs/experimental_validation/observer/src", observer / "src"
    )
    original = (ROOT / "docs/experimental_validation/observer/Cargo.toml").read_text()
    assert original.count("=1.0.151") == 1
    (observer / "Cargo.toml").write_text(original.replace("=1.0.151", "=1.0.157"))
    shutil.copyfile(ROOT / "Cargo.lock", observer / "Cargo.lock")
    if run(
        "aligned_observer",
        [
            "cargo",
            "build",
            "--release",
            "--offline",
            "--manifest-path",
            str(observer / "Cargo.toml"),
            "--bin",
            "regions",
            "--bin",
            "profiles",
            "--bin",
            "geometric",
        ],
    ):
        raise SystemExit(1)
    import tomllib

    def registry(path):
        return [p for p in tomllib.loads(path.read_text())["package"] if "source" in p]

    assert registry(observer / "Cargo.lock") == registry(ROOT / "Cargo.lock")
    limits.BIN = observer / "target/release"
    for name in ("profiles", "regions"):
        cmd = json.loads((OLD / "results" / f"independent_{name}.json").read_text())[
            "command"
        ]
        cmd[3] = str(limits.BIN / name)
        cmd[-1] = str(LOCAL / ("aligned_" + name))
        if run("current_" + name, cmd):
            raise SystemExit(1)
    limits.OUT = LOCAL / "precision_limits"
    limits.DOC = LOCAL
    (LOCAL / "results").mkdir(exist_ok=True)
    limits.main()


if __name__ == "__main__":
    main()
