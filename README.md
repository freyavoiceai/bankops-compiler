# BankOps Compiler

Compile a reviewed JSON scope into an ordered, declarative workflow for a fictional card delivery service. The compiler carries a source reference into each workflow node, validates the approved tool list, and rejects private lookups unless identity verification precedes them.

## Run the example

Use Python 3.9 or later with its standard library. From the repository root, run the following commands.

```sh
python3 bankops.py examples/card-delivery.scope.json
python3 -m unittest discover -s tests -v
```

The CLI writes JSON to standard output on success. A validation failure produces a diagnostic on standard error and a nonzero exit code.

## Scope contract

The input has a numeric version, a workflow ID, a list of synthetic source decisions, a conflict register, and ordered steps. Each step cites a source ID. IDs use lowercase ASCII letters, numbers, dots, underscores, and hyphens, start with a letter, and have a maximum length of 64 characters. IDs are unique within each list. Every workflow finishes with an explicit end step.

| Step | Compiled behavior |
| --- | --- |
| `say` | Emits a literal prompt and continues to the next step. |
| `verify_identity` | Advances on successful verification. The failure action stops processing. |
| `call` | Names an approved tool. Lookups classified as private require prior verification, and tool failures stop processing. |
| `end` | Terminates the workflow. |

The registry allows the private `card.delivery_status` tool and the public `card.delivery_guidance` tool. An open conflict blocks compilation. A resolved conflict requires a recorded resolution and known source ID. A reviewer is responsible for ensuring the resolution has been incorporated into the steps.

## Prototype boundaries

The input and source decisions in this example are synthetic. Reviewers enter the source decisions, conflicts and steps by hand. The compiler checks their structure and references. Identifying contradictions in source language and judging whether a cited decision actually supports a step require separate review.

The output describes control flow. A future runtime would need to implement the identity provider, bind the verified subject to the lookup, handle the returned status and protect personal data. This prototype makes no network calls and stores no customer information.

[Read the twelve-week research plan](docs/roadmap.md).
