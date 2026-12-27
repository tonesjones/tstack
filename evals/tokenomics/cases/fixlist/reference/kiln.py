"""Helpers for planning a pottery kiln firing."""


def f_to_c(f):
    """Convert Fahrenheit to Celsius."""
    return round((f - 32) * 5 / 9, 1)


def peak(steps):
    """Return the hottest target temperature in a firing."""
    return max((s["target"] for s in steps), default=None)


def total_minutes(steps):
    """Return how long a firing takes."""
    return sum(s["minutes"] + s.get("hold", 0) for s in steps)


def format_minutes(n):
    """Format minutes as hours and minutes."""
    return "%dh %02dm" % divmod(n, 60)


def ramp_minutes(degrees, degrees_per_hour):
    """Return the minutes needed to climb `degrees` at `degrees_per_hour`."""
    return round(degrees * 60 / degrees_per_hour)
