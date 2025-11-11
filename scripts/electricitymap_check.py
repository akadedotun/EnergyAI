#!/usr/bin/env python3
"""Check live carbon intensity from Electricity Maps and suggest compute timing."""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, Optional

import requests

API_URL = "https://api.electricitymap.org/v3/carbon-intensity/latest"
THRESHOLD_G_CO2_PER_KWH = 150.0
IPINFO_URL = "https://ipinfo.io/json"


class ElectricityMapError(RuntimeError):
    """Raised when fetching data from Electricity Maps fails."""


def infer_zone() -> str:
    """Infer the Electricity Maps zone from env var or current IP location."""
    zone = os.getenv("ELECTRICITYMAP_ZONE")
    if zone:
        return zone

    try:
        resp = requests.get(IPINFO_URL, timeout=5)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise ElectricityMapError(
            "Failed to infer zone automatically; set ELECTRICITYMAP_ZONE."
        ) from exc

    data: Dict[str, Any] = resp.json()
    zone = data.get("country")
    if not zone:
        raise ElectricityMapError(
            "Unable to determine zone from IP lookup; set ELECTRICITYMAP_ZONE."
        )
    return zone


def fetch_carbon_intensity(api_token: str, zone: str) -> float:
    """Fetch the latest carbon intensity for a zone."""
    headers = {"Authorization": f"Bearer {api_token}"}
    params = {"zone": zone}

    try:
        resp = requests.get(API_URL, headers=headers, params=params, timeout=10)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise ElectricityMapError(f"API request failed for zone '{zone}'.") from exc

    payload: Dict[str, Any] = resp.json()
    carbon_intensity: Optional[Any] = payload.get("carbonIntensity")

    if isinstance(carbon_intensity, dict):
        value = carbon_intensity.get("value")
    else:
        value = carbon_intensity

    if value is None:
        raise ElectricityMapError("Response missing carbon intensity value.")

    return float(value)


def main() -> int:
    api_token = os.getenv("ELECTRICITYMAP_API_TOKEN")
    if not api_token:
        print(
            "Set the ELECTRICITYMAP_API_TOKEN environment variable with your API key.",
            file=sys.stderr,
        )
        return 1

    try:
        zone = infer_zone()
        intensity = fetch_carbon_intensity(api_token, zone)
    except ElectricityMapError as exc:
        print(exc, file=sys.stderr)
        return 1

    print(f"Carbon intensity in {zone}: {intensity:.1f} gCO2eq/kWh")
    if intensity < THRESHOLD_G_CO2_PER_KWH:
        print("Run compute now")
    else:
        print("Delay job")
    return 0


if __name__ == "__main__":
    sys.exit(main())

