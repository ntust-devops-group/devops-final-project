# Final Demo Runbook (Dec 15, 2026)

## 1. System & CI/CD Architecture

```mermaid
flowchart LR
    A[Feature Branch Push / PR] --> B[GitHub Actions: ci-verify]
    B --> C[validate_toggles.py]
    B --> D[release_check.py]
    B --> E[unittest Regression Suite]
    C & D & E --> F{1 Reviewer Approval}
    F -->|Approved + Green CI| G[Merge to main]
```

## 2. Pre-Demo Environment Checklist
1. Pull latest `main` branch:
   ```bash
   git checkout main && git pull origin main
   ```
2. Run pre-release verification and regression tests:
   ```bash
   python scripts/release_check.py
   python -m unittest discover -s tests -v
   ```
3. Confirm all tests pass and `release_check.py` exits with code `0`.

## 3. Live Demo Walkthrough (Dec 15)
- **Step 1 (Governance & Protection):** Show `protect-main` branch ruleset requiring 1 review approval and passing `ci-verify` status checks.
- **Step 2 (Safe Toggle Default):** Inspect `config/feature_toggles.json` demonstrating progressive rollout safety (`quick_offer: false`, `instant_search_suggest: false`).
- **Step 3 (Automated Gatekeeping):** Demonstrate how `validate_toggles.py` and `release_check.py` catch invalid types or unsafe production defaults before merge.