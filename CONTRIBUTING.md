# Contributing

Contributions that improve coverage, labeling clarity, branch scheduling, or
cross-agent compatibility are welcome.

## Setup and validation

1. Use Python 3.9 or newer.
2. Edit the skill under `skills/grill-me-plus`.
3. Add or update a case in `evals/cases.json` for behavioral changes.
4. Run:

   ```sh
   python tests/test_skill_contract.py
   python scripts/build_release.py --output dist
   python tests/test_release_archive.py
   ```

5. If available, also run the Agent Skills validator:

   ```sh
   python /path/to/skill-creator/scripts/quick_validate.py skills/grill-me-plus
   ```

Keep changes scoped. Do not add network calls, telemetry, hidden implementation
steps, or harness-specific behavior without a documented need.

Pull requests should explain the failure mode, the protocol change, and the
forward-test evidence. Small, reviewable changes are preferred.
