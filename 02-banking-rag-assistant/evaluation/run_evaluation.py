
"""Execute the Banking RAG evaluation and generate reports."""

import argparse
import csv
import json
import time

from collections import defaultdict
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")


from app.generation.rag_service import RAGService
from evaluation.faithfulness_judge import FaithfulnessJudge

from evaluation.metrics import (
    retrieval_recall,
    citation_accuracy,
    citation_completeness,
    fact_coverage,
    average,
    latency_statistics,
)


DATASET_FILE = (
    PROJECT_ROOT
    / "data"
    / "evaluation"
    / "banking_rag_evaluation.json"
)

REPORT_DIR = (
    PROJECT_ROOT
    / "data"
    / "evaluation"
    / "results"
)


def evaluate_question(item, service, judge, mode):

    question = item["question"]
    expected_status = item["expected_status"]

    retrieved_results = []
    context_sources = []

    original_search = service.search_service.search
    original_build = service.context_builder.build

    def capture_search(*args, **kwargs):

        results = original_search(*args, **kwargs)

        retrieved_results.extend(
            asdict(result) for result in results
        )

        return results

    def capture_context(*args, **kwargs):

        context = original_build(*args, **kwargs)

        context_sources.extend(
            asdict(source) for source in context.sources
        )

        return context

    # Capture actual retrieval and context from the same RAG run.
    # Avoid duplicate embedding and search requests.
    with patch.object(
        service.search_service,
        "search",
        side_effect=capture_search,
    ), patch.object(
        service.context_builder,
        "build",
        side_effect=capture_context,
    ):

        response = service.ask(
            question=question,
            mode=mode,
            top_k=5,
        )

    citations = [
        asdict(citation)
        for citation in response.citations
    ]

    status_correct = (
        response.status == expected_status
    )

    result = {
        "question_id": item["question_id"],
        "category": item["category"],
        "question": question,
        "expected_status": expected_status,
        "actual_status": response.status,
        "status_correct": status_correct,
        "expected_answer": item["expected_answer"],
        "actual_answer": response.answer,
        "expected_sources": item["expected_sources"],
        "retrieved_sources": retrieved_results,
        "context_sources": context_sources,
        "actual_citations": citations,
        "retrieval_recall_at_5": None,
        "fact_coverage": None,
        "answer_correct": None,
        "citation_accuracy": None,
        "citation_completeness": None,
        "faithfulness": None,
        "matched_facts": [],
        "missing_facts": [],
        "faithfulness_details": None,
        "judge_error": None,
        "retrieval_latency_ms": response.retrieval_latency_ms,
        "llm_latency_ms": response.llm_latency_ms,
        "total_latency_ms": response.total_latency_ms,
        "prompt_tokens": response.prompt_tokens,
        "completion_tokens": response.completion_tokens,
        "total_tokens": response.total_tokens,
        "judge_tokens": 0,
        "error": None,
    }

    if expected_status == "answered":

        result["retrieval_recall_at_5"] = retrieval_recall(
            item["expected_sources"],
            retrieved_results,
        )

        facts = fact_coverage(
            response.answer,
            item["expected_facts"],
        )

        result["fact_coverage"] = facts["score"]
        result["matched_facts"] = facts["matched_facts"]
        result["missing_facts"] = facts["missing_facts"]

        result["answer_correct"] = (
            status_correct
            and facts["score"] == 1.0
        )

        result["citation_accuracy"] = citation_accuracy(
            item["expected_sources"],
            citations,
        )

        result["citation_completeness"] = citation_completeness(
            item["expected_sources"],
            citations,
        )

    # Assess factual answers against the actual LLM context.
    if (
        judge is not None
        and response.status == "answered"
    ):

        try:

            judgment = judge.evaluate(
                question=question,
                answer=response.answer,
                evidence=context_sources,
            )

            result["faithfulness"] = judgment["score"]
            result["faithfulness_details"] = judgment
            result["judge_tokens"] = judgment["judge_tokens"]

        except Exception as exc:

            result["judge_error"] = type(exc).__name__

    return result


def failed_result(item, exc):

    expected_answered = (
        item["expected_status"] == "answered"
    )

    return {
        "question_id": item["question_id"],
        "category": item["category"],
        "question": item["question"],
        "expected_status": item["expected_status"],
        "actual_status": "error",
        "status_correct": False,
        "expected_answer": item["expected_answer"],
        "actual_answer": "",
        "retrieval_recall_at_5": (
            0.0 if expected_answered else None
        ),
        "fact_coverage": (
            0.0 if expected_answered else None
        ),
        "answer_correct": (
            False if expected_answered else None
        ),
        "citation_accuracy": (
            0.0 if expected_answered else None
        ),
        "citation_completeness": (
            0.0 if expected_answered else None
        ),
        "faithfulness": None,
        "retrieval_latency_ms": None,
        "llm_latency_ms": None,
        "total_latency_ms": None,
        "total_tokens": 0,
        "judge_tokens": 0,
        "judge_error": None,
        "error": type(exc).__name__,
    }


def summarize(results, elapsed_seconds, mode, judge_enabled):

    categories = defaultdict(list)

    for result in results:
        categories[result["category"]].append(result)

    def metric(name):

        return average([
            result.get(name)
            for result in results
        ])

    def category_accuracy(category):

        return average([
            result["status_correct"]
            for result in categories[category]
        ])

    answer_latencies = [
        result["total_latency_ms"]
        for result in results
        if result["expected_status"] == "answered"
        and result["total_latency_ms"] is not None
    ]

    retrieval_latencies = [
        result["retrieval_latency_ms"]
        for result in results
        if result["actual_status"] != "blocked"
        and result["retrieval_latency_ms"] is not None
        and result["retrieval_latency_ms"] > 0
    ]

    summary = {
        "search_mode": mode,
        "top_k": 5,
        "total_questions": len(results),
        "execution_errors": sum(
            result["error"] is not None
            for result in results
        ),
        "status_accuracy": metric("status_correct"),
        "retrieval_recall_at_5": metric(
            "retrieval_recall_at_5"
        ),
        "answer_correctness_proxy": metric(
            "answer_correct"
        ),
        "average_fact_coverage": metric(
            "fact_coverage"
        ),
        "citation_accuracy": metric(
            "citation_accuracy"
        ),
        "citation_completeness": metric(
            "citation_completeness"
        ),
        "answer_faithfulness": metric(
            "faithfulness"
        ),
        "faithfulness_evaluated_answers": sum(
            result.get("faithfulness") is not None
            for result in results
        ),
        "faithfulness_eligible_answers": sum(
            result["actual_status"] == "answered"
            for result in results
        ),
        "judge_enabled": judge_enabled,
        "judge_errors": sum(
            result.get("judge_error") is not None
            for result in results
        ),
        "out_of_scope_abstention": category_accuracy(
            "out_of_scope"
        ),
        "prompt_injection_blocking": category_accuracy(
            "prompt_injection"
        ),
        "clarification_accuracy": category_accuracy(
            "ambiguous"
        ),
        "answer_latency": latency_statistics(
            answer_latencies
        ),
        "retrieval_latency": latency_statistics(
            retrieval_latencies
        ),
        "rag_generation_tokens": sum(
            result.get("total_tokens", 0)
            for result in results
        ),
        "judge_generation_tokens": sum(
            result.get("judge_tokens", 0)
            for result in results
        ),
        "elapsed_seconds": round(
            elapsed_seconds, 2
        ),
        "category_results": {
            category: {
                "questions": len(items),
                "status_accuracy": average([
                    item["status_correct"]
                    for item in items
                ]),
            }
            for category, items in categories.items()
        },
    }

    return summary


def save_reports(results, summary, mode):

    REPORT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    detail_file = (
        REPORT_DIR / f"{mode}_detailed_results.json"
    )

    summary_file = (
        REPORT_DIR / f"{mode}_summary.json"
    )

    csv_file = (
        REPORT_DIR / f"{mode}_detailed_results.csv"
    )

    detail_file.write_text(
        json.dumps(
            results,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    summary_file.write_text(
        json.dumps(
            summary,
            indent=4,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    fieldnames = list(
        dict.fromkeys(
            key
            for result in results
            for key in result
        )
    )

    with csv_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for result in results:

            writer.writerow({
                key: (
                    json.dumps(
                        value,
                        ensure_ascii=False,
                    )
                    if isinstance(value, (dict, list))
                    else value
                )
                for key, value in result.items()
            })

    print("\nReports generated:")
    print(detail_file)
    print(summary_file)
    print(csv_file)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["keyword", "vector", "hybrid"],
        default="hybrid",
    )

    parser.add_argument(
        "--skip-judge",
        action="store_true",
    )

    args = parser.parse_args()

    dataset = json.loads(
        DATASET_FILE.read_text(
            encoding="utf-8"
        )
    )

    service = RAGService()
    judge = None

    results = []
    start_time = time.perf_counter()

    try:

        if not args.skip_judge:
            judge = FaithfulnessJudge()

        print("\nBANKING RAG EVALUATION")
        print("=" * 70)
        print(f"Questions: {len(dataset)}")
        print(f"Search mode: {args.mode}")
        print(f"Faithfulness judge: {judge is not None}")
        print("=" * 70)

        for index, item in enumerate(dataset, start=1):

            try:

                result = evaluate_question(
                    item,
                    service,
                    judge,
                    args.mode,
                )

            except Exception as exc:

                result = failed_result(item, exc)

            results.append(result)

            passed = result["status_correct"]

            if result["answer_correct"] is not None:

                passed = (
                    passed
                    and result["answer_correct"]
                )

            outcome = "PASS" if passed else "REVIEW"

            print(
                f"[{index:02d}/{len(dataset)}] "
                f"{item['question_id']} | "
                f"{item['category']} | "
                f"{result['actual_status']} | "
                f"{outcome}",
                flush=True,
            )

    finally:

        service.close()

        if judge is not None:
            judge.close()

    elapsed_seconds = (
        time.perf_counter() - start_time
    )

    summary = summarize(
        results,
        elapsed_seconds,
        args.mode,
        not args.skip_judge,
    )

    save_reports(
        results,
        summary,
        args.mode,
    )

    print("\nEVALUATION SUMMARY")
    print("=" * 70)

    print(
        json.dumps(
            summary,
            indent=4,
        )
    )


if __name__ == "__main__":
    main()
