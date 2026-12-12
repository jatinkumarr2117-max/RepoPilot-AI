
import os
from pathlib import Path
from dataclasses import dataclass


# Directories that should never be scanned
IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".idea",
    ".vscode",
    "dist",
    "build",
    "target",
    "bin",
    "obj",
    ".next",
    ".nuxt",
    "vendor",
    "coverage",
}

# Supported programming language extensions
LANGUAGE_EXTENSIONS = {
    # Python
    ".py": "Python",
    ".pyw": "Python",

    # JavaScript and TypeScript
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".mjs": "JavaScript",
    ".cjs": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",

    # C and C++
    ".c": "C",
    ".h": "C/C++ Header",
    ".cpp": "C++",
    ".cc": "C++",
    ".cxx": "C++",
    ".hpp": "C++",
    ".hh": "C++",
    ".hxx": "C++",

    # Java and JVM languages
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin",
    ".scala": "Scala",
    ".sc": "Scala",
    ".groovy": "Groovy",

    # Microsoft languages
    ".cs": "C#",
    ".fs": "F#",
    ".fsx": "F#",
    ".vb": "Visual Basic",

    # Other popular languages
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
    ".rb": "Ruby",
    ".swift": "Swift",
    ".dart": "Dart",
    ".lua": "Lua",
    ".pl": "Perl",
    ".r": "R",
    ".jl": "Julia",
    ".ex": "Elixir",
    ".exs": "Elixir",
    ".erl": "Erlang",
    ".hrl": "Erlang",
    ".hs": "Haskell",
    ".lhs": "Haskell",
    ".clj": "Clojure",
    ".cljs": "ClojureScript",
    ".cljc": "Clojure",
    ".sh": "Shell",
    ".bash": "Shell",
    ".zsh": "Shell",
    ".sql": "SQL",
    ".m": "MATLAB / Objective-C",
    ".mm": "Objective-C++",

    # Web development
    ".html": "HTML",
    ".htm": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".sass": "Sass",
    ".less": "Less",
    ".vue": "Vue",
    ".svelte": "Svelte",
}


MAX_FILE_SIZE = 200 * 1024  # 200 KB
MAX_FILES = 500


@dataclass
class SourceFile:
    path: str
    language: str
    content: str
    size_bytes: int


class RepositoryReader:

    def __init__(self, repository_path: str):

        self.repository_path = Path(
            repository_path
        ).resolve()

        if not self.repository_path.exists():
            raise FileNotFoundError(
                f"Repository not found: {self.repository_path}"
            )

        if not self.repository_path.is_dir():
            raise NotADirectoryError(
                f"Not a directory: {self.repository_path}"
            )

    def read_files(self) -> list[SourceFile]:

        collected_files = []

        for current_root, directories, filenames in os.walk(
            self.repository_path,
            followlinks=False
        ):

            # Ignore unnecessary directories
            directories[:] = [
                directory
                for directory in directories
                if directory not in IGNORED_DIRECTORIES
                and not (
                    Path(current_root) / directory
                ).is_symlink()
            ]

            for filename in sorted(filenames):

                if len(collected_files) >= MAX_FILES:
                    return collected_files

                file_path = Path(current_root) / filename

                # Skip symbolic links
                if file_path.is_symlink():
                    continue

                # Identify the programming language
                language = LANGUAGE_EXTENSIONS.get(
                    file_path.suffix.lower()
                )

                # Skip unsupported file extensions
                if language is None:
                    continue

                try:
                    size = file_path.stat().st_size

                    # Skip oversized files
                    if size > MAX_FILE_SIZE:
                        continue

                    # Read text without executing it
                    content = file_path.read_text(
                        encoding="utf-8",
                        errors="replace"
                    )

                    relative_path = file_path.relative_to(
                        self.repository_path
                    )

                    collected_files.append(
                        SourceFile(
                            path=str(relative_path),
                            language=language,
                            content=content,
                            size_bytes=size
                        )
                    )

                except OSError:
                    continue

        return collected_files

    def get_repository_summary(self) -> dict:

        files = self.read_files()

        language_counts = {}

        for file in files:
            language_counts[file.language] = (
                language_counts.get(file.language, 0) + 1
            )

        return {
            "repository_path": str(self.repository_path),
            "total_source_files": len(files),
            "languages_detected": language_counts,
            "files": [
                {
                    "path": file.path,
                    "language": file.language,
                    "size_bytes": file.size_bytes
                }
                for file in files
            ]
        }
