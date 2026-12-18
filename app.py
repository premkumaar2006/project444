<<<<<<< HEAD

import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_processor import (
    process_commits,
    get_release_commits,
    get_release_summary
)

from src.groq_service import classify_commits
from src.output_validator import validate_ai_output


st.set_page_config(
    page_title="Release Notes Generator",
    page_icon="🚀",
    layout="wide"
)


# ---------------- PAGE DESIGN ----------------

st.title("🚀 Release Notes Generator")
st.subheader("AI-Powered Release Notes from Git Commits")

st.write(
    "Upload your Git commit history and let AI generate "
    "user-friendly release notes and technical changelogs."
)

st.divider()


# ---------------- CSV UPLOAD ----------------

st.header("📂 Upload Commit History")

uploaded_file = st.file_uploader(
    "Upload your commits.csv file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload a CSV file to get started.")

    if st.button("Load Sample Dataset"):
        try:
            df = process_commits("data/commits.csv")
            st.session_state["commits_df"] = df
            st.rerun()
        except Exception as e:
            st.error(f"Could not load sample dataset: {e}")

else:
    try:
        df = process_commits(uploaded_file)
        st.session_state["commits_df"] = df
    except Exception as e:
        st.error(f"CSV validation error: {e}")
        st.stop()


# ---------------- PROCESS DATA ----------------

if "commits_df" in st.session_state:

    df = st.session_state["commits_df"]

    if df.empty:
        st.warning("No valid commits found in this CSV.")
        st.stop()

    st.success("Commit history loaded successfully!")

    st.header("📋 Commit History Preview")

    st.dataframe(
        df,
        use_container_width=True
    )

    # ---------------- RELEASE SELECTION ----------------

    st.header("🏷️ Select Release Version")

    release_tags = sorted(
        df["release_tag"].dropna().unique().tolist()
    )

    if not release_tags:
        st.warning("No release tags found in the dataset.")
        st.stop()

    selected_release = st.selectbox(
        "Choose a release",
        release_tags
    )

    release_df = get_release_commits(
        df,
        selected_release
    )

    if release_df.empty:
        st.warning("No commits available for this release.")
        st.stop()

    # ---------------- STATISTICS ----------------

    summary = get_release_summary(release_df)

    st.header("📊 Release Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Commits",
        summary["total_commits"]
    )

    col2.metric(
        "Contributors",
        summary["total_authors"]
    )

    col3.metric(
        "Files Changed",
        int(summary["total_files_changed"])
    )

    st.divider()

    # ---------------- GENERATE RELEASE NOTES ----------------

    st.header("🤖 Generate AI Release Notes")

    if st.button(
        "✨ Generate Release Notes",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Groq AI is analyzing your commits..."):

            try:
                ai_result = classify_commits(release_df)

                validated = validate_ai_output(
                    ai_result,
                    release_df
                )

                if not validated:
                    st.warning(
                        "AI did not return any valid commit results. "
                        "Try again or inspect your commit messages."
                    )
                    st.stop()

                st.session_state["ai_results"] = validated
                st.session_state["selected_release"] = selected_release

            except Exception as e:
                st.error(f"AI generation failed: {e}")
                st.stop()

    # ---------------- DISPLAY RESULTS ----------------

    if (
        "ai_results" in st.session_state
        and st.session_state.get("selected_release") == selected_release
    ):

        results = st.session_state["ai_results"]

        results_df = pd.DataFrame(results)

        st.success("Release notes generated successfully!")

        # Check for omitted commits
        expected_hashes = set(
            release_df["commit_hash"].astype(str)
        )

        generated_hashes = set(
            results_df["commit_hash"].astype(str)
        )

        missing_hashes = expected_hashes - generated_hashes

        if missing_hashes:
            st.warning(
                f"{len(missing_hashes)} commits were not included "
                "in the AI output. Review these commits before publishing."
            )

        # ---------------- CATEGORY CHART ----------------

        st.header("📈 Commit Category Breakdown")

        category_counts = (
            results_df["category"]
            .value_counts()
            .reset_index()
        )

        category_counts.columns = ["Category", "Count"]

        fig = px.pie(
            category_counts,
            names="Category",
            values="Count",
            hole=0.4,
            title="Commit Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ---------------- USER RELEASE NOTES ----------------

        st.header("👥 User-Friendly Release Notes")

        user_notes = f"# Release Notes - {selected_release}\n\n"

        category_names = {
            "Feature": "New Features",
            "Fix": "Bug Fixes",
            "Improvement": "Improvements",
            "Docs": "Documentation",
            "Chore": "Maintenance"
        }

        for category in [
            "Feature",
            "Fix",
            "Improvement",
            "Docs",
            "Chore"
        ]:

            category_items = [
                item for item in results
                if item["category"] == category
            ]

            if category_items:

                heading = category_names[category]

                st.subheader(heading)

                user_notes += f"## {heading}\n\n"

                for item in category_items:

                    st.markdown(
                        f"- {item['summary']} "
                        f"`{item['commit_hash']}`"
                    )

                    user_notes += (
                        f"- {item['summary']} "
                        f"(`{item['commit_hash']}`)\n"
                    )

                user_notes += "\n"

        st.download_button(
            "⬇️ Download User Release Notes",
            data=user_notes,
            file_name=f"{selected_release}_release_notes.md",
            mime="text/markdown"
        )

        # ---------------- TECHNICAL CHANGELOG ----------------

        st.header("💻 Developer Technical Changelog")

        technical_notes = (
            f"# Technical Changelog - {selected_release}\n\n"
        )

        for category in [
            "Feature",
            "Fix",
            "Improvement",
            "Docs",
            "Chore"
        ]:

            category_items = [
                item for item in results
                if item["category"] == category
            ]

            if category_items:

                st.subheader(category)

                technical_notes += f"## {category}\n\n"

                for item in category_items:

                    st.markdown(
                        f"- {item['summary']} "
                        f"— Commit: `{item['commit_hash']}`"
                    )

                    technical_notes += (
                        f"- {item['summary']} "
                        f"— Commit: `{item['commit_hash']}`\n"
                    )

                technical_notes += "\n"

        st.download_button(
            "⬇️ Download Technical Changelog",
            data=technical_notes,
            file_name=f"{selected_release}_technical_changelog.md",
            mime="text/markdown"
        )

        st.divider()

        st.caption(
            "Generated using Groq AI. "
            "Always review generated release notes before publishing."
        )

=======

import streamlit as st
import pandas as pd
import plotly.express as px

from src.data_processor import (
    process_commits,
    get_release_commits,
    get_release_summary
)

from src.groq_service import classify_commits
from src.output_validator import validate_ai_output


st.set_page_config(
    page_title="Release Notes Generator",
    page_icon="🚀",
    layout="wide"
)


# ---------------- PAGE DESIGN ----------------

st.title("🚀 Release Notes Generator")
st.subheader("AI-Powered Release Notes from Git Commits")

st.write(
    "Upload your Git commit history and let AI generate "
    "user-friendly release notes and technical changelogs."
)

st.divider()


# ---------------- CSV UPLOAD ----------------

st.header("📂 Upload Commit History")

uploaded_file = st.file_uploader(
    "Upload your commits.csv file",
    type=["csv"]
)

if uploaded_file is None:
    st.info("Please upload a CSV file to get started.")

    if st.button("Load Sample Dataset"):
        try:
            df = process_commits("data/commits.csv")
            st.session_state["commits_df"] = df
            st.rerun()
        except Exception as e:
            st.error(f"Could not load sample dataset: {e}")

else:
    try:
        df = process_commits(uploaded_file)
        st.session_state["commits_df"] = df
    except Exception as e:
        st.error(f"CSV validation error: {e}")
        st.stop()


# ---------------- PROCESS DATA ----------------

if "commits_df" in st.session_state:

    df = st.session_state["commits_df"]

    if df.empty:
        st.warning("No valid commits found in this CSV.")
        st.stop()

    st.success("Commit history loaded successfully!")

    st.header("📋 Commit History Preview")

    st.dataframe(
        df,
        use_container_width=True
    )

    # ---------------- RELEASE SELECTION ----------------

    st.header("🏷️ Select Release Version")

    release_tags = sorted(
        df["release_tag"].dropna().unique().tolist()
    )

    if not release_tags:
        st.warning("No release tags found in the dataset.")
        st.stop()

    selected_release = st.selectbox(
        "Choose a release",
        release_tags
    )

    release_df = get_release_commits(
        df,
        selected_release
    )

    if release_df.empty:
        st.warning("No commits available for this release.")
        st.stop()

    # ---------------- STATISTICS ----------------

    summary = get_release_summary(release_df)

    st.header("📊 Release Statistics")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Commits",
        summary["total_commits"]
    )

    col2.metric(
        "Contributors",
        summary["total_authors"]
    )

    col3.metric(
        "Files Changed",
        int(summary["total_files_changed"])
    )

    st.divider()

    # ---------------- GENERATE RELEASE NOTES ----------------

    st.header("🤖 Generate AI Release Notes")

    if st.button(
        "✨ Generate Release Notes",
        type="primary",
        use_container_width=True
    ):

        with st.spinner("Groq AI is analyzing your commits..."):

            try:
                ai_result = classify_commits(release_df)

                validated = validate_ai_output(
                    ai_result,
                    release_df
                )

                if not validated:
                    st.warning(
                        "AI did not return any valid commit results. "
                        "Try again or inspect your commit messages."
                    )
                    st.stop()

                st.session_state["ai_results"] = validated
                st.session_state["selected_release"] = selected_release

            except Exception as e:
                st.error(f"AI generation failed: {e}")
                st.stop()

    # ---------------- DISPLAY RESULTS ----------------

    if (
        "ai_results" in st.session_state
        and st.session_state.get("selected_release") == selected_release
    ):

        results = st.session_state["ai_results"]

        results_df = pd.DataFrame(results)

        st.success("Release notes generated successfully!")

        # Check for omitted commits
        expected_hashes = set(
            release_df["commit_hash"].astype(str)
        )

        generated_hashes = set(
            results_df["commit_hash"].astype(str)
        )

        missing_hashes = expected_hashes - generated_hashes

        if missing_hashes:
            st.warning(
                f"{len(missing_hashes)} commits were not included "
                "in the AI output. Review these commits before publishing."
            )

        # ---------------- CATEGORY CHART ----------------

        st.header("📈 Commit Category Breakdown")

        category_counts = (
            results_df["category"]
            .value_counts()
            .reset_index()
        )

        category_counts.columns = ["Category", "Count"]

        fig = px.pie(
            category_counts,
            names="Category",
            values="Count",
            hole=0.4,
            title="Commit Distribution"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ---------------- USER RELEASE NOTES ----------------

        st.header("👥 User-Friendly Release Notes")

        user_notes = f"# Release Notes - {selected_release}\n\n"

        category_names = {
            "Feature": "New Features",
            "Fix": "Bug Fixes",
            "Improvement": "Improvements",
            "Docs": "Documentation",
            "Chore": "Maintenance"
        }

        for category in [
            "Feature",
            "Fix",
            "Improvement",
            "Docs",
            "Chore"
        ]:

            category_items = [
                item for item in results
                if item["category"] == category
            ]

            if category_items:

                heading = category_names[category]

                st.subheader(heading)

                user_notes += f"## {heading}\n\n"

                for item in category_items:

                    st.markdown(
                        f"- {item['summary']} "
                        f"`{item['commit_hash']}`"
                    )

                    user_notes += (
                        f"- {item['summary']} "
                        f"(`{item['commit_hash']}`)\n"
                    )

                user_notes += "\n"

        st.download_button(
            "⬇️ Download User Release Notes",
            data=user_notes,
            file_name=f"{selected_release}_release_notes.md",
            mime="text/markdown"
        )

        # ---------------- TECHNICAL CHANGELOG ----------------

        st.header("💻 Developer Technical Changelog")

        technical_notes = (
            f"# Technical Changelog - {selected_release}\n\n"
        )

        for category in [
            "Feature",
            "Fix",
            "Improvement",
            "Docs",
            "Chore"
        ]:

            category_items = [
                item for item in results
                if item["category"] == category
            ]

            if category_items:

                st.subheader(category)

                technical_notes += f"## {category}\n\n"

                for item in category_items:

                    st.markdown(
                        f"- {item['summary']} "
                        f"— Commit: `{item['commit_hash']}`"
                    )

                    technical_notes += (
                        f"- {item['summary']} "
                        f"— Commit: `{item['commit_hash']}`\n"
                    )

                technical_notes += "\n"

        st.download_button(
            "⬇️ Download Technical Changelog",
            data=technical_notes,
            file_name=f"{selected_release}_technical_changelog.md",
            mime="text/markdown"
        )

        st.divider()

        st.caption(
            "Generated using Groq AI. "
            "Always review generated release notes before publishing."
        )

>>>>>>> 696ee22d71db22d9bf54803b4951d03001ba6b43
