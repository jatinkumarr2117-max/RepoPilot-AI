
from pathlib import Path

from git import Repo, InvalidGitRepositoryError, NoSuchPathError
from git.exc import BadName

from schemas.git_report import GitRepositoryReport


class GitRepositoryAnalyzer:

    def analyze(self, repository_path: str) -> GitRepositoryReport:

        requested_path = Path(repository_path).resolve()

        if not requested_path.exists():
            raise FileNotFoundError(
                f"Path does not exist: {requested_path}"
            )

        if not requested_path.is_dir():
            raise NotADirectoryError(
                f"Path is not a directory: {requested_path}"
            )

        try:
            repo = Repo(
                str(requested_path),
                search_parent_directories=True,
            )

        except (InvalidGitRepositoryError, NoSuchPathError):
            raise ValueError(
                f"Not a Git repository: {requested_path}"
            )

        if repo.bare or repo.working_tree_dir is None:
            raise ValueError("Bare repositories are not supported.")

        root = Path(repo.working_tree_dir).resolve()

        # Identify the current branch.
        try:
            current_branch = repo.active_branch.name
        except TypeError:
            # Detached HEAD state.
            current_branch = None

        # Identify the latest commit, if one exists.
        try:
            current_commit = repo.head.commit.hexsha
        except (ValueError, BadName):
            current_commit = None

        modified_files = []
        added_files = []
        deleted_files = []
        renamed_files = []
        untracked_files = []

        staged_files = []
        unstaged_files = []

        # Read Git's machine-readable status.
        status_output = repo.git.status(
            "--porcelain=v1",
            "--untracked-files=all",
        )

        for line in status_output.splitlines():

            if len(line) < 4:
                continue

            index_status = line[0]
            working_status = line[1]
            file_path = line[3:]

            if index_status == "?" and working_status == "?":
                untracked_files.append(file_path)
                continue

            if index_status != " ":
                staged_files.append(file_path)

            if working_status != " ":
                unstaged_files.append(file_path)

            if "M" in (index_status, working_status):
                modified_files.append(file_path)

            if "A" in (index_status, working_status):
                added_files.append(file_path)

            if "D" in (index_status, working_status):
                deleted_files.append(file_path)

            if "R" in (index_status, working_status):
                renamed_files.append(file_path)

        has_changes = bool(status_output.strip())

        return GitRepositoryReport(
            repository_path=str(root),
            current_branch=current_branch,
            current_commit=current_commit,
            is_dirty=repo.is_dirty(untracked_files=True),
            has_uncommitted_changes=has_changes,
            modified_files=modified_files,
            added_files=added_files,
            deleted_files=deleted_files,
            renamed_files=renamed_files,
            untracked_files=untracked_files,
            staged_files=staged_files,
            unstaged_files=unstaged_files,
        )
