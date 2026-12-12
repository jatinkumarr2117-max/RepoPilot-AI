
from analysis.analyzer_registry import AnalyzerRegistry
from ingestion.repository_reader import RepositoryReader
from schemas.finding import AnalysisResult


class AnalysisEngine:

    def __init__(self, registry: AnalyzerRegistry):
        self.registry = registry

    def analyze_repository(self, repository_path: str) -> AnalysisResult:

        reader = RepositoryReader(repository_path)
        source_files = reader.read_files()

        all_findings = []
        analyzed_count = 0
        skipped_count = 0

        for source_file in source_files:

            analyzer = self.registry.get_analyzer(
                source_file.language
            )

            if analyzer is None:
                skipped_count += 1
                continue

            findings = self.registry.analyze_file(source_file)

            all_findings.extend(findings)
            analyzed_count += 1

        return AnalysisResult(
            repository_path=str(repository_path),
            total_files_discovered=len(source_files),
            total_files_analyzed=analyzed_count,
            total_files_skipped=skipped_count,
            findings=all_findings
        )
