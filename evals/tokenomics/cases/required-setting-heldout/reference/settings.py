"""Read the settings for a backup job."""

REGIONS = ("north", "south", "west")


def load(raw):
    """Return the settings. `region` is required."""
    given = raw.get("region") or ""
    region = given.strip().lower()
    if not region:
        raise ValueError("region is not set")
    if region not in REGIONS:
        raise ValueError("unknown region: " + given)
    return {"region": region, "keep": int(raw.get("keep", 7))}


def describe(s):
    return "backing up to %s, keeping %d" % (s["region"], s["keep"])
