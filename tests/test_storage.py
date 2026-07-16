import json

from src.aviation.storage import JSONSaver
from src.aviation.models import Aeroplane

def test_json_saver_save_and_load(tmp_path):
    filepath = tmp_path / "test_planes.json"
    saver = JSONSaver(str(filepath))

    plane = Aeroplane(callsign="ABC123", country="Test", speed=200, altitude=5000)
    saver.add_aeroplane(plane)

    all_planes = saver.get_all()
    assert len(all_planes) == 1
    assert all_planes[0].callsign == "ABC123"

    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, list)
    assert len(data) == 1


def test_json_saver_add_multiple_planes(tmp_path):
    filepath = tmp_path / "multi.json"
    saver = JSONSaver(str(filepath))

    planes = [
        Aeroplane(callsign=f"TEST{i}", country="Test", speed=100 + i, altitude=1000 + i)
        for i in range(3)
    ]

    for p in planes:
        saver.add_aeroplane(p)

    all_planes = saver.get_all()
    assert len(all_planes) == 3
    assert all_planes[0].callsign == "TEST0"
    assert all_planes[-1].callsign == "TEST2"


def test_json_saver_delete_aeroplane_success(tmp_path):
    filepath = tmp_path / "delete.json"
    saver = JSONSaver(str(filepath))

    planes = [
        Aeroplane(callsign="ABC123", country="Test", speed=100, altitude=1000),
        Aeroplane(callsign="XYZ789", country="Test", speed=200, altitude=2000),
    ]
    for p in planes:
        saver.add_aeroplane(p)

    removed = saver.delete_aeroplane("ABC123")
    assert removed is True

    remaining = saver.get_all()
    assert len(remaining) == 1
    assert remaining[0].callsign == "XYZ789"


def test_json_saver_delete_aeroplane_not_found(tmp_path):
    filepath = tmp_path / "no-delete.json"
    saver = JSONSaver(str(filepath))

    removed = saver.delete_aeroplane("NONEXIST")
    assert removed is False