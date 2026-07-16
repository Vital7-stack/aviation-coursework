from unittest.mock import patch, MagicMock
from src.aviation.api import AviationAPI

@patch("src.aviation.api.requests.Session.get")
def test_get_country_bbox_success(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = [
        {
            "boundingbox": ["36.9", "44.0", "-9.3", "4.4"],
            "display_name": "Spain",
        }
    ]
    mock_get.return_value = mock_response

    api = AviationAPI()
    bbox = api.get_country_bbox("Spain")

    assert bbox is not None
    assert isinstance(bbox, dict)
    assert bbox["south"] == 36.9
    assert bbox["north"] == 44.0
    assert bbox["west"] == -9.3
    assert bbox["east"] == 4.4


@patch("src.aviation.api.requests.Session.get")
def test_get_country_bbox_not_found(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = []
    mock_get.return_value = mock_response

    api = AviationAPI()
    bbox = api.get_country_bbox("NonexistentCountry")
    assert bbox is None


@patch("src.aviation.api.requests.Session.get")
def test_get_aeroplanes_in_bbox_success(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    # OpenSky states — это список списков; в тесте делаем ровно один самолёт
    mock_response.json.return_value = {
        "states": [
            [
                "A1B2C3", "TEST123", "Testland", 0, 0,
                10.0, 50.0, 10000.0, False, 200.0, 90.0,
                0.0, [], 10500.0, "7000", None, None
            ]
        ]
    }
    mock_get.return_value = mock_response

    api = AviationAPI()
    bbox = {"south": 0.0, "north": 1.0, "west": 0.0, "east": 1.0}
    planes = api.get_aeroplanes_in_bbox(bbox)

    assert isinstance(planes, list)
    assert len(planes) == 1
    assert planes[0]["callsign"] == "TEST123"
    assert planes[0]["country"] == "Testland"
    assert planes[0]["speed"] == 200.0


@patch("src.aviation.api.requests.Session.get")
def test_get_aeroplanes_in_bbox_empty(mock_get):
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"states": []}
    mock_get.return_value = mock_response

    api = AviationAPI()
    bbox = {"south": 0.0, "north": 1.0, "west": 0.0, "east": 1.0}
    planes = api.get_aeroplanes_in_bbox(bbox)

    assert isinstance(planes, list)
    assert len(planes) == 0