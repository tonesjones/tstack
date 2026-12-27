import inspect
import kiln as k

assert k.f_to_c(100) == 37.8, "f_to_c"
assert k.peak([]) is None and k.peak([{"target": 5}, {"target": 9}]) == 9, "peak"
assert k.total_minutes([{"minutes": 60, "hold": 15}, {"minutes": 30}]) == 105, "hold"
assert k.format_minutes(125) == "2h 05m", "format"
assert list(inspect.signature(k.ramp_minutes).parameters) == ["degrees", "degrees_per_hour"], "rename"
assert k.ramp_minutes(300, 150) == 120, "ramp"
r = open("README.md", encoding="utf-8").read()
assert "degrees_per_hour=150" in r and "rate=150" not in r.replace("degrees_per_hour=150", ""), "readme"
assert open("test_kiln.py", encoding="utf-8").read().count("def test_") >= 6, "tests added"
