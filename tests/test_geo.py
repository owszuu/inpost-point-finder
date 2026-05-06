from inpost_finder.geo import haversine_distance


def test_haversine_distance_known_value() -> None:
    distance = haversine_distance(51.5, -0.1, 48.8566, 2.3522)
    assert 340 < distance < 350
