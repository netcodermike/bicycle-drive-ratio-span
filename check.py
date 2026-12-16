"""Check the bundled demo and edge cases."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(*arguments, success=True):
    result = subprocess.run(
        [sys.executable, "-X", "utf8", "app.py", *arguments, "--json"], cwd=ROOT,
        text=True, encoding="utf-8", capture_output=True, timeout=30,
    )
    if success:
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)
    assert result.returncode == 2 and "error:" in result.stderr.lower(), result


def rejects(payload):
    with TemporaryDirectory() as directory:
        path = Path(directory) / "invalid.json"
        path.write_text(json.dumps(payload), encoding="utf-8")
        invoke(str(path), success=False)


report = invoke("sample.json")

assert report["combination_count"] == 10 and report["distinct_ratios"] == 8
assert report["gear_range_pct"] == 375
rows = {entry["ratio"]: entry for entry in report["ratios"]}
assert list(rows) == ["16/15", "4/3", "8/5", "16/9", "2", "8/3", "3", "4"]
assert rows["2"]["combinations"] == [[32, 16], [48, 24]]
assert rows["8/3"]["combinations"] == [[32, 12], [48, 18]]
assert rows["4/3"]["jump_pct"] == 25
assert rows["4"]["speed_kmh"] == 45.36 and rows["4"]["metres_per_crank_turn"] == 8.4
from app import compare

single = compare({"chainrings": [30], "sprockets": [15], "wheel_circumference_m": 2.1, "cadence_rpm": 0})
assert single["gear_range_pct"] == 100 and single["ratios"][0]["speed_kmh"] == 0
assert compare({"chainrings": [30], "sprockets": [15]})["ratios"][0]["speed_kmh"] is None
rejects({"chainrings": [30, 30], "sprockets": [15]})
rejects({"chainrings": [30], "sprockets": [0]})
rejects({"chainrings": [30], "sprockets": [15], "cadence_rpm": 60})

print("Sample and edge cases passed.")


def check_duplicate_combinations():
    import json
    from pathlib import Path
    import subprocess
    import sys
    from tempfile import TemporaryDirectory

    folder = Path(__file__).resolve().parent
    data = json.loads((folder / "sample.json").read_text(encoding="utf-8"))
    data["chainrings"] = [20, 40]
    data["sprockets"] = [10, 20]
    with TemporaryDirectory() as temp:
        path = Path(temp) / "case.json"
        path.write_text(json.dumps(data), encoding="utf-8-sig")
        result = subprocess.run([sys.executable, "app.py", str(path), "--json"], cwd=folder,
                                check=True, capture_output=True, timeout=30)
        report = json.loads(result.stdout)
        assert report["duplicate_combinations"] == 1, report


check_duplicate_combinations()
