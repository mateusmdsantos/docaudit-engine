# Validation

Local Windows Python 3.13.5 test results and synthetic benchmark evidence are recorded in `benchmarks/`. The 0.1.0a2 preview passed 15 unittest tests, and [public CI run 5](https://github.com/mateusmdsantos/docaudit-engine/actions/runs/50818910909) passed all four Windows/Linux Python 3.11/3.13 jobs including the dependency audit, after upgrading build tooling. That is not independent security clearance. The 0.1.0a3 candidate passed 20 local unittest tests (1.691 seconds); remote CI verification for this candidate is pending. The 200-case numerical reconciliation benchmark is deliberately synthetic and not representative of general document auditing accuracy.

Run `python -m unittest discover -s tests -v` and `python benchmarks/run.py`.

## 0.1.0a4 candidate

Local Windows Python 3.13.5: 22 tests passed, including YAML rejection, evidence minimization and worker CLI regression. Synthetic benchmark: 200 cases, 100 true positives and 100 true negatives, no false positives/negatives or inconclusive cases for exact numerical comparison only. The occupational example gave two failures and one pass with complete TXT extraction. Local wheel build and installed-wheel smoke test passed. These are maintainer tests, not independent validation. Remote CI, vulnerability audit and publication of this candidate are not yet verified.
