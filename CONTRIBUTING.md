# Contributing to Open Finance Toolkit

Thank you for considering a contribution. The project welcomes practical accounting automation, reliable test cases, and clearer documentation.

## Workflow

1. If a public repository has been published, fork it and clone your fork; otherwise work in your local copy.
2. Create a descriptive branch, e.g. `fix/reconcile-blank-reference`.
3. Set up Python as described in the README.
4. Keep changes small, readable and independently testable. Use Python's Decimal for currency; specify rounding and sign assumptions.
5. Add a unit test for changed behavior and update the README if a command or data schema changes.
6. Run `python -m unittest discover -s tests -v`.
7. Commit with a descriptive message. Push your branch and open a pull request explaining the change, its motivation, and test results.

## Data security

Use made-up records only. Do not commit real financial data, employer workbooks, customer/vendor details, secrets, authentication tokens, or screenshots containing private information. Report security concerns privately to the repository maintainer rather than posting credentials or sensitive data in an issue. The maintainer should set a private reporting channel after publication.

## Review checklist

- [ ] Tests pass locally.
- [ ] New inputs and outputs have documented schemas.
- [ ] Money rounding is explicit and monetary calculations avoid binary floats.
- [ ] Invalid input fails clearly and duplicate transactions are handled deliberately.
- [ ] Sample data is synthetic.
- [ ] Changes are covered by the MIT license.

Treat other contributors respectfully. Do not invent usage metrics, stars, downloads, issues, or contributions.
