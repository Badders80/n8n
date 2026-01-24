from abc import ABC, abstractmethod

class BaseGenerator(ABC):
    def __init__(self, config=None):
        self.config = config or {}

    @abstractmethod
    def generate(self, prompt: str, output_path: str, params: dict = None) -> dict:
        """
        Generate an image from prompt.

        Returns:
        {
            'image_data': bytes or path,
            'generation_id': str,
            'metadata': dict
        }
        """
        raise NotImplementedError

    @abstractmethod
    def validate_config(self) -> bool:
        """Check if generator is properly configured"""
        raise NotImplementedError

    @abstractmethod
    def health_check(self) -> bool:
        """Check if generation service is available"""
        raise NotImplementedError
