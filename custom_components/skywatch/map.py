"""Interactive pan/zoom map view for SkyWatch.

Serves a self-contained Leaflet page that tiles EUMETView's WMS endpoint
directly (the public GetMap service), so the dashboard can pan and zoom the live
satellite imagery without any WMTS dependency or external hosting. The viewer
opens centred on the Home Assistant home location and requests HiDPI tiles for a
sharper image. Embed it with an `iframe` card pointing at `/api/skywatch/map`.
"""

from __future__ import annotations

import json

from homeassistant.components.http import HomeAssistantView

from .const import (
    LAYERS,
    MAP_DEFAULT_ZOOM,
    MAP_MAX_ZOOM,
    REGIONS,
    WMS_BASE_URL,
    WMS_VERSION,
)


class SkyWatchMapView(HomeAssistantView):
    """Serve the Leaflet pan/zoom viewer."""

    url = "/api/skywatch/map"
    name = "api:skywatch:map"
    requires_auth = False

    def __init__(
        self,
        layers: list[str],
        regions: list[str],
        latitude: float | None = None,
        longitude: float | None = None,
    ) -> None:
        """Capture the configured layers, regions and home location."""
        self._layers = layers or list(LAYERS)
        self._regions = regions or list(REGIONS)
        self._latitude = latitude
        self._longitude = longitude

    async def get(self, request):
        """Return the viewer HTML."""
        from aiohttp import web

        return web.Response(text=self._render(), content_type="text/html")

    def _render(self) -> str:
        """Build the self-contained Leaflet HTML."""
        layers = [
            {"id": LAYERS[key][0], "name": LAYERS[key][1]}
            for key in self._layers
            if key in LAYERS
        ]
        first_region = next((r for r in self._regions if r in REGIONS), "europe")
        min_lat, min_lon, max_lat, max_lon = REGIONS[first_region]["bbox"]  # type: ignore[misc]
        if self._latitude is not None and self._longitude is not None:
            center = [self._latitude, self._longitude]
        else:
            center = [(min_lat + max_lat) / 2, (min_lon + max_lon) / 2]
        config = json.dumps(
            {
                "base": WMS_BASE_URL,
                "version": WMS_VERSION,
                "layers": layers,
                "center": center,
                "zoom": MAP_DEFAULT_ZOOM,
                "maxZoom": MAP_MAX_ZOOM,
            }
        )
        return _HTML_TEMPLATE.replace("__CONFIG__", config)


_HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>SkyWatch</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<style>
  html, body, #map { height: 100%; margin: 0; background: #000; }
</style>
</head>
<body>
<div id="map"></div>
<script>
  const cfg = __CONFIG__;
  const map = L.map('map', { worldCopyJump: true, maxZoom: cfg.maxZoom });
  map.setView(cfg.center, cfg.zoom);
  const baseLayers = {};
  cfg.layers.forEach((layer, i) => {
    const wms = L.tileLayer.wms(cfg.base, {
      layers: layer.id,
      format: 'image/png',
      transparent: false,
      version: cfg.version,
      detectRetina: true,
      maxZoom: cfg.maxZoom,
    });
    baseLayers[layer.name] = wms;
    if (i === 0) wms.addTo(map);
  });
  L.control.layers(baseLayers, null, { collapsed: false }).addTo(map);
  L.circleMarker(cfg.center, {
    radius: 6, color: '#fff', weight: 2, fillColor: '#1e88e5', fillOpacity: 0.9,
  }).addTo(map);
</script>
</body>
</html>
"""
