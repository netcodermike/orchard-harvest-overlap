# Orchard Harvest Overlap

Sweep overlapping inclusive harvest windows to find days over the crew’s estimated load limit.

![Sample run from Orchard Harvest Overlap](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

For each block, enter inclusive ISO dates and an estimated number of bins per active day. The crew limit and each block use the same bin units. An interval exactly at capacity is within the limit. The report splits an over-capacity stretch where the active block set changes and shows the blocks and excess for every span.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.

## Report field `total_excess_bins`

Sum the extra bins beyond daily crew capacity across all overload windows. JSON input supports UTF-8 with or without a byte order mark.
