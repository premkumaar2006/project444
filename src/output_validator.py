
ALLOWED_CATEGORIES = {
    "Feature",
    "Fix",
    "Improvement",
    "Docs",
    "Chore"
}


def validate_ai_output(ai_commits, original_commits):
    valid_hashes = set(
        original_commits["commit_hash"].astype(str)
    )

    validated = []

    for item in ai_commits:
        commit_hash = str(item.get("commit_hash", ""))
        category = item.get("category", "")
        summary = item.get("summary", "")

        if commit_hash not in valid_hashes:
            continue

        if category not in ALLOWED_CATEGORIES:
            continue

        if not isinstance(summary, str) or not summary.strip():
            continue

        validated.append({
            "commit_hash": commit_hash,
            "category": category,
            "summary": summary.strip()
        })

    return validated
