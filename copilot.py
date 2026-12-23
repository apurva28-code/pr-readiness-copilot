import argparse
import json
import sys
from pathlib import Path


def classify_pr(pr: dict, stale_days: int, strict: bool) -> tuple[str, list[str]]:
    reasons: list[str] = []

    if pr.get("merged"):
        return "Merged", []

    if pr.get("is_draft"):
        reasons.append("draft PR")

    days_waiting = int(pr.get("days_waiting", 0))
    if days_waiting >= stale_days:
        reasons.append(f"stale ({days_waiting}d >= {stale_days}d)")

    changed_files = int(pr.get("changed_files", 0))
    has_tests = bool(pr.get("has_tests", False))
    has_docs = bool(pr.get("has_docs", False))

    if changed_files > 0 and not has_tests and not has_docs:
        reasons.append("missing tests and docs")
    elif changed_files >= 3 and not has_tests:
        reasons.append("missing tests")

    if strict and changed_files > 15:
        reasons.append(f"large diff ({changed_files} files > 15)")

    if days_waiting >= stale_days and not pr.get("is_draft"):
        status = "Stale"
    elif reasons:
        status = "Needs Work"
    else:
        status = "Ready"

    return status, reasons


def build_report(prs: list[dict], stale_days: int, strict: bool) -> tuple[str, bool]:
    rows = []
    changelog = []
    blocked = False

    for pr in prs:
        status, reasons = classify_pr(pr, stale_days=stale_days, strict=strict)
        num = pr.get("number", "?")
        title = pr.get("title", "Untitled")
        author = pr.get("author", "unknown")

        if status == "Merged":
            changelog.append(f"- #{num} {title} (@{author})")
            continue

        if status in {"Stale", "Needs Work"}:
            blocked = True

        reason_text = ", ".join(reasons) if reasons else "none"
        rows.append(f"| #{num} | {title} | @{author} | {status} | {reason_text} |")

    lines = [
        "# PR Readiness Report",
        "",
        "| PR | Title | Author | Status | Blockers |",
        "| --- | --- | --- | --- | --- |",
    ]
    lines.extend(rows if rows else ["| - | No open PRs | - | - | - |"])
    lines.extend(["", "## Draft Changelog (Merged)", ""])
    lines.extend(changelog if changelog else ["- No merged PRs in input."])
    lines.append("")

    return "\n".join(lines), blocked


def main() -> int:
    parser = argparse.ArgumentParser(description="Score PR readiness and draft a changelog.")
    parser.add_argument("input_json", help="Path to PR JSON file")
    parser.add_argument("--out", default="report.md", help="Output Markdown report path")
    parser.add_argument("--stale-days", type=int, default=7, help="Days before an open PR is stale")
    parser.add_argument("--strict", action="store_true", help="Flag diffs over 15 files as blocked")
    args = parser.parse_args()

    data = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Input JSON must contain a list of PR objects.")

    report, blocked = build_report(data, stale_days=args.stale_days, strict=args.strict)
    Path(args.out).write_text(report, encoding="utf-8")
    print(f"Wrote {args.out} (blocked={blocked})")

    return 1 if blocked else 0


if __name__ == "__main__":
    sys.exit(main())
