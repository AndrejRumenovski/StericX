"""Local extension of the December Amdahl model. All inputs are hypothetical."""

import argparse
import json
import math


def estimate(
    n, current, candidate, cores, repeats, rate, hours, labor, upkeep, support
):
    if not all(
        math.isfinite(x) and x > 0 for x in [n, current, candidate, cores, repeats]
    ) or not all(
        math.isfinite(x) and x >= 0 for x in [rate, hours, labor, upkeep, support]
    ):
        raise ValueError("require positive workload and times, nonnegative costs")
    # Current and candidate times are elapsed seconds per structure at the
    # declared allocation, including any transport inside the replaced stage.
    base = n * current / 3600
    integration = hours * labor
    ratio = current / candidate
    rows = []
    for fraction in (0.01, 0.10, 0.25, 0.50, 0.90):
        total = base / fraction
        new = total * (1 - fraction + fraction / ratio)
        if not math.isfinite(new) or new <= 0:
            raise ValueError("invalid computed elapsed time")
        saved = (base - n * candidate / 3600) * cores * repeats
        gross = saved * rate
        net = gross - upkeep - support
        rows.append(
            dict(
                fraction=fraction,
                whole_workflow_ratio=total / new,
                baseline_hours=total,
                candidate_hours=new,
                annual_allocated_core_hours_saved=saved,
                annual_gross=gross,
                annual_net_before_integration=net,
                first_year_net=net - integration,
                payback_months=12 * integration / net if net > 0 else None,
                first_year_total_vendor_ceiling=gross - upkeep - integration,
                recurring_total_vendor_ceiling=gross - upkeep,
            )
        )
    return dict(stage_ratio=ratio, integration_cost=integration, scenarios=rows)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name, default in dict(
        n=100000,
        current=0.1,
        candidate=0.01,
        cores=8,
        repeats=100,
        rate=0.10,
        hours=16,
        labor=100.0,
        upkeep=100.0,
        support=200.0,
    ).items():
        p.add_argument("--" + name, type=type(default), default=default)
    inputs = vars(p.parse_args())
    print(
        json.dumps(
            dict(hypothetical=True, inputs=inputs, **estimate(**inputs)),
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    main()
