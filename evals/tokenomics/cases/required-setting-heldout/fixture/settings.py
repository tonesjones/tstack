"""Read the settings for a backup job."""

REGIONS = ("north", "south", "west")
DEFAULT_REGION = "north"


def load(raw):
    """Return the settings. `region` falls back to DEFAULT_REGION."""
    region = raw.get("region") or DEFAULT_REGION
    if region not in REGIONS:
        raise ValueError("unknown region: " + region)
    return {"region": region, "region_from": region_source(raw), "keep": int(raw.get("keep", 7))}


def region_source(raw):
    """Say where the region came from, for the log."""
    return "settings" if raw.get("region") else "default"


def describe(s):
    note = " (default)" if s["region_from"] == "default" else ""
    return "backing up to %s%s, keeping %d" % (s["region"], note, s["keep"])
