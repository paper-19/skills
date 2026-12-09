# MapLibre style spec and runtime (5.24)

The style spec is the language for everything drawn: sources hold data, layers draw it, expressions compute
paint/layout/filter values per feature and per zoom. Spec: https://maplibre.org/maplibre-style-spec/. Look up exact
properties with `map-lookup.mjs props <type>` / `source <type>` / `expressions` / `root`: they read the installed
spec, which is what the runtime validates against.

## 1. Sources

### GeoJSON (the one to use for app data)

```ts
{
  type: "geojson",
  data: featureCollection | "/api/…/features.geojson",   // object, or a same-origin URL
  promoteId: "id",          // feature-state and e.features[].id use properties.id (string uuids work)
  // generateId: true,      // or: numeric ids by index (unstable across setData; prefer promoteId)
  cluster: true, clusterRadius: 40, clusterMaxZoom: 12, clusterMinPoints: 2,
  clusterProperties: { sites: ["+", ["case", ["==", ["get", "kind"], "site"], 1, 0]] },
  lineMetrics: true,        // needed for line-gradient and line-progress
  tolerance: 0.375, buffer: 128, maxzoom: 18,
  attribution: "…",
  filter: [...],            // drop features before tiling (cheaper than a layer filter for data never shown)
}
```

- **Coordinates are `[longitude, latitude]`.** Database `numeric`/`decimal` columns often arrive as strings:
  `[Number(lon), Number(lat)]`.
- **Ids**: with `promoteId: "id"`, put the id in `properties.id`. Feature-state, hover and selection key on it.
- **Clustering** adds `cluster: true`, `cluster_id`, `point_count`, `point_count_abbreviated` to cluster features,
  plus any `clusterProperties` aggregates. Leaves keep their properties. `getClusterExpansionZoom(clusterId)` and
  `getClusterLeaves(clusterId, limit, offset)` return Promises in 5.x (callbacks were removed in 3/4).
- **Updates**: react-map-gl calls `setData` when `data` changes. `updateData(diff)` (add/remove/update by id) exists
  for streaming changes when the source has `promoteId`; you'd call it via `getSource`, outside React's props.

### Raster (basemaps and overlays)

```ts
{ type: "raster", tiles: ["https://…/MapServer/tile/{z}/{y}/{x}"], tileSize: 256, minzoom: 0, maxzoom: 17,
  bounds: [west, south, east, north], attribution: "…" }
```

- ArcGIS cached services use `{z}/{y}/{x}` order. `tileSize: 256` for ArcGIS (MapLibre's default is 512).
- **Dynamic services as tiles**: `{bbox-epsg-3857}` in a tile URL is replaced with the tile's Web Mercator bbox, so a
  WMS `GetMap` or an ArcGIS `export` request works as a tiled raster source:
  `…/MapServer/export?bbox={bbox-epsg-3857}&bboxSR=3857&imageSR=3857&size=256,256&format=png32&transparent=true&f=image`.
  Server-rendered per tile: slower than cached tiles, fine for an optional overlay.
- `bounds` (`[west, south, east, north]`) stops requests outside the area your data covers.
- Raster paint: `raster-opacity`, `raster-saturation`, `raster-contrast`, `raster-brightness-min/max`,
  `raster-fade-duration`. Dimming the basemap (`raster-saturation: -0.6`, `raster-opacity: 0.85`) makes data layers
  read better.
- Only EPSG:3857 tiles render. Cached tiles in another projection (e.g. a national Lambert grid such as
  EPSG:3978) can't be used as tiles; the same service's `export` endpoint often can, with `imageSR=3857`.

### Others

`image` (one georeferenced image, four corner coordinates; e.g. a scanned site plan), `vector` (MVT tiles, in
EPSG:3857 only), `raster-dem` (elevation for `hillshade`, `color-relief` and 3D terrain; its host needs the CSP too).

### Basemaps

- **A style URL** (`mapStyle="https://…/style.json"`) is the simplest: a hosted vector style brings its own sources,
  glyphs and sprite (all of whose hosts the CSP must allow). Examples: `https://demotiles.maplibre.org/style.json`
  (demo only), OpenFreeMap (`https://tiles.openfreemap.org/styles/liberty`), commercial providers with a key,
  or a self-hosted PMTiles archive (needs the `pmtiles` protocol package).
- **A style object you build** (a memoised function of the locale) suits raster basemaps and anything you combine:
  `{ version: 8, sources: { base: { type: "raster", tiles: […], tileSize: 256, attribution } }, layers: [{ id:
  "base", type: "raster", source: "base" }] }`. Add `glyphs` (and `sprite`) yourself if you draw text or sprite icons.
- **Labels by language**: some providers offer label layers per language (a separate raster label layer, or a
  vector style where `text-field` can read `["coalesce", ["get", "name:fr"], ["get", "name"]]`). Rebuild the style
  per locale and memoise it.
- **Example, an ArcGIS cached service**: Natural Resources Canada's Canada Base Map,
  `https://maps-cartes.services.geo.ca/server2_serveur2/rest/services/BaseMaps/CBMT_CBCT_GEOM_3857/MapServer/tile/{z}/{y}/{x}`
  (geometry, JPEG, 256px) under `CBMT_TXT_3857` (English labels) or `CBCT_TXT_3857` (French labels) as a second
  raster layer. The same folder has `NTS_SNRC` (map-sheet index) and `Graticule` as dynamic services usable through
  `export` (above); its 3978 caches and its 3978 vector tiles can't be used by MapLibre 5.
- Credit the provider in `attribution` (in every language the page has). Check the provider's usage terms and
  rate limits before shipping.

## 2. Layer types

| Type | Draws | Notes |
| --- | --- | --- |
| `circle` | points as circles | Fastest point layer, no images or glyphs needed. Radius, colour, stroke, opacity all data-driven and feature-state-aware. `circle-sort-key` controls overlap order. |
| `symbol` | icons and/or text at points or along lines | Needs `glyphs` for text, images for icons. Collision detection, placement along lines (`symbol-placement: "line"`), rotation (`icon-rotate`, `text-rotate`). Feature-state only in paint. |
| `line` | lines and polygon outlines | `line-dasharray` (data-driven by properties, not by feature-state; two layers split by `filter` is the robust way to get dashed vs solid), `line-gradient` (needs `lineMetrics`), `line-offset`, `line-cap`/`line-join`. |
| `fill` | polygons | `fill-pattern` for hatching (an image), `fill-outline-color`. Pair with a `line` layer for a real border. |
| `heatmap` | density of points | `heatmap-weight`, `-radius`, `-intensity` (by zoom), `-color` as a ramp over `["heatmap-density"]`. Good for "where did activity happen" over time; useless for individual sites. |
| `raster` | raster sources | Basemap, overlays. |
| `fill-extrusion` | 3D polygons | Not useful here. |
| `hillshade`, `color-relief` | raster-dem | Needs a DEM source. |
| `background` | flat fill | Under a semi-transparent basemap. |

Every layer: `id`, `type`, `source`, `filter`, `minzoom`/`maxzoom`, `layout.visibility` (`"visible"`/`"none"`:
the cheapest show/hide, no re-tiling).

## 3. Expressions

```ts
["get", "kind"]                                        // property
["coalesce", ["get", "name_fr"], ["get", "name"]]     // fallback
["match", ["get", "status"], "FLOWN", flown, "CANCELLED", cancelled, planned]   // switch on a value
["case", ["boolean", ["feature-state", "selected"], false], 10, 6]              // if/else
["step", ["get", "point_count"], 14, 5, 18, 20, 24]   // thresholds: <5 → 14, <20 → 18, else 24
["interpolate", ["linear"], ["zoom"], 3, 2, 9, 7]     // smooth by zoom (zoom must be the input at top level)
["interpolate", ["linear"], ["get", "amount"], 0, 4, 200, 14]                  // graduated size
["all", ["==", ["get", "kind"], "site"], [">=", ["get", "ends_on"], ["global-state", "today"]]]
["in", ["get", "kind"], ["literal", ["site", "depot"]]]                        // membership (literal for arrays)
["concat", ["get", "name"], "\n", ["to-string", ["get", "amount"]]]
["number-format", ["get", "amount"], { locale: "fr-CA", "max-fraction-digits": 0 }]
["format", ["get", "name"], {}, "\n", {}, ["get", "code"], { "font-scale": 0.8 }]
["distance", geojson]   // metres to a geometry (filters/paint), e.g. places within 100 km of another
["within", polygon]     // inside a polygon
```

- **`zoom`** may only appear as the input of a top-level `step`/`interpolate`.
- **`feature-state`** works in **paint** properties only — not in `filter`, not in `layout` (the validator says so).
- **`global-state`** reads a value set on the map. It works in `filter`, `layout` and `paint`. Declare defaults in
  the style root so the first frame is right:
  `state: { period: { default: "current" }, hidden: { default: [] } }` then
  `mapRef.current?.setGlobalStateProperty("period", "upcoming")`. A change re-evaluates the affected layers without
  `setData` or React re-rendering the layers. For a missing value `["to-string", ["global-state", "x"]]` gives `""`.
- **Colours** in expressions are CSS colour strings: resolve design tokens (CSS custom properties) first, and
  build the expression in a `useMemo` that runs after hydration (`recipes.md` §1).
- Type assertions (`["number", …]`, `["string", …]`, `["boolean", x, fallback]`) avoid runtime type errors that only
  show in the console.

## 4. Feature-state

Per-feature, per-source mutable state that paint expressions read. Keyed by source and feature id (`promoteId`).

```ts
const map = mapRef.current;
map?.setFeatureState({ source: "sites", id: hoveredId }, { hover: true });
map?.removeFeatureState({ source: "sites", id: previousId }, "hover");
```

Cheap: no re-tiling, no React render of layers. Survives `setData` for the same ids. Lost when the source is removed
(style change re-adds sources: re-apply selection on `onStyleData` or keep selection in React and re-apply in an
effect). Clustered sources: state applies to leaves only when they're unclustered.

## 5. Labels and glyphs

- A `symbol` layer's `text-field` needs a style `glyphs` URL template: `"…/{fontstack}/{range}.pbf"`, each range a
  256-codepoint SDF glyph file. `text-font` names the font stack folder (default `["Open Sans Regular", "Arial
  Unicode MS Regular"]`, which you likely don't host). Without glyphs the layer silently draws no text (a console error).
- `font-faces` (TTF/WOFF per font, newer spec) validates in style spec 24.10 but maplibre-gl 5.24 doesn't render
  with it. Use glyph PBFs.
- **Self-hosting glyphs**: serve `/<glyph-dir>/{fontstack}/{range}.pbf` as static files (e.g. from `public/`) and
  set `glyphs` to that template. Ready-built ranges come from openmaptiles/fonts (Noto Sans, Open Sans, with their
  OFL licence; ship the licence file beside them). Copy only the ranges your languages need (0-255 and 256-511 cover
  most Latin text; 8192-8447 has punctuation such as dashes and quotes). Don't build glyphs from a web-font subset:
  a character missing from an existing range file is dropped silently.
- A character in a range with no file falls back to the device's font, with a 404 and a console warning.
- `text-font` names are joined into one folder path, so a second font in the stack doesn't work with static files.
  To cover another script (e.g. Canadian Syllabics, ranges 5120-6399), build its ranges with `fontnik` from the
  matching Noto font into the same font-stack folder, and ship its licence. Glyph files stop at U+FFFF, so
  supplementary-plane characters can't be drawn this way.
- Placement: `text-variable-anchor: ["top", "bottom", "left", "right"]` + `text-radial-offset` lets labels move to
  avoid collisions; `text-optional: true` keeps the icon when the text doesn't fit; `symbol-sort-key` decides who wins
  (important kinds before minor ones); `text-halo-color` white + `text-halo-width` 1.5 for legibility over imagery;
  `text-size` interpolated by zoom; `text-max-width` in ems.
- Map labels are decorative for assistive technology (canvas). The companion list carries the names.

## 6. Icons and images

- `mapRef.current.loadImage(url)` → `Promise<{ data }>`, then `addImage(id, data, { sdf: true })`. SVG must be
  rasterised first (draw into a canvas or an `Image` element).
- **SDF icons** (`sdf: true`) are single-colour masks recoloured by `icon-color` (data-driven, feature-state-aware)
  and `icon-halo-*`. One white-on-transparent shape per kind (triangle, square, circle, diamond, bar), coloured
  per feature with design tokens: shape and colour both carry meaning (WCAG 1.4.1).
- Generated icons: `addImage(id, { width, height, data: Uint8Array })` from a canvas draw (`getImageData`). Good for
  shapes without asset files.
- Images must exist before a layer uses them, or MapLibre fires `styleimagemissing` and logs a warning. There's no
  react-map-gl prop for it: `getMap().on("styleimagemissing", (e) => addImage(e.id, …))` in `onLoad`, which also
  covers images dropped by a style change (`setStyle` doesn't keep added images).
- `icon-rotate` + `icon-rotation-alignment: "map"` points an icon by a property: headings
  (`["get", "heading_deg"]`).

## 7. Projection, camera and high latitudes

- `projection={{ type: "globe" }}` (or `"globe"`) on `<Map>`. At low zoom the map is a sphere (true shapes and
  areas, correct great-circle look); MapLibre transitions to Mercator as you zoom in. Raster tiles reproject. A
  `GlobeControl` lets users toggle it (its strings: `GlobeControl.Enable`/`Disable`, add them to your `locale`).
  `"vertical-perspective"` keeps the globe at all zooms.
- Web Mercator distortion: linear scale is `1/cos(lat)`: 2.2× at 63°, 3.5× at 73°, 7.2× at 82° (areas squared).
  Distances in the ScaleControl are correct only at the centre latitude.
- Max latitude in Mercator is 85.05°; data beyond it (the poles) needs the globe.
- `fitBounds(bounds, { padding, maxZoom, duration: 0 })` frames data; `cameraForBounds` computes without moving.
  `maxBounds` stops panning off the area your data covers, but keep it generous.

## 8. Querying

- `queryRenderedFeatures(point | [p1, p2] | undefined, { layers, filter })`: what's drawn on screen now (picking,
  "what's in view" for a list that follows the map).
- `querySourceFeatures(sourceId, { filter })`: features in loaded tiles, drawn or not, possibly duplicated across
  tiles. Prefer your own data in React state for lists; use these only for what's visible.

## 9. Performance

- One GeoJSON source per dataset, many layers on it (circle + label + halo), rather than a source per kind; split
  kinds with `filter`.
- Hide with `layout.visibility` or a `filter`, not by removing layers.
- Keep feature properties small: ids, kind, status, label, the numbers the style uses. Not whole rows.
- Hundreds of DOM markers → circle/symbol layers. Thousands of points → clustering or heatmap at low zoom
  (`maxzoom` on the heatmap, `minzoom` on the points).
- One map per page section. WebGL contexts are limited; `reuseMaps` for tabbed maps.

## 10. Debugging

- MapLibre reports style and expression errors to the **console** and as `error` events, not as exceptions: wire
  `onError` in development, and check the console.
- `map.showTileBoundaries = true`, `map.showCollisionBoxes = true` via `getMap()` in the browser console.
- `map-lookup.mjs validate` on a JSON dump of your style (`JSON.stringify(getMap().getStyle())` copied from the
  console) catches unknown properties, wrong types, feature-state in filters, text without glyphs, hard-coded
  colours and, with `--csp`/`--allow`, hosts the CSP blocks.
