"""Constants for the SkyWatch integration."""

from __future__ import annotations

from datetime import timedelta
from typing import Final

DOMAIN: Final = "skywatch"

# EUMETView GeoServer WMS endpoint (anonymous, no token required).
WMS_BASE_URL: Final = "https://view.eumetsat.int/geoserver/ows"
WMS_VERSION: Final = "1.3.0"
# WMS 1.3.0 with EPSG:4326 uses lat,lon axis order.
WMS_CRS: Final = "EPSG:4326"

# Interactive map (Leaflet) view. The viewer opens centred on the Home
# Assistant home location rather than the whole continent, and renders HiDPI
# (retina) tiles so the imagery looks sharp on modern displays.
MAP_DEFAULT_ZOOM: Final = 6
MAP_MAX_ZOOM: Final = 9

# Pixel width of the rendered images. Height is derived per-region from the
# bounding-box aspect ratio so the map is not stretched.
IMAGE_WIDTH: Final = 1024
# Clamp the derived height into a sane range.
IMAGE_MIN_HEIGHT: Final = 256
IMAGE_MAX_HEIGHT: Final = 2048

USER_AGENT: Final = "homeassistant-skywatch"

# Open-Meteo Air Quality API (CAMS-backed, anonymous, no token required).
AIR_QUALITY_URL: Final = "https://air-quality-api.open-meteo.com/v1/air-quality"
AQ_VARIABLES: Final = ["pm10", "pm2_5", "dust", "aerosol_optical_depth"]
# Dust concentration (µg/m³) at/above which the hazard binary sensor turns on.
DUST_HAZARD_THRESHOLD: Final = 50.0

DEFAULT_SCAN_INTERVAL: Final = timedelta(hours=3)
MIN_SCAN_INTERVAL_HOURS: Final = 1
MAX_SCAN_INTERVAL_HOURS: Final = 24

# Config / options keys.
CONF_CONTINENTS: Final = "continents"
CONF_COUNTRIES: Final = "countries"
CONF_LAYERS: Final = "layers"
CONF_SCAN_INTERVAL_HOURS: Final = "scan_interval_hours"

# Curated EUMETView RGB layers (layer id, friendly name). All are centred on the
# 0-degree sub-satellite point so Europe is always in view. Layer ids were taken
# from the live WMS GetCapabilities document.
LAYERS: Final[dict[str, tuple[str, str]]] = {
    "geocolour": ("mtg_fd:rgb_geocolour", "Geo Colour"),
    "natural": ("msg_fes:rgb_natural", "Natural Colour"),
    "natural_enhanced": ("msg_fes:rgb_naturalenhncd", "Natural Colour Enhanced"),
    "dust": ("msg_fes:rgb_dust", "Dust"),
    "airmass": ("msg_fes:rgb_airmass", "Airmass"),
    "convection": ("msg_fes:rgb_convection", "Convection"),
    "ash": ("msg_fes:rgb_ash", "Volcanic Ash"),
    "fog": ("msg_fes:rgb_fog", "Fog / Low Clouds"),
}

# Continent / large-region bounding boxes as (min_lat, min_lon, max_lat, max_lon)
# in EPSG:4326. All lie within the Meteosat 0-degree disc.
CONTINENTS: Final[dict[str, dict[str, object]]] = {
    "europe": {"name": "Europe", "bbox": (30.0, -25.0, 72.0, 45.0)},
    "africa": {"name": "Africa", "bbox": (-38.0, -20.0, 38.0, 55.0)},
    "middle_east": {"name": "Middle East", "bbox": (12.0, 25.0, 42.0, 63.0)},
    "mediterranean": {"name": "Mediterranean", "bbox": (28.0, -10.0, 47.0, 40.0)},
    "north_atlantic": {"name": "North Atlantic", "bbox": (20.0, -60.0, 65.0, 0.0)},
    "full_disc": {"name": "Full Disc", "bbox": (-80.0, -80.0, 80.0, 80.0)},
}

# Country bounding boxes as (min_lat, min_lon, max_lat, max_lon) in EPSG:4326.
COUNTRIES: Final[dict[str, dict[str, object]]] = {
    "romania": {"name": "Romania", "bbox": (43.0, 20.0, 49.0, 30.0)},
    "italy": {"name": "Italy", "bbox": (36.0, 6.0, 47.5, 19.0)},
    "spain": {"name": "Spain", "bbox": (35.0, -10.0, 44.5, 5.0)},
    "france": {"name": "France", "bbox": (41.0, -5.5, 51.5, 9.5)},
    "germany": {"name": "Germany", "bbox": (47.0, 5.5, 55.5, 15.5)},
    "united_kingdom": {"name": "United Kingdom", "bbox": (49.5, -9.0, 61.0, 2.5)},
    "greece": {"name": "Greece", "bbox": (34.5, 19.0, 42.0, 29.0)},
    "turkey": {"name": "Turkey", "bbox": (35.5, 25.5, 43.0, 45.0)},
    "poland": {"name": "Poland", "bbox": (48.5, 14.0, 55.0, 24.5)},
    "portugal": {"name": "Portugal", "bbox": (36.5, -10.0, 42.5, -6.0)},
}

# Merged lookup keyed by region id (continents + countries share one namespace).
REGIONS: Final[dict[str, dict[str, object]]] = {**CONTINENTS, **COUNTRIES}

DEFAULT_CONTINENTS: Final = ["europe"]
DEFAULT_COUNTRIES: Final = ["romania"]
DEFAULT_LAYERS: Final = ["geocolour", "dust"]
