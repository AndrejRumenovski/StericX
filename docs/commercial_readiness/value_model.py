"""Transparent hypothetical workflow value; no customer ROI or price forecast."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--baseline-hours", type=float, default=1.0)
    parser.add_argument("--allocated-cores", type=int, default=1)
    parser.add_argument("--cost-per-core-hour", type=float, default=0.05)
    parser.add_argument("--integration-hours", type=float, default=8.0)
    parser.add_argument("--engineering-hourly-cost", type=float, default=100.0)
    args = parser.parse_args()
    if (
        min(args.baseline_hours, args.allocated_cores) <= 0
        or min(
            args.cost_per_core_hour,
            args.integration_hours,
            args.engineering_hourly_cost,
        )
        < 0
    ):
        parser.error(
            "positive workload size and nonnegative hypothetical costs required"
        )
    scenarios = []
    for label, fraction in [
        ("descriptor_dominated", 0.90),
        ("quantum_chemistry_dominated", 0.01),
        ("disk_io_dominated", 0.10),
        ("python_transport_dominated", 0.30),
    ]:
        for speed in [1.0, 2.0, 10.0, 110.67]:
            new_hours = args.baseline_hours * (1 - fraction + fraction / speed)
            saving = args.baseline_hours - new_hours
            money = saving * args.allocated_cores * args.cost_per_core_hour
            integration = args.integration_hours * args.engineering_hourly_cost
            scenarios.append(
                dict(
                    label=label,
                    accelerated_fraction=fraction,
                    subtask_speed_ratio=speed,
                    new_wall_hours=new_hours,
                    workflow_speed_ratio=args.baseline_hours / new_hours,
                    saved_allocated_core_hours=saving * args.allocated_cores,
                    hypothetical_compute_saving=money,
                    hypothetical_integration_cost=integration,
                    compute_only_break_even_batches=integration / money
                    if money
                    else None,
                )
            )
    report = dict(
        assumptions={k: v for k, v in vars(args).items() if k != "output"},
        currency="Arbitrary consistent currency units; no market-rate lookup",
        formula="T_new = T_old * (1 - f + f/s)",
        historical_speed_scope=(
            "110.67 is the retained matched Morfeus finite-grid "
            "workflow ratio, not a portable customer speed assumption"
        ),
        limitations=(
            "Same scientific work, unchanged other stages and allocated cores; "
            "no overlap, scaling penalty, licensing/support or migration risk priced"
        ),
        scenarios=scenarios,
    )
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({"scenarios": len(scenarios), "hypothetical": True}))


if __name__ == "__main__":
    main()
