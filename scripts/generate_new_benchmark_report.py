#!/usr/bin/env python3
"""Generate conditions CSV and Markdown report for new-benchmarks-testing."""
from __future__ import annotations

import csv
import json
from pathlib import Path


def main() -> None:
    results_dir = Path("new-benchmarks-testing/results")
    json_path = results_dir / "commons-lang-final-completion-retrieval-only-5000.json"
    data = json.loads(json_path.read_text(encoding="utf-8"))
    summary = data["summary"]
    indexing = data.get("indexing", {}).get("repositories", [])
    results = data.get("results", [])

    # 1. Condition CSV
    cond_rows = []
    for cond, s in summary.items():
        m = s["metrics"]
        hit_count = round(m["bug_localization_retrieval_hit"] * s["tasks"])
        cond_rows.append({
            "condition": cond,
            "tasks": s["tasks"],
            "successful_runs": s["successful_runs"],
            "mean_estimated_input_tokens": round(s["mean_estimated_input_tokens"], 1),
            "est_token_reduction_vs_whole_file": round(s["mean_estimated_token_reduction_vs_whole_file"] * 100, 1),
            "mean_retrieval_latency_ms": round(s["mean_retrieval_latency_ms"], 1),
            "mean_total_latency_ms": round(s["mean_total_latency_ms"], 1),
            "context_coverage": f"{hit_count}/{s['tasks']}",
            "recall_at_1": round(m["bug_localization_retrieval_recall_at_1"], 4),
            "recall_at_5": round(m["bug_localization_retrieval_recall_at_5"], 4),
            "recall_at_10": round(m["bug_localization_retrieval_recall_at_10"], 4),
            "mrr": round(m["bug_localization_retrieval_mrr"], 4),
        })

    cond_csv_path = results_dir / "commons-lang-final-conditions.csv"
    with cond_csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(cond_rows[0].keys()))
        writer.writeheader()
        writer.writerows(cond_rows)

    # 2. Extract per-task ACOR localization
    acor_task_rows = []
    for r in results:
        if r.get("condition") == "acor":
            task_id = r.get("task_id", "").split("-")[-1]  # LANG-747 etc.
            cands = r.get("candidate_count", len(r.get("scored_candidates", [])))
            gold_ids = r.get("gold_method_ids", [])
            retrieved = r.get("retrieved_method_ids", [])
            gold = gold_ids[0] if gold_ids else None
            ctx_rank = (retrieved.index(gold) + 1) if (gold and gold in retrieved) else "outside"
            tokens = r.get("estimated_input_tokens")
            ret_ms = round(r.get("retrieval_latency_ms", 0), 1)
            acor_task_rows.append({
                "task": task_id,
                "candidates": cands,
                "gold_covered": "yes" if (gold and gold in retrieved) else "no",
                "ctx_rank": ctx_rank,
                "tokens": f"{tokens:,}" if tokens else "n/a",
                "ret_ms": ret_ms,
            })

    # 3. Generate Markdown
    md_lines = [
        "# Commons Lang retrieval-only benchmark (new-benchmarks-testing)",
        "",
        "**Mode:** retrieval-only; no LLM/provider requests",
        "**Tasks:** five pinned Apache Commons Lang Defects4J bug-localization tasks",
        "**Budget:** 5,000 locally estimated prompt tokens per task/condition",
        "**Conditions:** whole-file, semantic-only, ACOR, four signal ablations, greedy, exact",
        "**Rows:** 45/45 successful; 0 failures",
        "**Provider-reported input tokens:** not applicable; no provider was invoked",
        "",
        "## Indexing results",
        "",
        "| Task | Java source files | Parsed files | Methods | Call edges | Unparsed files | Index time (s) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]

    for repo in indexing:
        task_label = repo.get("task_id", "").split("-")[-1]
        md_lines.append(
            f"| {task_label} | {repo.get('java_source_files', 0)} | {repo.get('num_files', 0)} | "
            f"{repo.get('num_methods', 0):,} | {repo.get('num_call_edges', 0):,} | "
            f"{len(repo.get('unparsed_files', []))} | {repo.get('index_time_seconds', 0):.2f} |"
        )

    md_lines.extend([
        "",
        "## Aggregate results",
        "",
        "Retrieval metrics are computed from methods retained in the formatted, budgeted context. "
        "`Recall@k` and MRR reflect the selected context, not just candidate-pool availability. "
        "Token counts are local estimates including the evaluation system/task framing; actual provider usage is null "
        "because no model request was made.",
        "",
        "| Condition | Success | Context coverage | Recall@1 | Recall@5 | Recall@10 | MRR | Mean estimated tokens | Est. reduction vs whole-file | Mean retrieval ms | Mean total ms |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ])

    for row in cond_rows:
        md_lines.append(
            f"| {row['condition']} | {row['successful_runs']}/{row['tasks']} | {row['context_coverage']} | "
            f"{row['recall_at_1']:.2f} | {row['recall_at_5']:.2f} | {row['recall_at_10']:.2f} | {row['mrr']:.4f} | "
            f"{row['mean_estimated_input_tokens']:,} | {row['est_token_reduction_vs_whole_file']:.1f}% | "
            f"{row['mean_retrieval_latency_ms']:.1f} | {row['mean_total_latency_ms']:.1f} |"
        )

    md_lines.extend([
        "",
        "## Per-task ACOR localization",
        "",
        "| Task | Candidate count | Gold in context | Context rank | Estimated prompt tokens | Retrieval ms |",
        "|---|---:|:---:|---:|---:|---:|",
    ])

    for row in acor_task_rows:
        md_lines.append(
            f"| {row['task']} | {row['candidates']} | {row['gold_covered']} | {row['ctx_rank']} | {row['tokens']} | {row['ret_ms']} |"
        )

    md_lines.extend([
        "",
        "## Reproduction",
        "",
        "Executed using the Python virtual environment (`backend\\.venv`):",
        "```powershell",
        "backend\\.venv\\Scripts\\python.exe scripts\\evaluate_retrieval.py `",
        "  --tasks new-benchmarks-testing\\commons-lang-defects4j.json `",
        "  --retrieval-only `",
        "  --include-ablations `",
        "  --token-budget 5000 `",
        "  --storage-dir \"$env:TEMP\\codelens-lang-benchmark\\state\" `",
        "  --indexing-results \"$env:TEMP\\codelens-lang-benchmark\\state\\indexing-results.json\" `",
        "  --output new-benchmarks-testing\\results\\commons-lang-final-completion-retrieval-only-5000.json `",
        "  --csv-output new-benchmarks-testing\\results\\commons-lang-final-completion-retrieval-only-5000.csv",
        "```",
    ])

    md_path = results_dir / "commons-lang-final-completion-retrieval-only-5000.md"
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print("Generated markdown report:", md_path)
    print("Generated conditions CSV:", cond_csv_path)


if __name__ == "__main__":
    main()
