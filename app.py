"""Compare exact drivetrain ratios and the gaps between them."""

from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
import math


def teeth(values, name):
    if not isinstance(values, list) or not values:
        raise ValueError(f"{name} must be a nonempty array of tooth counts")
    if any(type(value) is not int or not 1 <= value <= 200 for value in values):
        raise ValueError(f"{name} tooth counts must be whole numbers from 1 to 200")
    if len(set(values)) != len(values):
        raise ValueError(f"{name} must contain distinct tooth counts")
    return sorted(values)


def measurement(value, name, limit, allow_zero=False):
    if value is None:
        return None
    if type(value) not in (int, float, Decimal):
        raise ValueError(f"{name} must be a number")
    parsed = float(value)
    if not math.isfinite(parsed) or parsed > limit or parsed < 0 or (not allow_zero and parsed == 0):
        raise ValueError(f"{name} must be {'nonnegative' if allow_zero else 'positive'} and at most {limit}")
    return parsed


def compare(document):
    if not isinstance(document, dict):
        raise ValueError("use an object with chainrings and sprockets")
    front = teeth(document.get("chainrings"), "chainrings")
    rear = teeth(document.get("sprockets"), "sprockets")
    wheel = measurement(document.get("wheel_circumference_m"), "wheel_circumference_m", 100)
    cadence = measurement(document.get("cadence_rpm"), "cadence_rpm", 1000, allow_zero=True)
    if cadence is not None and wheel is None:
        raise ValueError("provide wheel_circumference_m when cadence_rpm is given")

    combinations = defaultdict(list)
    for ring in front:
        for sprocket in rear:
            combinations[Fraction(ring, sprocket)].append([ring, sprocket])
    rows = []
    previous = None
    for ratio, gears in sorted(combinations.items()):
        gap = None if previous is None else round(100 * float(ratio / previous - 1), 3)
        rollout = None if wheel is None else wheel * float(ratio)
        speed = None if cadence is None else round(rollout * cadence * .06, 3)
        rows.append({
            "ratio": str(ratio),
            "decimal_ratio": round(float(ratio), 6),
            "combinations": gears,
            "jump_pct": gap,
            "metres_per_crank_turn": None if rollout is None else round(rollout, 3),
            "speed_kmh": speed,
        })
        previous = ratio
    return {
        "combination_count": len(front) * len(rear),
        "distinct_ratios": len(rows),
        "duplicate_combinations": len(front) * len(rear) - len(rows),
        "gear_range_pct": round(100 * float(max(combinations) / min(combinations)), 3),
        "ratios": rows,
    }


def show(result):
    lines = [
        f"{result['combination_count']} combinations · {result['distinct_ratios']} distinct ratios",
        f"Gear range: {result['gear_range_pct']:g}% (highest / lowest)",
        "",
        "Ratio     Tooth pairs                Jump from prior     Speed km/h",
    ]
    for entry in result["ratios"]:
        pairs = ", ".join(f"{front}/{back}" for front, back in entry["combinations"])
        gap = "—" if entry["jump_pct"] is None else f"+{entry['jump_pct']:g}%"
        speed = "—" if entry["speed_kmh"] is None else f"{entry['speed_kmh']:g}"
        lines.append(f"{entry['ratio']:<10}{pairs:<29}{gap:<20}{speed:>7}")
    return "\n".join(lines)


def cli():
    import argparse
    from decimal import DecimalException
    import json
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="path to a JSON input file")
    parser.add_argument("--json", action="store_true", help="write the report as JSON")
    args = parser.parse_args()

    def unique_object(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate JSON key {key}")
            out[key] = value
        return out

    def invalid_number(token):
        raise ValueError(f"invalid JSON number {token}")

    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), parse_float=Decimal,
                          parse_constant=invalid_number, object_pairs_hook=unique_object)
        result = compare(data)
    except (OSError, ValueError, DecimalException, OverflowError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, allow_nan=False) if args.json else show(result))


if __name__ == "__main__":
    cli()
