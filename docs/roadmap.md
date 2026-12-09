# Twelve-week research roadmap

Proposed research milestones, not measured results or production guarantees. All public cases use original synthetic data. Companion repositories: [BankOps Bench](https://github.com/freyavoiceai/bankops-bench) and [BankOps Compiler](https://github.com/freyavoiceai/bankops-compiler).

| Week | Deliverable |
| --- | --- |
| 1 | Reproduce the starter, find one failure and contribute a regression test. |
| 2 | Define the schema and failure taxonomy, independently review 40 synthetic cases. |
| 3 | Record simple baselines, versions, seeds, costs and full outputs. |
| 4 | Target 100 cases, 10 seeded faults and a scope-to-workflow-to-mock-test demo. |
| 5 | Test one hypothesis per track: source authority, compilation, coverage or feedback judgment. |
| 6 | Target 150 cases and 20 fault families, compare methods at equal budgets. |
| 7 | Run ablations and repeated trials, document failures and uncertainty. |
| 8 | Target 200 cases, review annotation disagreement and policy-change regressions. |
| 9 | Improve prompts or workflows using development feedback only. Preserve the previous version. |
| 10 | Evaluate a frozen version on 50 unseen cases. Never optimize against these labels. |
| 11 | Have another team reproduce results in a clean environment. |
| 12 | Publish a research v0.1, four short experiment reports and an integrated demo. |

Suggested final split: 100 train/development examples, 50 validation and 50 hidden test examples. Keep related paraphrases and policy variants in one split. Starter examples are public development fixtures, not a hidden benchmark. The current benchmark grades static decisions. The current compiler validates manually reviewed JSON. Neither implements an autonomous production banking system.
