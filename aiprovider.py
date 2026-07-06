from abc import ABC, abstractmethod


class AIProvider(ABC):
    @abstractmethod
    def classify_objects(self, image_path) -> list[dict]:
        """
        Returns the list of classified objects from the image
        Eg.
        [{'point': [805, 574], 'label': 'cardboard'}, {'point': [447, 95], 'label': 'black round object'}]
        """
        pass

    @abstractmethod
    def normalize_to_pantilt(self, ai_point) -> tuple[float, float]:
        """
        Normalizes the coordinates in the dictionary to [pan, tilt] angles for the given target
        """
        pass
