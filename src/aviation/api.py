from abc import ABC, abstractmethod
import requests
from typing import Any, Dict, Optional

class BaseAPI(ABC):
    @abstractmethod
    def get_country_bbox(self, country_name: str) -> Optional[Dict[str, float]]:
        """Возвращает boundingbox страны: {south, north, west, east} или None, если не найдено."""
        pass

    @abstractmethod
    def get_aeroplanes_in_bbox(self, bbox: Dict[str, float]) -> list[Dict[str, Any]]:
        """Получает самолёты в прямоугольнике bbox."""
        pass


class AviationAPI(BaseAPI):
    """Реализация для Nominatim (координаты) и OpenSky (самолёты)."""

    NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
    OPENS_KY_URL = "https://opensky-network.org/api/states/all"

    def __init__(self) -> None:
        self.session = requests.Session()
        # OpenSky не любит пустые User-Agent, ставим что-то нейтральное
        self.session.headers.update({"User-Agent": "aviation-coursework-student/1.0"})

    def _request_json(self, url: str, params: Optional[dict] = None) -> dict:
        try:
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()  # выбросит HTTPError для 4xx/5xx
            return resp.json()
        except requests.exceptions.RequestException as e:
            # Для курсовой достаточно логировать и пробрасывать дальше
            raise RuntimeError(f"Ошибка запроса к API: {e}") from e

    def get_country_bbox(self, country_name: str) -> Optional[Dict[str, float]]:
        params = {
            "q": country_name,
            "format": "json",
            "limit": 1,
        }
        data = self._request_json(self.NOMINATIM_URL, params)
        if not data:
            return None
        place = data[0]
        # Nominatim возвращает boundingbox как строки, конвертируем в float
        bbox_str = place.get("boundingbox")
        if not bbox_str:
            return None
        south, north, west, east = map(float, bbox_str)
        return {"south": south, "north": north, "west": west, "east": east}

    def get_aeroplanes_in_bbox(self, bbox: Dict[str, float]) -> list[Dict[str, Any]]:
        # OpenSky API принимает параметры lat_min, lat_max, lon_min, lon_max
        params = {
            "lamin": bbox["south"],
            "lamax": bbox["north"],
            "lomin": bbox["west"],
            "lomax": bbox["east"],
        }
        data = self._request_json(self.OPENS_KY_URL, params)
        # Ответ OpenSky — это список состояний; каждое состояние — массив значений
        # Нам нужно превратить это в понятный список словарей
        states = data.get("states", [])
        result = []
        for state in states:
            # state — это массив: [icao24,callsign,origin_country,time_position,last_contact,
            #                       lon,lat,baro_altitude,on_ground,velocity,true_track,
            #                       vertical_rate,sensors,geo_altitude,squawk,spi,position_source]
            if len(state) < 15:
                continue
            (
                icao24, callsign, origin_country, _, _,
                lon, lat, baro_altitude, on_ground, velocity, true_track,
                vertical_rate, _, geo_altitude, squawk, _, _
            ) = state

            # Если самолёт на земле — можно либо пропускать, либо оставлять (по заданию «на земле или в воздухе»)
            result.append({
                "icao24": icao24,
                "callsign": callsign or "",
                "country": origin_country or "",
                "latitude": lat,
                "longitude": lon,
                "altitude_baro": baro_altitude,
                "altitude_geo": geo_altitude,
                "speed": velocity or 0.0,
                "heading": true_track or 0.0,
                "vertical_rate": vertical_rate,
                "squawk": squawk,
            })
        return result