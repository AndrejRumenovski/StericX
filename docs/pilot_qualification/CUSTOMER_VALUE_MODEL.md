# Would the time saved cover adoption?

Use [the calculator](value.py) offline with matched wall times from the customer's own workflow. This extends the [December model](../commercial_readiness/value_model.py) with explicit record volume, stage times, recurring expenses and break-even calculations. No price, customer usage, labor rate or savings has been observed. All monetary inputs use one currency.

~~~sh
python3 value.py --n 100000 --current 0.10 --candidate 0.01 --cores 8 --repeats 100 --rate 0.10 --hours 16 --labor 100 --upkeep 100 --support 200
~~~

N is structures per run including repeated conformers. Current and candidate are replacement-stage elapsed seconds per record at the same allocation and output contract, including relevant transport. Use stage wall time divided by N, never multiply already aggregated CPU time by cores. Repeats means runs/year. Rate means avoidable cost per allocated core-hour. Hours and labor are one-time integration hours and cost/hour. Upkeep is annual internal maintenance, support is annual external charges.

For descriptor fraction f, stage ratio s=current/candidate, D=N×current/3600 hours and baseline T=D/f, Amdahl gives new time T′=T(1−f+f/s). Annual saved allocated core-hours=(D−D/s)×cores×repeats. Multiply by rate for gross G. For different allocations, compare actual charged core-hours before and after instead. CPU utilization, queueing and fixed capacity can prevent a cash saving. Zero marginal rate is valid.

## Hypothetical 10× stage improvement

| Baseline descriptor share | Hours before | Hours after | Whole-workflow ratio |
|---:|---:|---:|---:|
| 1% | 277.778 | 275.278 | 1.009× |
| 10% | 27.778 | 25.278 | 1.099× |
| 25% | 11.111 | 8.611 | 1.290× |
| 50% | 5.556 | 3.056 | 1.818× |
| 90% | 3.086 | 0.586 | 5.263× |

[Base calculation](results/value.json) holds the descriptor workload fixed while varying the surrounding work. Thus every row saves the same 2.5 wall hours/run, 2,000 allocated core-hours/year and 200 gross units. Integration I=1,600. After 100 maintenance and 200 support the annual contribution is −100. First year −1,700, no compute payback. Maximum total annual vendor charges including support are G−upkeep=100 in steady state and G−upkeep−I=−1,500 in year one. A negative ceiling means even a free copy cannot repay migration that year.

[Higher repetition sensitivity](results/value_high_repetition.json) changes only frequency to 1,000/year. Saved allocated time becomes 20,000 hours and G=2,000. Net annual contribution is 1,700, simple payback 12I/net ≈11.29 months and first-year vendor ceiling 300. Only consider feasible schedules and available parallel capacity. Do not annualize a rare job at this frequency.

Use null payback for nonpositive net. Credit avoided engineering work separately only with demonstrated hours, no double counting of compute and developer waiting time. Account for conversion, regression validation, recurring updates and compliance. The historical speed ratios are absent from the assumptions. [Tests](test_value.py) cover payback, slower and unchanged candidates and invalid input.
