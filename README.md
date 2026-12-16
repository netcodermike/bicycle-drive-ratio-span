# Bicycle Drive Ratio Span

Compare gear ratios, ratio jumps, and duplicate combinations for a synthetic multi-ring bicycle setup.

![Terminal capture of the synthetic sample](docs/demo.webp)

## Run

Use Python 3.11 or later. From the project directory, run the sample and its checks.

```sh
python app.py sample.json
python check.py
```

Add the `--json` option for structured output.

## Input and interpretation

Provide distinct tooth counts for your chainrings and sprockets. Ratios are exact fractions of chainring teeth over sprocket teeth. Equivalent tooth pairs share one row. The jump is relative to the preceding distinct ratio, after sorting from lowest to highest. The range is the highest ratio divided by the lowest, expressed as a percentage.

An optional positive wheel circumference gives metres travelled per crank turn. Add a nonnegative cadence to compute steady-state speed from that circumference. Any mechanical combination present in the input is included for comparison.

## Additional JSON output

Counts gear combinations that duplicate another exact ratio. Look for `duplicate_combinations` in the JSON report. Input files can include a UTF-8 byte order mark.
