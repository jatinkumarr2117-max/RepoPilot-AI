
import re

from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class JavaAnalyzer(BaseAnalyzer):

    @property
    def language(self) -> str:
        return "Java"

    def analyze(self, source_file: SourceFile) -> list[Finding]:
        findings = []
        lines = source_file.content.splitlines()

        # Find variables declared as String.
        string_variables = set()

        for line in lines:
            code_line = line.split("//", 1)[0]

            declarations = re.findall(
                r"\bString\s+([A-Za-z_$][\w$]*)",
                code_line
            )

            string_variables.update(declarations)

        # Check whether two String variables are compared using ==.
        comparison_pattern = re.compile(
            r"\b([A-Za-z_$][\w$]*)\s*==\s*([A-Za-z_$][\w$]*)\b"
        )

        for line_number, line in enumerate(lines, start=1):
            code_line = line.split("//", 1)[0]

            for match in comparison_pattern.finditer(code_line):
                first_variable = match.group(1)
                second_variable = match.group(2)

                if (
                    first_variable in string_variables
                    and second_variable in string_variables
                ):
                    findings.append(
                        Finding(
                            title="Possible incorrect String comparison",
                            description=(
                                "Two String variables are compared using ==. "
                                "This checks object references rather than "
                                "the contents of the strings."
                            ),
                            language="Java",
                            file_path=source_file.path,
                            start_line=line_number,
                            end_line=line_number,
                            severity="Medium",
                            evidence=line.strip(),
                            recommendation=(
                                "Use .equals() to compare String contents."
                            ),
                            confidence=0.95
                        )
                    )

        return findings
