# Commons Lang retrieval-only benchmark (new-benchmarks-testing)

**Mode:** retrieval-only; no LLM/provider requests
**Tasks:** five pinned Apache Commons Lang Defects4J bug-localization tasks
**Budget:** 5,000 locally estimated prompt tokens per task/condition
**Conditions:** whole-file, semantic-only, ACOR, four signal ablations, greedy, exact
**Rows:** 45/45 successful; 0 failures
**Provider-reported input tokens:** not applicable; no provider was invoked

## Indexing results

| Task | Java source files | Parsed files | Methods | Call edges | Unparsed files | Index time (s) |
|---|---:|---:|---:|---:|---:|---:|
| 747 | 108 | 103 | 2,242 | 2,212 | 0 | 191.59 |
| 693 | 108 | 103 | 2,235 | 2,201 | 0 | 143.44 |
| 865 | 108 | 103 | 2,221 | 2,181 | 0 | 121.10 |
| 857 | 107 | 102 | 2,211 | 2,166 | 0 | 78.18 |
| 818 | 106 | 101 | 2,151 | 2,127 | 0 | 72.89 |

## Aggregate results

Retrieval metrics are computed from methods retained in the formatted, budgeted context. `Recall@k` and MRR reflect the selected context, not just candidate-pool availability. Token counts are local estimates including the evaluation system/task framing; actual provider usage is null because no model request was made.

| Condition | Success | Context coverage | Recall@1 | Recall@5 | Recall@10 | MRR | Mean estimated tokens | Est. reduction vs whole-file | Mean retrieval ms | Mean total ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| whole_file | 5/5 | 2/5 | 0.20 | 0.40 | 0.40 | 0.2667 | 4,814.6 | 0.0% | 1107.6 | 1111.9 |
| semantic_only | 5/5 | 1/5 | 0.20 | 0.20 | 0.20 | 0.2000 | 4,259.4 | 11.6% | 84.3 | 87.4 |
| acor | 5/5 | 5/5 | 0.60 | 0.80 | 0.80 | 0.6538 | 4,261.8 | 11.5% | 114.6 | 117.5 |
| acor_no_semantic | 5/5 | 4/5 | 0.60 | 0.80 | 0.80 | 0.6500 | 4,293.2 | 10.9% | 135.2 | 138.5 |
| acor_no_symbol | 5/5 | 5/5 | 0.60 | 0.80 | 0.80 | 0.6537 | 4,298.2 | 10.7% | 134.7 | 137.8 |
| acor_no_call_graph | 5/5 | 4/5 | 0.40 | 0.60 | 0.60 | 0.4538 | 4,198.0 | 12.9% | 122.9 | 126.0 |
| acor_no_dependency | 5/5 | 5/5 | 0.60 | 0.80 | 0.80 | 0.6537 | 4,274.6 | 11.2% | 122.5 | 125.6 |
| acor_greedy | 5/5 | 5/5 | 0.60 | 0.80 | 0.80 | 0.6538 | 4,261.8 | 11.5% | 126.7 | 129.7 |
| acor_exact | 5/5 | 3/5 | 0.20 | 0.40 | 0.40 | 0.2537 | 4,173.2 | 13.4% | 210.4 | 213.7 |

## Per-task ACOR localization

| Task | Candidate count | Gold in context | Context rank | Estimated prompt tokens | Retrieval ms |
|---|---:|:---:|---:|---:|---:|
| 747 | 94 | yes | 1 | 4,361 | 116.6 |
| 693 | 98 | yes | 1 | 4,297 | 126.1 |
| 865 | 55 | yes | 1 | 4,565 | 89.6 |
| 857 | 64 | yes | 4 | 4,356 | 90.1 |
| 818 | 161 | yes | 53 | 3,730 | 150.4 |

## Reproduction

Executed using the Python virtual environment (`backend\.venv`):
```powershell
backend\.venv\Scripts\python.exe scripts\evaluate_retrieval.py `
  --tasks new-benchmarks-testing\commons-lang-defects4j.json `
  --retrieval-only `
  --include-ablations `
  --token-budget 5000 `
  --storage-dir "$env:TEMP\codelens-lang-benchmark\state" `
  --indexing-results "$env:TEMP\codelens-lang-benchmark\state\indexing-results.json" `
  --output new-benchmarks-testing\results\commons-lang-final-completion-retrieval-only-5000.json `
  --csv-output new-benchmarks-testing\results\commons-lang-final-completion-retrieval-only-5000.csv
```
