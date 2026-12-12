
import re

from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class CFamilyAnalyzer(BaseAnalyzer):

    def analyze(self, source_file: SourceFile) -> list[Finding]:
        findings = []
        lines = source_file.content.splitlines()

        for line_number, line in enumerate(lines, start=1):

            # Ignore simple full-line comments.
            stripped_line = line.strip()

            if stripped_line.startswith("//"):
                continue

            code_line = line.split("//", 1)[0]

            if re.search(r"\bgets\s*\(", code_line):

                findings.append(
                    Finding(
                        title="Unsafe gets() function",
                        description=(
                            "The gets() function does not limit the "
                            "amount of input it reads, which can cause "
                            "a buffer overflow."
                        ),
                        language=source_file.language,
                        file_path=source_file.path,
                        start_line=line_number,
                        end_line=line_number,
                        severity="High",
                        evidence=line.strip(),
                        recommendation=(
                            "Replace gets() with a safer input method "
                            "that limits the number of characters read."
                        ),
                        confidence=0.98
                    )
                )

        return findings


class CAnalyzer(CFamilyAnalyzer):

    @property
    def language(self) -> str:
        return "C"


class CppAnalyzer(CFamilyAnalyzer):

    @property
    def language(self) -> str:
        return "C++"
