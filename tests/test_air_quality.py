"""Tests for the SkyWatch air-quality coordinator and map view."""

from custom_components.skywatch.air_quality import _current_hour_index, _pick
from custom_components.skywatch.map import SkyWatchMapView


def test_pick_returns_float_or_none() -> None:
    """_pick coerces numeric values and tolerates gaps."""
    hourly = {"dust": [1, 2.5, None]}
    assert _pick(hourly, "dust", 0) == 1.0
    assert _pick(hourly, "dust", 1) == 2.5
    assert _pick(hourly, "dust", 2) is None
    assert _pick(hourly, "dust", 9) is None
    assert _pick(hourly, "missing", 0) is None


def test_current_hour_index_picks_last_past_hour() -> None:
    """The chosen index is the most recent non-future hour."""
    past = "1970-01-01T00:00"
    future = "2999-01-01T00:00"
    assert _current_hour_index([past, past, future]) == 1
    assert _current_hour_index([future, future]) == 0


def test_map_render_centers_on_location() -> None:
    """The viewer HTML centres on the configured coordinates with the layer id."""
    view = SkyWatchMapView(["dust"], ["europe"], latitude=45.65, longitude=25.6)
    html = view._render()
    assert "msg_fes:rgb_dust" in html
    assert "L.tileLayer.wms" in html
    assert "setView" in html
    assert "detectRetina" in html
    assert "45.65" in html
