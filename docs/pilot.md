# Independent pilot — synthetic documents only

We welcome independent testing of this alpha. No private documents, personal information, credentials, or employer/client data should be posted. Participation is voluntary; no incentive is offered for positive results, stars, forks, or reviews.

## Reproduce

1. Clone a tagged release and record its tag, operating system, and Python version.
2. Create a virtual environment, then run `python -m pip install -e ".[pdf,yaml]"`.
3. Run `docaudit sample_documents/proposal.txt sample_documents/contract.txt --rules rulepacks/demo.json --out trial.json`.
4. Expected result: exit code 1, 3 failing checks and 2 passing checks. Open `trial.json` locally and compare evidence and coverage. For 0.1.0a3 or later, also try `--version` and `--timeout 30` using a new output name.
5. Optionally create your own synthetic pair, record expected versus observed discrepancies, and describe any false positives, false negatives or missing evidence.

## Report findings via an issue

Use the GitHub Issues tab. Include version, OS and Python version, reproduction command, synthetic inputs or an anonymized reproducible example, expected and observed outcome, and any usability/security concern. Do not attach reports from genuine sensitive documents. Report vulnerabilities privately per SECURITY.md. Negative results are equally valuable; no manufactured usage or reviews.

## What will count as evidence

An independent report with reproducible details is evidence of external testing, not necessarily production use or broad adoption. Maintainers will acknowledge the report, reproduce it where possible, record any fix in a real commit or release, and link the related issue. Anonymous aggregate web metrics may show reach but not verified use.
