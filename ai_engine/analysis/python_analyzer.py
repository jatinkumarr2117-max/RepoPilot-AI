
import ast

from analysis.base_analyzer import BaseAnalyzer
from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class PythonAnalyzer(BaseAnalyzer):

    @property
    def language(self) -> str:
        return "Python"

    def analyze(self, source_file: SourceFile) -> list[Finding]:
        findings = []

        try:
            tree = ast.parse(source_file.content, filename=source_file.path)

        except SyntaxError as error:
            line_number = error.lineno or 1
            lines = source_file.content.splitlines()

            evidence = (
                lines[line_number - 1].strip()
                if line_number <= len(lines)
                else "Unable to retrieve source line"
            )

            findings.append(
                Finding(
                    title="Python syntax error",
                    description=error.msg,
                    language="Python",
                    file_path=source_file.path,
                    start_line=line_number,
                    end_line=line_number,
                    severity="High",
                    evidence=evidence,
                    recommendation="Correct the syntax error and check the surrounding code.",
                    confidence=1.0
                )
            )

            return findings

        for node in ast.walk(tree):

            if isinstance(node, ast.ExceptHandler) and node.type is None:
                line_number = node.lineno

                findings.append(
                    Finding(
                        title="Bare except clause",
                        description=(
                            "This except clause catches every exception, "
                            "including exceptions that should usually not "
                            "be suppressed."
                        ),
                        language="Python",
                        file_path=source_file.path,
                        start_line=line_number,
                        end_line=line_number,
                        severity="Medium",
                        evidence="except:",
                        recommendation=(
                            "Catch the specific exception types that "
                            "your code is expected to handle."
                        ),
                        confidence=0.99
                    )
                )

        return findings
