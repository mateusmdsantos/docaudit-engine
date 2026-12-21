# Validation

Local Windows Python 3.13.5 test results and synthetic benchmark evidence are recorded in `benchmarks/`. The 0.1.0a2 preview passed 15 unittest tests, and [public CI run 5](https://github.com/mateusmdsantos/docaudit-engine/actions/runs/50818910909) passed all four Windows/Linux Python 3.11/3.13 jobs including the dependency audit, after upgrading build tooling. That is not independent security clearance. The 0.1.0a3 candidate passed 20 local unittest tests (1.691 seconds); remote CI verification for this candidate is pending. The 200-case numerical reconciliation benchmark is deliberately synthetic and not representative of general document auditing accuracy.

Run `python -m unittest discover -s tests -v` and `python benchmarks/run.py`.
