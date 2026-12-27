"""Price and label parcels for a small shop."""

ZONES = {"AU": 1, "NZ": 2, "SG": 3}
RATES = {1: 2.0, 2: 3.5, 3: 5.0}


def zone(country):
    """Return the shipping zone for a country code."""
    return ZONES[country.upper()]


def quote(kg, country):
    """Return the price for a parcel of `kg` kilograms."""
    return max(4.5, round(kg * RATES[zone(country)], 2))


def label(name, street):
    """Return the two label lines."""
    return name + "\n" + street[:30]


def insured(price, value):
    """Add insurance: 1% of the declared value."""
    if value < 0:
        raise ValueError("value is negative")
    return round(price + value * 0.01, 2)
