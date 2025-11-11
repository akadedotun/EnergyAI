# EnergyAI

This repository contains a helper script for scheduling compute jobs based on real-time grid cleanliness from [Electricity Maps](https://electricitymaps.com).

## What the script does

`scripts/electricitymap_check.py`:

1. Finds your approximate region automatically (or uses `ELECTRICITYMAP_ZONE` if set).
2. Fetches live carbon intensity data from the Electricity Maps API.
3. Compares the intensity against a clean-energy threshold of 150 gCO₂eq/kWh.
4. Tells you whether to run compute now or delay carbon-heavy processing.

## Usage

```bash
pip install requests
export ELECTRICITYMAP_API_TOKEN=your_api_key
# optionally export ELECTRICITYMAP_ZONE=US-CAL (etc.)
python scripts/electricitymap_check.py
```

If the reported intensity is below the threshold, the script prints `Run compute now`; otherwise, it suggests `Delay job`.

