"""Reduce qualification logs to small receipts without bundling research inputs."""

import hashlib
import json
import re

from requalify import BASE, LOCAL, ROOT

OUT = BASE / "results"


def load(path):
    return json.loads((LOCAL / path).read_text())


def save(path, x):
    text = json.dumps(x, indent=2, allow_nan=False).replace(str(ROOT), ".")
    (OUT / path).write_text(text + "\n")


def log(name):
    return (LOCAL / (name + ".log")).read_text()


def main():
    commands = []
    for p in sorted(LOCAL.glob("*.json")):
        value = load(p)
        if isinstance(value, dict) and "log_sha256" in value:
            assert (
                hashlib.sha256(
                    (LOCAL / (value["name"] + ".log")).read_bytes()
                ).hexdigest()
                == value["log_sha256"]
            )
            commands.append(value)
    save("commands.json", commands)
    replay = load("historical_comparison_security/summary.json")
    assert replay["exact"] and replay["total_rows"] == 128021
    save("exact.json", replay)
    for p, name in [
        ("stress/report", "stress"),
        ("native/build", "native"),
        ("precision_limits/summary", "limits"),
        ("aligned_regions/summary", "regions"),
        ("aligned_profiles/summary", "profiles"),
        ("check3/validation", "validation"),
        ("electronic_portable_replay/receipt", "portable"),
        ("mixed1/report", "mixed1"),
        ("mixed4/report", "mixed4"),
    ]:
        save(name + ".json", load(p + ".json"))
    b = load("b1/summary.json")
    v = load("competitor_preflight_v1/measurement/summary.json")
    t = load("competitor_timing_v1/measurement/summary.json")
    gate = t["host_preflight"]
    e = load("electronic_reference_final/report.json")
    save(
        "comparisons.json",
        dict(
            electronic={
                k: e[k]
                for k in (
                    "numerical_comparisons",
                    "electronic_results",
                    "successful",
                    "native_output_sha256",
                )
            },
            maximum_electronic_error=max(row["maximum_error"] for row in e["audit"]),
            preflight_complete=v["complete"],
            preflight=v["runs"],
            timing={
                k: gate[k]
                for k in [
                    "interval_seconds",
                    "busy_core_equivalents",
                    "io_wait_core_equivalents",
                    "quiet",
                ]
            },
            historical_sterimol=dict(
                admission=b["admitted"],
                packages=b["packages"],
                files=b["bindings"],
                misses={
                    r["method"]: [e for e in r["errors"] if not e["passed"]]
                    for r in b["runs"]
                },
            ),
            standalone=[
                json.loads(line)
                for line in (LOCAL / "demo2/refs.jsonl").read_text().splitlines()
            ],
        ),
    )
    for name in ["optional", "research_patched"]:
        save("pip_" + name + ".json", load("pip_" + name + ".json"))
    a = load("advanced/report.json")
    rust = {}
    for name in [
        "final_rust_all_check",
        "minimal_lib",
        "minimal_cli",
        "security_msrv_cli",
        "isolated_miri_parser_counts",
    ]:
        rust[name] = sum(
            int(x) for x in re.findall(r"test result: ok. (\d+) passed", log(name))
        )
    oracle = ROOT / "tests/fixtures/commercial_sphere_oracle.json"
    assert oracle.read_bytes() == (LOCAL / "oracle.json").read_bytes()
    save(
        "checks.json",
        dict(
            rust=rust,
            auxiliary={
                name: [
                    x for x in log(name).splitlines() if x.startswith(("Ran ", "OK"))
                ]
                for name in (
                    "ci_python",
                    "dbstep_tests",
                    "archive_test",
                    "calculator_tests",
                )
            },
            final_memcheck=log("final_memcheck")
            .split("HEAP SUMMARY:")[-1]
            .splitlines(),
            oracle_sha256=hashlib.sha256(oracle.read_bytes()).hexdigest(),
            python={
                n: re.findall(r"\d+ passed in .*", log(n))
                for n in (
                    "security_wheel_validation",
                    "security_research_wheel_validation",
                    "final_wheel",
                )
            },
            wheels={
                name: load(name + "_wheel_validation.json")["sha256"]
                for name in ("pilot_prod", "pilot_research")
            },
            memcheck=log("valgrind").split("HEAP SUMMARY:")[-1].splitlines(),
            rustsec_git=log("refresh").strip(),
            audit={n: json.loads(log("audit_" + n)) for n in ("root", "python")},
            deny={
                n: [
                    json.loads(line)["fields"].get("code", json.loads(line)["fields"])
                    for line in log("cargo_deny_" + n).splitlines()
                ]
                for n in ("root", "python")
            },
            fuzz=log("parser_fuzz_patched").splitlines()[-1],
            ensemble=a["ensemble"],
            interruption={k: v for k, v in a["interruption"].items() if k != "report"},
            profiles={k: v for k, v in a["radius_profile"].items() if k != "result"},
            first_observer_error=log("numerical_observer_build").splitlines()[:10],
            first_limit_output_collision=log("limits").splitlines()[-1],
            first_kit_layout_failure=log("check1").splitlines()[:2],
        ),
    )
    save("final_stress.json", load("final_stress/report.json"))
    print(rust)


if __name__ == "__main__":
    main()
