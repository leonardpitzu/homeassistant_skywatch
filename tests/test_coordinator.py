"""Tests for SkyWatch WMS URL building and coordinator helpers."""

from urllib.parse import parse_qs, urlparse

from custom_components.skywatch.const import (
    IMAGE_WIDTH,
    LAYERS,
    REGIONS,
    WMS_BASE_URL,
    WMS_CRS,
    WMS_VERSION,
)
from custom_components.skywatch.coordinator import (
    ViewData,
    ViewKey,
    _derived_height,
    build_wms_url,
)


def test_view_key_id() -> None:
    """The view id is the region and layer joined by an underscore."""
    assert ViewKey(region="europe", layer="dust").id == "europe_dust"


def test_view_data_defaults() -> None:
    """A fresh ViewData holds no image but a sane default content type."""
    data = ViewData()
    assert data.image is None
    assert data.content_type == "image/png"
    assert data.updated is None


def test_derived_height_preserves_aspect_ratio() -> None:
    """A wider-than-tall bbox yields a height below the image width."""
    bbox = REGIONS["europe"]["bbox"]
    height = _derived_height(bbox)
    assert 256 <= height <= 2048
    assert height < IMAGE_WIDTH


def test_build_wms_url_uses_lat_lon_axis_order() -> None:
    """WMS 1.3.0 + EPSG:4326 expects bbox as min_lat,min_lon,max_lat,max_lon."""
    url = build_wms_url("europe", "geocolour")
    parsed = urlparse(url)
    query = parse_qs(parsed.query)

    assert url.startswith(WMS_BASE_URL)
    assert query["service"] == ["WMS"]
    assert query["version"] == [WMS_VERSION]
    assert query["request"] == ["GetMap"]
    assert query["crs"] == [WMS_CRS]
    assert query["layers"] == [LAYERS["geocolour"][0]]
    assert query["format"] == ["image/png"]

    min_lat, min_lon, max_lat, max_lon = REGIONS["europe"]["bbox"]
    assert query["bbox"] == [f"{min_lat},{min_lon},{max_lat},{max_lon}"]
