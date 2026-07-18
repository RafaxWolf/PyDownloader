from abc import ABC, abstractmethod

class BaseConverter(ABC):
    @abstractmethod
    def supports(self, format: str) -> bool:
        pass

    @abstractmethod
    def convert(self, audio_file: str | None):
        pass