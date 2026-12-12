from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class GoAnalyzer(BaseAnalyzer):

    @property
    def language(self) -> str:
        return "Go"

    def analyze(self, source_file: SourceFile) -> list[Finding]:
        findings = []

        lines = source_file.content.splitlines()

        for line_number, line in enumerate(lines, start=1):

            stripped_line = line.strip()

            # Detect explicit panic calls
            if "panic(" in stripped_line and not stripped_line.startswith("//"):

                findings.append(
                    Finding(
                        title="Explicit panic call",
                        description=(
                            "An explicit panic call was found. "
                            "It immediately stops normal execution "
                            "unless recovered."
                        ),
                        language="Go",
                        file_path=source_file.path,
                        start_line=line_number,
                        end_line=line_number,
                        severity="Medium",
                        evidence=stripped_line,
                        recommendation=(
                            "Consider returning an error instead of "
                            "using panic() for normal error handling."
                        ),
                        confidence=0.95
                    )
                )

        return findings