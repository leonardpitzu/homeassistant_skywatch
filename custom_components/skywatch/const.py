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

# Pixel width of the rendered images. Height is derived per-region from the
# bounding-box aspect ratio so the map is not stretched.
IMAGE_WIDTH: Final = 1024
# Clamp the derived height into a sane range.
IMAGE_MIN_HEIGHT: Final = 256
IMAGE_MAX_HEIGHT: Final = 2048

USER_AGENT: Final = "homeassistant-skywatch"

DEFAULT_SCAN_INTERVAL: Final = timedelta(hours=3)
MIN_SCAN_INTERVAL_HOURS: Final = 1
MAX_SCAN_INTERVAL_HOURS: Final = 24

# Config / options keys.
CONF_REGIONS: Final = "regions"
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

# Region bounding boxes as (min_lat, min_lon, max_lat, max_lon) in EPSG:4326.
REGIONS: Final[dict[str, dict[str, object]]] = {
    "europe": {"name": "Europe", "bbox": (30.0, -25.0, 72.0, 45.0)},
    "romania": {"name": "Romania", "bbox": (43.0, 20.0, 49.0, 30.0)},
    "mediterranean": {"name": "Mediterranean", "bbox": (28.0, -10.0, 47.0, 40.0)},
    "full_disc": {"name": "Full Disc", "bbox": (-80.0, -80.0, 80.0, 80.0)},
}

DEFAULT_REGIONS: Final = ["europe", "romania"]
DEFAULT_LAYERS: Final = ["geocolour", "dust"]
