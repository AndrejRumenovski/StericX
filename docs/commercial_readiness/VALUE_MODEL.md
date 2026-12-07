# Computational value model

StericX can reduce a measured descriptor stage. The value to a customer depends
on the fraction of their pipeline spent in that stage, compatible scientific
definitions, data movement, integration work and actual compute prices. No
customer savings, willingness to pay or guaranteed return have been measured.

For baseline elapsed time `T`, accelerated fraction `f` and matched subtask speed
ratio `s`, Amdahl's law gives:

```text
new elapsed time = T × ((1 − f) + f/s)
whole-workflow speed ratio = 1 / ((1 − f) + f/s)
saved allocated core-hours = (T_hours − new_hours) × allocated cores
compute saving = saved allocated core-hours × supplied price per core-hour
```

This additive model assumes the other stages and allocated core count are
unchanged, without overlap, scheduling penalties or new bottlenecks. Allocated
core-hours model provisioned/billed capacity; actual CPU usage must be measured
separately. Summing wall time across parallel workers is not an actual CPU meter.

## Explicit hypothetical scenarios

The [executable model](value_model.py) writes [16 scenarios](results/value_scenarios.json)
using a one-hour baseline, one allocated core, **0.05 arbitrary currency units per
core-hour**, eight hours of integration work and 100 units per engineering hour.
These are sensitivity assumptions, not supplied customer costs or current cloud
prices. Re-run with an evaluator's own measurements and costs.

| Scenario | Descriptor fraction `f` | Whole-workflow speed at `s=2` | At `s=10` | At `s=110.67` |
|---|---:|---:|---:|---:|
| Descriptor computation dominates | 90% | 1.82× | 5.26× | 9.25× |
| Quantum calculations dominate | 1% | 1.005× | 1.009× | 1.010× |
| Disk I/O dominates | 10% | 1.053× | 1.099× | 1.110× |
| Python transport dominates | 30% | 1.176× | 1.370× | 1.423× |

The 110.67 ratio comes from one retained matched Morfeus finite-grid workflow.
Its appearance in a sensitivity column does not establish that any customer's
stage achieves that ratio. It cannot be applied to quantum solving, certified
integration, all Morfeus features or the entire research pipeline. The model
also includes `s=1`, giving no savings and no finite compute-only break-even.

Even the descriptor-dominated 110.67 scenario saves only about 0.892 allocated
core-hours, or 0.0446 units per baseline one-hour batch at the illustrative
price. An illustrative 800-unit integration cost would require roughly 17,940
such batches to repay from compute savings alone. Support, licensing, validation,
maintenance and opportunity costs are omitted; including them can make adoption
uneconomic. Faster turnaround may have value, but it is not monetized here.

## Measured capacity inputs, kept separate

[INDUSTRIAL_BENCHMARKS.md](INDUSTRIAL_BENCHMARKS.md) reports actual configurations,
medians, dispersion, memory and throughput. The ordinary-host native synthetic
batch processed one million repetitions of one four-atom assembly in 19.38 s
with one thread and 5.70 s with six. These are different parallel configurations,
not a matched competitor ratio or one million distinct molecules. Six provisioned
cores for 5.70 s are about 0.0095 allocated core-hours; one for 19.38 s is about
0.00538. Lower latency need not mean lower allocated-compute cost.

The original 100,000-record Python/JSONL workflow used five distinct synthetic
coordinate strings (4–128 atoms), one thread, 128-record chunks and complete
feature output. Median wall time was 33.30 s with about 32.6 MiB process peak RSS.
The final bounded-buffer result and its exact-output checks are reported alongside
that baseline in the benchmark document. These memory figures describe observed
workloads, not universal per-molecule sizing. Large single records, certified
cell budgets, thread count and result size can raise memory needs.

For planning a *similar measured* workload, `records / measured throughput` is
a first estimate of elapsed descriptor-stage time. Validate at the intended scale;
do not extrapolate finite-grid timings to certified calculations or text-parser
timings to full external quantum jobs. Include parsing, atom mapping, disk I/O,
Python transport, serialization and failure handling when these are part of the
current customer workflow.

## Reproduction and evaluation inputs

```sh
python3 docs/commercial_readiness/value_model.py new_value_scenarios.json --baseline-hours 1 --allocated-cores 1 --cost-per-core-hour 0.05 --integration-hours 8 --engineering-hourly-cost 100
```

Before using the result commercially, supply the measured baseline stage fraction,
scientifically matched ratio, actual CPU/billing model, observed peak memory,
error rate, integration estimate and ownership/licensing clearance. A small
descriptor fraction or modest workload can make the existing implementation the
better economic choice. This model provides a calculation, not a sales claim.
