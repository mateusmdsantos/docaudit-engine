# Validation

Local Windows Python 3.13.5 test results and synthetic benchmark evidence are recorded in `benchmarks/`. The first preview passed 15 unittest tests. The 200-case numerical reconciliation benchmark is deliberately synthetic and not representative of general document auditing accuracy. Linux and independent dependency vulnerability validation remain pending.

Run `python -m unittest discover -s tests -v` and `python benchmarks/run.py`.
