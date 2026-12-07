---
inclusion: auto
---

# SFOE Repository Governance

All SFOE repositories must follow the standard template at:
https://github.com/SFOE/bfe-dm-005-repo-template-standard

When asked to create or update governance files, apply the rules and templates below.

## Required files in every repo

- `METADATA.yaml`
- `README.md`
- `.pre-commit-config.yaml`
- `LICENSE` (MIT, SFOE/BFE copyright)
- `.gitignore`
- `.github/CODEOWNERS`
- `.github/PULL_REQUEST_TEMPLATE.md`
- `.github/dependabot.yml`

## METADATA.yaml template (schema 1.2)

```yaml
schema_version: "1.2"
repo_owner: "<Person or Team name>"
repo_custodian: "<Person or Team name>"
section: "<UPPERCASE section abbreviation>"
purpose: "<What this code does and what it is used for>"
schedule: ""  # daily, weekly, monthly, quarterly, yearly, on-demand, event-triggered
i14y_url: ""
data_product_class: "simple-data"  # simple-data | descriptive | advanced-analytics
ai_development: "none"  # none | ai-assisted | ai-generated
license: "MIT"
status: "in-development"  # operational | in-development | archived | deprecated
last_reviewed_date: "YYYY-MM-DD"
```

## README.md template

The README must follow this exact structure:

```markdown
# [repo-name]

> 📖 **Before contributing**, read the [Repository Governance Guide](https://github.com/SFOE/bfe-dm-000-documentation/blob/main/en/annexes/DI.04.A2-DM-GIT_repo_governance.md)

![Repo Owner](https://img.shields.io/badge/Repo_Owner-Name-blue)
![Repo Custodian](https://img.shields.io/badge/Repo_Custodian-Name-blue)
![Section](https://img.shields.io/badge/Section-XX-lightgrey)
![Status](https://img.shields.io/badge/Status-in--development-yellow)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Description / Purpose

[What this repo does]

## License & Privacy

This repository is under the [MIT License](./LICENSE) in alignment with Swiss federal open source policy ([Art. 9 LMET](https://www.fedlex.admin.ch/eli/cc/2023/682/fr#art_9), [Em002 series](https://www.bk.admin.ch/bk/fr/home/digitale-transformation-ikt-lenkung/bundesarchitektur/open_source_software/hilfsmittel_oss.html)).

## SFOE-Data Management References

- [SFOE-DM: Digital governance directives](https://intranet.collab.admin.ch/uvek/bfe/de-ch/Organisation/Datenmanagement/Richtlinien-Datenmanagement/Seiten/default.aspx)

## Installation & Setup

[Instructions]

## Usage

[How to run]

## Folder Structure

[Tree of folders]

## Contact

- **Contact:** [section-email@bfe.admin.ch]
```

## Badge rules

- **Private repos**: use personal names in badges
- **Public repos**: use team/section names (never personal names)
- Status colors: operational = brightgreen, in-development = yellow, archived = lightgrey, deprecated = red
- Spaces in badge values: use %20
- Hyphens in status values: use double-dash (in--development)

## .pre-commit-config.yaml

Use these exact versions and hooks:
- `ruff-pre-commit` rev `v0.4.4`: hook `ruff-format` only (no linting)
- `pre-commit-hooks` rev `v4.6.0`: trailing-whitespace, end-of-file-fixer, check-yaml, check-added-large-files (500KB), check-merge-conflict, detect-private-key

## .gitignore must include

- Python: `__pycache__/`, `*.pyc`, `.venv/`, `.pytest_cache/`, `.ruff_cache/`
- Secrets: `.env`, `.env.*`, `*.pem`, `*.key`, `credentials.*`, `secrets.*`, `*.token`
- Data: `data/*`, `!data/.gitkeep`, `output/*`, `!output/.gitkeep`
- IDE: `.vscode/`, `.idea/`, `.DS_Store`, `Thumbs.db`

## .github/CODEOWNERS

Default reviewer is the repo-custodian's GitHub username. Also assign them for METADATA.yaml and LICENSE.

## .github/dependabot.yml

Weekly scanning for pip and github-actions ecosystems.

## ai_development classification

- `none` — no AI tools used
- `ai-assisted` — code completion (Copilot inline suggestions)
- `ai-generated` — agentic AI tools (Kiro, Cursor) that generate substantial code
