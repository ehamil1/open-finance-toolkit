# Publish your project on GitHub (beginner guide)

This ZIP is an initial working project, not an existing public repository. You are responsible for reviewing it, testing it, and choosing whether to publish it under the included MIT license. Publishing may not satisfy any third-party program's contribution, activity, or reach requirements. Never claim metrics or contributions that don't exist.

## Option A: GitHub in your browser (no Git commands)

1. Extract the ZIP. Open the `Open-Finance-Toolkit` folder and read README.md.
2. Sign in at https://github.com and open https://github.com/new.
3. Create a new **public** repository named `open-finance-toolkit`. Suggested description: "Local-first Python tools for bank reconciliation, sales commissions, CSV/XLSX processing and month-end close."
4. Leave initialization options such as adding a README, gitignore, or license unchecked, because the ZIP already includes these files.
5. On the new repository page, choose the option for uploading existing files (or **Add file → Upload files**).
6. Drag the extracted project's *contents*, not the ZIP itself, into the upload page. Preserve directories such as `open_finance_toolkit/`, `tests/`, `sample_data/`, and `docs/`. Include hidden files/folders `.gitignore` and `.github/` if your file picker permits; Option B reliably includes them.
7. Review the uploaded paths and verify the README.md and LICENSE are at the repository root. Do not upload real employer data or local virtual environments.
8. Enter a meaningful commit message such as "Initial toolkit with accounting automation and tests" and commit.
9. Open the repository's Code tab and confirm it is public. Open Actions to check the test workflow if `.github/workflows/tests.yml` was uploaded. If Actions are disabled, you can enable them in repository settings when appropriate.
10. Copy the repository URL from your address bar. It will look like `https://github.com/YOUR-USERNAME/open-finance-toolkit`.

## Option B: Terminal (recommended for complete folder structure)

Install Git and Python if you don't already have them. Create an empty public repository as in steps 2–4 above. Open Terminal in the extracted project folder (not its parent), then run:

```sh
git init
git add .
git status
git commit -m "Initial toolkit with accounting automation and tests"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/open-finance-toolkit.git
git push -u origin main
```

Replace YOUR-USERNAME with your actual GitHub username. GitHub may prompt for authentication; use its supported browser sign-in or a credential manager. Never paste a token into a chat message or commit one into the repository. If Git asks for your identity, configure your own name and a GitHub-provided noreply email or other email you want associated with commits, then repeat the commit command.

## After publishing

- Run the sample commands and inspect results.
- Make a real improvement you understand, such as adding another edge-case test or clearer accounting documentation; commit it with a descriptive message.
- Invite feedback only from people genuinely interested in the project.
- Report true current reach and activity if applying to an open-source program. If a program requires an established impact or contributions to other public repositories, a new personal repository might not qualify.
- Review the program's official criteria separately before applying.

The repository is intentionally free of fabricated download totals, stars, contributors or dependencies on other users.
