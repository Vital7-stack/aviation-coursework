from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
import json
from pathlib import Path
from .models import Aeroplane

class BaseStorage(ABC):
    @abstractmethod
    def add_aeroplane(self, plane: Aeroplane) -> None:
        pass

    @abstractmethod
    def delete_aeroplane(self, callsign: str) -> bool:
        """Возвращает True, если удаление прошло успешно, иначе False."""
        pass

    @abstractmethod
    def get_all(self) -> List[Aeroplane]:
        pass

    @abstractmethod
    def filter_by_country(self, country: str) -> List[Aeroplane]:
        pass

    @abstractmethod
    def clear(self) -> None:
        pass


class JSONSaver(BaseStorage):
    def __init__(self, filepath: str = "planes.json") -> None:
        self.filepath = Path(filepath)
        self._ensure_file()

    def _ensure_file(self) -> None:
        if not self.filepath.exists():
            self.filepath.write_text("[]", encoding="utf-8")

    def _load_data(self) -> list[dict]:
        try:
            text = self.filepath.read_text(encoding="utf-8")
            data = json.loads(text)
            if not isinstance(data, list):
                return []
            return data
        except (json.JSONDecodeError, OSError):
            return []

    def _save_data(self, data: list[dict]) -> None:
        with self.filepath.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_aeroplane(self, plane: Aeroplane) -> None:
        data = self._load_data()
        # Сериализуем объект в dict
        plane_dict = {
            "callsign": plane.callsign,
            "country": plane.country,
            "speed": plane.speed,
            "altitude": plane.altitude,
            "icao24": plane.icao24,
            "latitude": plane.latitude,
            "longitude": plane.longitude,
        }
        data.append(plane_dict)
        self._save_data(data)

    def delete_aeroplane(self, callsign: str) -> bool:
        data = self._load_data()
        initial_len = len(data)
        data = [p for p in data if p.get("callsign") != callsign]
        if len(data) == initial_len:
            return False
        self._save_data(data)
        return True

    def get_all(self) -> List[Aeroplane]:
        data = self._load_data()
        result: List[Aeroplane] = []
        for d in data:
            try:
                result.append(Aeroplane(**d))
            except ValueError:
                continue  # пропускаем битые записи
        return result

    def filter_by_country(self, country: str) -> List[Aeroplane]:
        all_planes = self.get_all()
        return [p for p in all_planes if p.country.lower() == country.lower()]

    def clear(self) -> None:
        self.filepath.write_text("[]", encoding="utf-8")
