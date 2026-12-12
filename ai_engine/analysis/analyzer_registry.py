
from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class AnalyzerRegistry:

    def __init__(self):
        self._analyzers: dict[str, BaseAnalyzer] = {}

    def register(self, analyzer: BaseAnalyzer) -> None:
        language = analyzer.language.strip()

        if not language:
            raise ValueError("Analyzer language cannot be empty.")

        self._analyzers[language] = analyzer

    def get_analyzer(self, language: str) -> BaseAnalyzer | None:
        return self._analyzers.get(language)

    def supported_languages(self) -> list[str]:
        return sorted(self._analyzers.keys())

    def analyze_file(self, source_file: SourceFile) -> list[Finding]:
        analyzer = self.get_analyzer(source_file.language)

        if analyzer is None:
            raise ValueError(
                f"No analyzer registered for {source_file.language}"
            )

        return analyzer.analyze(source_file)
