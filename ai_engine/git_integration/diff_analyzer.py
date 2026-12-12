
from pathlib import Path

from git import Repo, InvalidGitRepositoryError, NoSuchPathError
from git.exc import BadName

from schemas.git_diff_report import GitDiffReport


class GitDiffAnalyzer:

    @staticmethod
    def _get_file_path(item):
        return item.b_path or item.a_path

    @staticmethod
    def _decode_diff(diff_index):
        parts = []

        for item in diff_index:
            if item.diff:
                content = item.diff

                if isinstance(content, bytes):
                    content = content.decode(
                        "utf-8",
                        errors="replace",
                    )

                parts.append(content)

        return "\n".join(parts)

    @staticmethod
    def _classify_files(diff_index):
        added = []
        modified = []
        deleted = []
        renamed = []

        for item in diff_index:
            file_path = GitDiffAnalyzer._get_file_path(item)

            if not file_path:
                continue

            if item.new_file:
                added.append(file_path)
            elif item.deleted_file:
                deleted.append(file_path)
            elif item.renamed_file:
                renamed.append(file_path)
            else:
                modified.append(file_path)

        return added, modified, deleted, renamed

    def analyze(
        self,
        repository_path: str,
        base_commit: str | None = None,
    ) -> GitDiffReport:

        path = Path(repository_path).resolve()

        if not path.exists() or not path.is_dir():
            raise ValueError(
                "Repository path does not exist or is not a directory"
            )

        try:
            repo = Repo(path, search_parent_directories=True)

        except (InvalidGitRepositoryError, NoSuchPathError):
            raise ValueError("Not a Git repository")

        if repo.bare:
            raise ValueError("Bare repositories are not supported")

        root_path = Path(repo.working_tree_dir).resolve()

        try:
            current_commit = repo.head.commit
        except ValueError:
            raise ValueError("Repository has no commits yet")

        if base_commit is None:
            base = (
                current_commit.parents[0]
                if current_commit.parents
                else None
            )
        else:
            try:
                base = repo.commit(base_commit)
            except (BadName, ValueError):
                raise ValueError("Invalid base commit")

        # Committed changes between the selected baseline and HEAD.
        committed_diff = (
            base.diff(current_commit, create_patch=True)
            if base is not None
            else []
        )

        committed_added, committed_modified, committed_deleted, committed_renamed = (
            self._classify_files(committed_diff)
        )

        committed_files = [
            self._get_file_path(item)
            for item in committed_diff
            if self._get_file_path(item)
        ]

        committed_diff_text = self._decode_diff(committed_diff)

        # Changes staged in the Git index.
        staged_diff = repo.index.diff("HEAD", create_patch=True)

        staged_files = list(dict.fromkeys(
            self._get_file_path(item)
            for item in staged_diff
            if self._get_file_path(item)
        ))

        staged_added, staged_modified, staged_deleted, staged_renamed = (
            self._classify_files(staged_diff)
        )

        staged_diff_text = self._decode_diff(staged_diff)

        # Changes in the working tree that have not been staged.
        unstaged_diff = repo.index.diff(None, create_patch=True)

        unstaged_files = list(dict.fromkeys(
            self._get_file_path(item)
            for item in unstaged_diff
            if self._get_file_path(item)
        ))

        unstaged_added, unstaged_modified, unstaged_deleted, unstaged_renamed = (
            self._classify_files(unstaged_diff)
        )

        unstaged_diff_text = self._decode_diff(unstaged_diff)

        # Files Git does not track yet.
        untracked_files = sorted(repo.untracked_files)

        # Combine file categories without duplicates.
        changed_files = list(dict.fromkeys(
            committed_files
            + staged_files
            + unstaged_files
            + untracked_files
        ))

        added_files = list(dict.fromkeys(
            committed_added
            + staged_added
            + unstaged_added
            + untracked_files
        ))

        modified_files = list(dict.fromkeys(
            committed_modified
            + staged_modified
            + unstaged_modified
        ))

        deleted_files = list(dict.fromkeys(
            committed_deleted
            + staged_deleted
            + unstaged_deleted
        ))

        renamed_files = list(dict.fromkeys(
            committed_renamed
            + staged_renamed
            + unstaged_renamed
        ))

        return GitDiffReport(
            repository_path=str(root_path),
            base_commit=base.hexsha if base else None,
            current_commit=current_commit.hexsha,
            has_changes=bool(changed_files),
            changed_files=changed_files,
            added_files=added_files,
            modified_files=modified_files,
            deleted_files=deleted_files,
            renamed_files=renamed_files,
            staged_files=staged_files,
            unstaged_files=unstaged_files,
            untracked_files=untracked_files,
            diff_text=committed_diff_text,
            staged_diff_text=staged_diff_text,
            unstaged_diff_text=unstaged_diff_text,
            total_changed_files=len(changed_files),
        )
