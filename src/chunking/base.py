
from abc import ABC, abstractmethod


class BaseChunker(ABC):

    @abstractmethod
    def create_chunks(self, text):
        pass
