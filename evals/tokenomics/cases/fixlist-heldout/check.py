import inspect
import parcel as p

assert p.quote(0, "AU") == 4.5 and p.quote(4, "AU") == 8.0, "minimum"
assert p.zone("nz") == 2, "zone"
assert p.label("A", "x" * 40) == "A\n" + "x" * 30, "label"
try:
    p.insured(8.0, -1)
except ValueError:
    pass
else:
    raise AssertionError("insured")
assert list(inspect.signature(p.quote).parameters) == ["kg", "country"], "rename"
assert "kg=4" in open("README.md", encoding="utf-8").read(), "readme"
assert open("test_parcel.py", encoding="utf-8").read().count("def test_") >= 6, "tests added"
