from src.aviation.models import Aeroplane


def test_aeroplane_creation_valid():
    plane = Aeroplane(
        callsign="LH456",
        country="Germany",
        speed=250.5,
        altitude=10600.0,
        icao24="A1B2C3",
        latitude=48.8,
        longitude=11.7
    )
    assert plane.callsign == "LH456"
    assert plane.country == "Germany"
    assert plane.speed == 250.5
    assert plane.altitude == 10600.0
    assert plane.icao24 == "A1B2C3"


def test_aeroplane_invalid_callsign_raises():
    try:
        Aeroplane(callsign="", country="RU", speed=100, altitude=1000)
        assert False, "Expected ValueError for empty callsign"
    except ValueError:
        pass


def test_aeroplane_from_opensky_with_missing_altitude():
    bad_state = {
        "callsign": "TEST123",
        "origin_country": "Testland",
        "velocity": 200.0,
        "geo_altitude": None,
        "icao24": "TST123",
        "latitude": 50.0,
        "longitude": 30.0,
    }
    plane = Aeroplane.from_opensky_state(bad_state)
    assert plane is not None
    assert plane.altitude == 0.0  # Подставляем 0 вместо None


def test_aeroplane_from_opensky_invalid_no_callsign():
    bad_state = {
        "origin_country": "Testland",
        "velocity": 200.0,
        "geo_altitude": 5000.0,
    }
    plane = Aeroplane.from_opensky_state(bad_state)
    assert plane is None  # Нет callsign → None


def test_aeroplane_cast_to_object_list_skips_invalid():
    raw_states = [
        {"callsign": "OK123", "origin_country": "DE", "velocity": 100, "geo_altitude": 5000},
        {"callsign": "", "origin_country": "RU", "velocity": 200, "geo_altitude": 3000},  # Пропустится
        {"origin_country": "FR", "velocity": 150, "geo_altitude": 4000},                  # Пропустится (нет callsign)
    ]
    planes = Aeroplane.cast_to_object_list(raw_states)
    assert len(planes) == 1
    assert planes[0].callsign == "OK123"


def test_aeroplane_sort_by_altitude_desc():
    planes = [
        Aeroplane(callsign="A", country="X", speed=100, altitude=1000),
        Aeroplane(callsign="B", country="X", speed=100, altitude=3000),
        Aeroplane(callsign="C", country="X", speed=100, altitude=2000),
    ]
    sorted_planes = Aeroplane.sort_by_altitude_desc(planes)

    assert sorted_planes[0].callsign == "B"  # 3000
    assert sorted_planes[1].callsign == "C"  # 2000
    assert sorted_planes[2].callsign == "A"  # 1000


def test_aeroplane_repr():
    plane = Aeroplane("TEST123", "Test", 200.0, 5000.0)
    r = repr(plane)
    assert "TEST123" in r
    assert "Test" in r
    assert "200.0" in r
    assert "5000.0" in r