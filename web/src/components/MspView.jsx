import React, { useEffect, useRef } from 'react';
import mapboxgl from 'mapbox-gl';
import { getKDE, getEmerging } from '../services/api';

mapboxgl.accessToken = import.meta.env.VITE_MAPBOX_TOKEN || '';

export default function MapView() {
const mapRef = useRef(null);
const containerRef = useRef(null);

useEffect(() => {
if (!containerRef.current) return;

text
const map = new mapboxgl.Map({
  container: containerRef.current,
  style: 'mapbox://styles/mapbox/dark-v11',
  center: [-71.06, 42.36],
  zoom: 10
});

map.on('load', async () => {
  const kde = await getKDE();
  const emerging = await getEmerging();

  map.addSource('kde', { type: 'geojson', data: kde });
  map.addLayer({
    id: 'kde-fill',
    type: 'fill',
    source: 'kde',
    paint: {
      'fill-color': [
        'interpolate', ['linear'], ['get', 'level'],
        0, '#2c7fb8',
        1, '#7fcdbb',
        2, '#edf8b1'
      ],
      'fill-opacity': 0.45
    }
  });

  map.addSource('emerging', { type: 'geojson', data: emerging });
  map.addLayer({
    id: 'emerging-line',
    type: 'line',
    source: 'emerging',
    paint: { 'line-color': '#ff5722', 'line-width': 2 }
  });
});

mapRef.current = map;
return () => map.remove();
}, []);

return <div ref={containerRef} style={{ width: '100%', height: '100%' }} />;
}