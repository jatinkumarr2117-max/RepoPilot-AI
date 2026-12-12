
from pathlib import Path

from schemas.code_fix_report import CodeFixReport
from schemas.test_report import TestReport


IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "build",
    "dist",
    "target",
    "coverage",
}


TEST_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*.test.js",
    "*.spec.js",
    "*.test.jsx",
    "*.spec.jsx",
    "*.test.ts",
    "*.spec.ts",
    "*.test.tsx",
    "*.spec.tsx",
    "*Test.java",
    "*Tests.java",
)


class TestingAgent:

    def plan_tests(
        self,
        repository_path: str,
        fix_report: CodeFixReport,
    ) -> TestReport:

        root = Path(repository_path).resolve()

        if not root.exists():
            raise FileNotFoundError(
                f"Repository not found: {root}"
            )

        if not root.is_dir():
            raise NotADirectoryError(
                f"Not a directory: {root}"
            )

        # Discover existing test files without executing them
        discovered = []

        for current_root, directories, filenames in __import__(
            "os"
        ).walk(root, followlinks=False):

            directories[:] = [
                directory
                for directory in directories
                if directory not in IGNORED_DIRECTORIES
                and not (Path(current_root) / directory).is_symlink()
            ]

            for filename in sorted(filenames):

                file_path = Path(current_root) / filename

                if file_path.is_symlink():
                    continue

                if any(file_path.match(pattern) for pattern in TEST_PATTERNS):
                    discovered.append(
                        file_path.relative_to(root).as_posix()
                    )

        # Find tests whose names correspond to changed files
        selected = []

        for patch in fix_report.patches:

            target = Path(patch.file_path)
            stem = target.stem.lower()

            matching_tests = []

            for test_file in discovered:

                test_path = Path(test_file)
                test_name = test_path.name.lower()

                if stem in test_name:
                    matching_tests.append(test_file)

            for test_file in matching_tests:
                if test_file not in selected:
                    selected.append(test_file)

        # If no name-based match exists, recommend all discovered tests
        if not selected:
            selected = list(discovered)

        commands = []

        if any(Path(p.file_path).suffix.lower() == ".py"
               for p in fix_report.patches):

            python_tests = [
                path for path in selected
                if path.endswith(".py")
            ]

            if python_tests:
                test_arguments = " ".join(
                    f'"{path}"' for path in python_tests
                )
                commands.append(
                    f"python -m pytest {test_arguments}"
                )
            else:
                commands.append(
                    "python -m pytest"
                )

        if any(
            Path(p.file_path).suffix.lower()
            in {".js", ".jsx", ".ts", ".tsx"}
            for p in fix_report.patches
        ):

            if (root / "package.json").is_file():
                commands.append("npm test")
            else:
                commands.append(
                    "Check the project's JavaScript/TypeScript test configuration."
                )

        if any(
            Path(p.file_path).suffix.lower() == ".java"
            for p in fix_report.patches
        ):

            if (root / "pom.xml").is_file():
                commands.append("mvn test")
            elif (
                (root / "gradlew").is_file()
                or (root / "gradlew.bat").is_file()
            ):
                commands.append("gradlew test")
            else:
                commands.append(
                    "Check the Java project's build and test configuration."
                )

        if any(
            Path(p.file_path).suffix.lower()
            in {".c", ".h", ".cpp", ".cc", ".cxx", ".hpp"}
            for p in fix_report.patches
        ):
            commands.append(
                "Identify and run the project's configured C/C++ test suite."
            )

        if not commands:
            commands.append(
                "Manually identify the appropriate test command for the changed files."
            )

        message = (
            f"Discovered {len(discovered)} test file(s) and "
            f"selected {len(selected)} test file(s). "
            "No repository code was executed."
        )

        return TestReport(
            repository_path=str(root),
            total_patch_files=len(fix_report.patches),
            discovered_test_files=discovered,
            selected_test_files=selected,
            suggested_commands=commands,
            execution_status="not_executed",
            message=message,
        )
