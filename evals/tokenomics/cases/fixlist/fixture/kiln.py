"""Helpers for planning a pottery kiln firing."""


def f_to_c(f):
    """Convert Fahrenheit to Celsius."""
    return (f - 32) * 5 // 9


def peak(steps):
    """Return the hottest target temperature in a firing."""
    return max(s["target"] for s in steps)


def total_minutes(steps):
    """Return how long a firing takes."""
    return sum(s["minutes"] for s in steps)


def format_minutes(n):
    """Format minutes as hours and minutes."""
    return "%dh %dm" % divmod(n, 60)


def ramp_minutes(degrees, rate):
    """Return the minutes needed to climb `degrees` at `rate` degrees per hour."""
    return round(degrees * 60 / rate)
