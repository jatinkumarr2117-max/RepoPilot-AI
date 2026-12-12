
from analysis.analysis_engine import AnalysisEngine
from analysis.default_registry import create_default_registry
from ingestion.repository_reader import RepositoryReader
from schemas.repository_report import (
    RepositoryFile,
    RepositoryReport,
)


class RepositoryAnalystAgent:

    def __init__(
        self,
        analysis_engine: AnalysisEngine | None = None
    ):
        if analysis_engine is None:
            registry = create_default_registry()
            analysis_engine = AnalysisEngine(registry)

        self.analysis_engine = analysis_engine

    def analyze_repository(
        self,
        repository_path: str
    ) -> RepositoryReport:

        reader = RepositoryReader(repository_path)

        # Get repository structure and language information
        summary = reader.get_repository_summary()

        # Run the existing analysis engine
        analysis_result = self.analysis_engine.analyze_repository(
            str(reader.repository_path)
        )

        # Convert file information into structured models
        repository_files = [
            RepositoryFile(
                path=file["path"],
                language=file["language"],
                size_bytes=file["size_bytes"],
            )
            for file in summary["files"]
        ]

        # Generate a basic repository overview
        language_count = len(summary["languages_detected"])
        total_files = summary["total_source_files"]

        overview = (
            f"This repository contains {total_files} source files "
            f"across {language_count} detected programming languages."
        )

        return RepositoryReport(
            repository_path=summary["repository_path"],
            overview=overview,
            total_source_files=total_files,
            total_files_analyzed=analysis_result.total_files_analyzed,
            total_files_skipped=analysis_result.total_files_skipped,
            languages_detected=summary["languages_detected"],
            files=repository_files,
            findings=analysis_result.findings,
        )
