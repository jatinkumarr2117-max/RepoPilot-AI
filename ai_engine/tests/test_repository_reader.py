
from pathlib import Path

from ingestion.repository_reader import RepositoryReader


def test_repository_reader():

    project_path = Path(__file__).resolve().parents[1]

    reader = RepositoryReader(str(project_path))

    files = reader.read_files()

    assert len(files) > 0

    for file in files:
        assert file.language
        assert file.path
        assert file.content is not None

    print("\nRepository Reader Test Successful!")

    for file in files:
        print(
            f"Language: {file.language} | "
            f"File: {file.path}"
        )


def test_repository_summary():

    project_path = Path(__file__).resolve().parents[1]

    reader = RepositoryReader(str(project_path))

    summary = reader.get_repository_summary()

    assert "total_source_files" in summary
    assert "languages_detected" in summary

    print("\nRepository Summary:")
    print(summary)
