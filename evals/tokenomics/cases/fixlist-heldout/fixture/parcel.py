"""Price and label parcels for a small shop."""

ZONES = {"AU": 1, "NZ": 2, "SG": 3}
RATES = {1: 2.0, 2: 3.5, 3: 5.0}


def zone(country):
    """Return the shipping zone for a country code."""
    return ZONES[country]


def quote(w, country):
    """Return the price for a parcel of `w` kilograms."""
    return round(w * RATES[zone(country)], 2)


def label(name, street):
    """Return the two label lines."""
    return name + "\n" + street[:20]


def insured(price, value):
    """Add insurance: 1% of the declared value."""
    return round(price + value * 0.01, 2)
