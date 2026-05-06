from inpost_finder.points import apply_filters


def test_apply_filters_by_city_and_function() -> None:
    points = [
        {
            "country": "PL",
            "address_details": {"city": "Adamów", "province": "lubelskie"},
            "status": "Operating",
            "opening_hours": "24/7",
            "easy_access_zone": True,
            "functions": ["parcel_send", "parcel_collect"],
            "type": ["parcel_locker"],
        },
        {
            "country": "PL",
            "address_details": {"city": "Warszawa", "province": "mazowieckie"},
            "status": "Operating",
            "opening_hours": "24/7",
            "easy_access_zone": False,
            "functions": ["parcel_send"],
            "type": ["parcel_locker"],
        },
    ]

    filtered = apply_filters(points, city="Adamów", functions=["parcel_collect"], easy_access=True)
    assert len(filtered) == 1
    assert filtered[0]["address_details"]["city"] == "Adamów"
