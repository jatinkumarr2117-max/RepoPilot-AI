
from abc import ABC, abstractmethod

from ingestion.repository_reader import SourceFile
from schemas.finding import Finding


class BaseAnalyzer(ABC):

    @property
    @abstractmethod
    def language(self) -> str:
        """Return the programming language handled by this analyzer."""
        pass

    @abstractmethod
    def analyze(self, source_file: SourceFile) -> list[Finding]:
        """Analyze a source file and return detected findings."""
        pass
