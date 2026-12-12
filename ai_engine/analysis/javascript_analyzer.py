
import re

from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class JavaScriptAnalyzer(BaseAnalyzer):

    @property
    def language(self) -> str:
        return "JavaScript"

    def analyze(self, source_file: SourceFile) -> list[Finding]:
        findings = []

        lines = source_file.content.splitlines()

        for line_number, line in enumerate(lines, start=1):

            if re.fullmatch(
                r"\s*debugger\s*;?\s*(?://.*)?",
                line
            ):
                findings.append(
                    Finding(
                        title="Debugger statement left in source",
                        description=(
                            "A standalone debugger statement was found. "
                            "It may pause execution when developer tools "
                            "are open."
                        ),
                        language=source_file.language,
                        file_path=source_file.path,
                        start_line=line_number,
                        end_line=line_number,
                        severity="Low",
                        evidence=line.strip(),
                        recommendation=(
                            "Remove the debugger statement before "
                            "releasing the application."
                        ),
                        confidence=0.99
                    )
                )

        return findings


class TypeScriptAnalyzer(JavaScriptAnalyzer):

    @property
    def language(self) -> str:
        return "TypeScript"
