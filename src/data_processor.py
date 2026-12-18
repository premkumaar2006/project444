
import pandas as pd

REQUIRED_COLUMNS = [
    "commit_hash",
    "author",
    "date",
    "message",
    "files_changed",
    "release_tag"
]


def process_commits(file):
    df = pd.read_csv(file)

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    df = df[REQUIRED_COLUMNS].copy()

    df = df.dropna(subset=["commit_hash", "message"])

    df = df[
        ~df["message"].str.contains(
            r"^Merge ",
            case=False,
            na=False
        )
    ]

    return df


def get_release_commits(df, release_tag):
    return df[df["release_tag"] == release_tag].copy()


def get_release_summary(df):
    return {
        "total_commits": len(df),
        "total_authors": df["author"].nunique(),
        "total_files_changed": pd.to_numeric(
            df["files_changed"],
            errors="coerce"
        ).fillna(0).sum()
    }
