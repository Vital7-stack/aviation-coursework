from __future__ import annotations
from typing import List, Optional, Any, Dict


class Aeroplane:
    def __init__(
        self,
        callsign: str,
        country: str,
        speed: float,
        altitude: float,
        icao24: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
    ):
        if not callsign or not callsign.strip():
            raise ValueError("Callsign cannot be empty")

        self.callsign = callsign.strip()
        self.country = country
        self.speed = float(speed)
        self.altitude = float(altitude)
        self.icao24 = icao24
        self.latitude = latitude
        self.longitude = longitude

    @classmethod
    def from_opensky_state(cls, state: Dict[str, Any]) -> Optional[Aeroplane]:
        """
        Создаёт объект Aeroplane из сырых данных OpenSky.
        Возвращает None, если запись невалидна (например, нет callsign).
        Безопасно обрабатывает None в полях altitude, velocity и др.
        """
        callsign = state.get("callsign", "")
        if not callsign or not callsign.strip():
            return None

        country = state.get("origin_country", "Unknown")

        # Скорость: может быть None — ставим 0.0
        velocity = state.get("velocity")
        speed = float(velocity) if velocity is not None else 0.0

        # Высота: может быть None — ставим 0.0 (главное — не сравнивать None с int)
        altitude = state.get("geo_altitude")
        if altitude is None:
            altitude = 0.0
        elif altitude < 0:
            # Опционально: считаем отрицательную высоту ошибкой и ставим 0
            altitude = 0.0

        icao24 = state.get("icao24")
        latitude = state.get("latitude")
        longitude = state.get("longitude")

        return cls(
            callsign=callsign,
            country=country,
            speed=speed,
            altitude=altitude,
            icao24=icao24,
            latitude=latitude,
            longitude=longitude,
        )

    @classmethod
    def cast_to_object_list(cls, raw_states: List[Dict[str, Any]]) -> List[Aeroplane]:
        """
        Превращает список сырых состояний OpenSky в список объектов Aeroplane.
        Пропускает невалидные записи (где from_opensky_state вернул None).
        """
        result: List[Aeroplane] = []
        for s in raw_states:
            plane = cls.from_opensky_state(s)
            if plane is not None:
                result.append(plane)
        return result

    # --- Методы сравнения (требование курсовой) ---

    def __lt__(self, other: "Aeroplane") -> bool:
        """Сравнение по высоте: self < other, если высота self меньше."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.altitude < other.altitude

    def __eq__(self, other: object) -> bool:
        """Равенство по позывному (callsign)."""
        if not isinstance(other, Aeroplane):
            return NotImplemented
        return self.callsign == other.callsign

    def compare_by_speed(self, other: "Aeroplane") -> int:
        """
        Сравнение по скорости в стиле старых языков (-1/0/1).
        Возвращает:
          -1, если self медленнее other
           0, если скорости равны
           1, если self быстрее other
        """
        if self.speed < other.speed:
            return -1
        elif self.speed > other.speed:
            return 1
        else:
            return 0

    # ---------------------------------------------

    def __repr__(self) -> str:
        return (
            f"Aeroplane(callsign={self.callsign!r}, country={self.country!r}, "
            f"speed={self.speed:.1f}, altitude={self.altitude:.1f})"
        )

    @staticmethod
    def sort_by_altitude_desc(planes: list["Aeroplane"]) -> list["Aeroplane"]:
        """
        Возвращает новый список самолётов, отсортированный по высоте (убывание).
        Не меняет исходный список.
        Теперь может использовать встроенный __lt__ при сортировке.
        """
        # Можно оставить key=lambda, а можно просто sorted(planes, reverse=True)
        # Оставляем key для явности, что сортируем именно по высоте.
        return sorted(planes, key=lambda p: p.altitude, reverse=True)