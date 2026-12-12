
from pathlib import Path

from ingestion.repository_reader import LANGUAGE_EXTENSIONS


class LanguageDetector:

    @staticmethod
    def detect_file_language(file_path: str) -> str:

        extension = Path(file_path).suffix.lower()

        return LANGUAGE_EXTENSIONS.get(
            extension,
            "Unknown"
        )

    @staticmethod
    def detect_repository_languages(files: list) -> dict:

        language_counts = {}

        for file in files:

            language = getattr(
                file,
                "language",
                "Unknown"
            )

            language_counts[language] = (
                language_counts.get(language, 0) + 1
            )

        return language_counts

    @staticmethod
    def is_supported(file_path: str) -> bool:

        extension = Path(file_path).suffix.lower()

        return extension in LANGUAGE_EXTENSIONS
