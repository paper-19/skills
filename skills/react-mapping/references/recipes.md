# Recipes

Patterns that use more of MapLibre while keeping the basics right (design tokens, translated UI, keyboard and
screen-reader access, CSP). Code is a starting point: check APIs with `map-lookup.mjs`, adapt names to the app's own
components (buttons, checkboxes, links, swatches, i18n), and run the page.

## Which layer?

| Question the map answers | Geometry | Layer(s) |
| --- | --- | --- |
| Where are our places (sites, depots, offices, stops)? | points | `circle` (+ `symbol` labels); shape per kind with SDF icons |
| How much is where (stock, people, visits)? | points | `circle` with radius by value (`interpolate`), or a `symbol` count |
| Where did activity happen, over time? | many points | `heatmap` at low zoom → `circle` at high zoom |
| Where did things travel (flights, shipments)? | lines | `line` great circles; dashed planned, solid done; width by count |
| Which way does something point (a runway, a wind, a camera)? | point + angle | `symbol` with a rotated SDF bar (`icon-rotate`) |
| Which grid square / map sheet? | reference grid | `raster` overlay from a WMS or ArcGIS `export` endpoint |
| What's near this place? | point + context | focused feature on top, neighbours faded beneath |
| Pick a coordinate | one point | draggable `<Marker>` + number fields |

## 1. Design-token colours for paint

Paint properties take colour strings, not `var(--…)`. Resolve the custom properties in the browser, once.

```ts
// Module scope: a stable object, so the memo below runs once. Use your design system's token names.
const COLORS = {
  site: "--color-accent-600",
  depot: "--color-danger-600",
  office: "--color-success-700",
  other: "--color-info-500",
  ring: "--color-bg-surface",
  focus: "--color-focus",
} as const satisfies Record<string, `--${string}`>;

const cssVar = (name: string) =>
  getComputedStyle(document.documentElement).getPropertyValue(name).trim();

const subscribeNever = () => () => {};

function useResolvedColors<T extends Record<string, `--${string}`>>(tokens: T) {
  const inBrowser = useSyncExternalStore(subscribeNever, () => true, () => false);
  return useMemo(
    () => (inBrowser
      ? (Object.fromEntries(Object.entries(tokens).map(([k, v]) => [k, cssVar(v)])) as Record<keyof T, string>)
      : null),
    [inBrowser, tokens],
  );
}
// Render data layers only when colors !== null.
```

Use the same tokens for the legend (`background: var(${COLORS.site})`), so map and legend can't drift. If the app
switches themes at runtime, re-resolve on the theme change (add the theme to the memo's dependencies).

## 2. Accessible layer map (the pattern to build on)

Layers draw; a list beside the map is the keyboard and screen-reader path; selection is one piece of React state
shared by both.

```tsx
"use client";
type Place = { id: string; lon: number; lat: number; label: string; kind: string; href?: string };

function PlacesMap({ places, mapStyle, mapLocale }: { places: Place[]; mapStyle: StyleSpecification | string;
                                                      mapLocale: Record<string, string> }) {
  const mapRef = useRef<MapRef>(null);
  const [ready, setReady] = useState(false);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [hoverId, setHoverId] = useState<string | null>(null);
  const colors = useResolvedColors(COLORS);

  const data = useMemo<FeatureCollection<Point>>(() => ({
    type: "FeatureCollection",
    features: places.map((p) => ({
      type: "Feature",
      geometry: { type: "Point", coordinates: [p.lon, p.lat] },
      properties: { id: p.id, kind: p.kind, label: p.label },
    })),
  }), [places]);

  const bounds = useMemo(() => boundsOf(places), [places]);          // [[minLon, minLat], [maxLon, maxLat]] (§14)
  useFeatureFlag(mapRef, ready, "places", hoverId, "hover");          // §3
  useFeatureFlag(mapRef, ready, "places", selectedId, "selected");

  const select = (id: string | null, fly: boolean) => {
    setSelectedId(id);
    const p = places.find((x) => x.id === id);
    if (fly && p) mapRef.current?.easeTo({ center: [p.lon, p.lat], zoom: Math.max(mapRef.current.getZoom(), 7) });
  };

  return (
    <div className="map-with-list">
      <div className="map-frame" style={{ height: "min(480px, 60vh)" }} data-map-ready={ready}>
        <Map
          ref={mapRef}
          initialViewState={{ bounds, fitBoundsOptions: { padding: 40, maxZoom: 10 } }}
          mapStyle={mapStyle}
          locale={mapLocale}
          cooperativeGestures
          interactiveLayerIds={["places-circle"]}
          cursor={hoverId ? "pointer" : undefined}
          onLoad={() => setReady(true)}
          onMouseEnter={(e) => setHoverId(String(e.features?.[0]?.id ?? "") || null)}
          onMouseLeave={() => setHoverId(null)}
          onClick={(e) => select(e.features?.[0] ? String(e.features[0].id) : null, false)}
          style={{ width: "100%", height: "100%" }}
        >
          {colors && (
            <Source id="places" type="geojson" data={data} promoteId="id">
              <Layer id="places-circle" type="circle" paint={{
                "circle-color": ["match", ["get", "kind"],
                  "site", colors.site, "depot", colors.depot, "office", colors.office, colors.other],
                "circle-radius": ["interpolate", ["linear"], ["zoom"], 3, 5, 10, 9],
                "circle-stroke-color": ["case", ["boolean", ["feature-state", "selected"], false], colors.focus, colors.ring],
                "circle-stroke-width": ["case",
                  ["boolean", ["feature-state", "selected"], false], 4,
                  ["boolean", ["feature-state", "hover"], false], 3, 1.5],
              }} />
            </Source>
          )}
          <NavigationControl position="top-right" />
          <ScaleControl position="bottom-left" unit="metric" />
          {/* Popup for the selected place, with focus handling (react-maplibre.md §6), if the page needs one. */}
        </Map>
      </div>
      <ul aria-label={t("placesOnTheMap")} className="map-list">
        {places.map((p) => (
          <li key={p.id}>
            <button type="button" aria-pressed={p.id === selectedId}
                    onClick={() => select(p.id, true)}
                    onMouseEnter={() => setHoverId(p.id)} onMouseLeave={() => setHoverId(null)}>
              <span className="swatch" style={{ background: `var(${COLORS[p.kind as keyof typeof COLORS] ?? COLORS.other})` }} />
              {p.label}
            </button>
            {p.id === selectedId && p.href && <a href={p.href}>{t("open")}</a>}
          </li>
        ))}
      </ul>
    </div>
  );
}
```

- The list is in the tab order; the map isn't required to be. Map clicks select the same row (scroll it into view
  with `scrollIntoView({ block: "nearest" })` in an effect on `selectedId`).
- Hovering a row highlights the point and the reverse: same `hoverId`.
- Announce changes the user didn't directly cause (a filter that hid everything) in a `role="status"` region.
- Where a page already has a table of the same things, link the table instead of adding a list: a row action
  "Show on map", and map selection highlighting the row.
- Shape per kind (SDF icons, §7) instead of colour-only circles when kinds must be told apart without the legend.
- A map that can't start (no WebGL) should say so in text and leave the list usable.

## 3. Hover and selection with feature-state

```ts
function useFeatureFlag(
  mapRef: RefObject<MapRef | null>, ready: boolean, source: string,
  id: string | null, key: "hover" | "selected",
) {
  useEffect(() => {
    const map = mapRef.current;
    if (!ready || !map || id == null || !map.getSource(source)) return;
    map.setFeatureState({ source, id }, { [key]: true });
    return () => {
      if (map.getSource(source)) map.removeFeatureState({ source, id }, key);
    };
  }, [mapRef, ready, source, id, key]);
}
```

Feature-state needs ids: `promoteId: "id"` on the source with the id in `properties.id`. It's paint-only (no
filters). After a style change (e.g. a language switch that swaps basemap labels) the style is replaced and sources
re-added: add `mapStyle` (or a style version bumped in `onStyleData`) to the effect's dependencies if selection must
survive it.

## 4. Co-located places and clustering

When several records share one exact point (things attached to the same place), two fixes:

- **Aggregate per place (preferred for exact co-location)**: one feature per place with counts
  (`sites: 2, depots: 1`) and a list in the popup or the companion list. Draw a circle plus a small count label, or
  a ring per kind. No clustering needed; nothing hides at any zoom.
- **Cluster (for density)**, when many distinct points crowd at overview zooms:

```tsx
<Source id="places" type="geojson" data={data} promoteId="id" cluster clusterRadius={40} clusterMaxZoom={9}
        clusterProperties={{ sites: ["+", ["case", ["==", ["get", "kind"], "site"], 1, 0]] }}>
  <Layer id="clusters" type="circle" filter={["has", "point_count"]} paint={{
    "circle-color": colors.other, "circle-stroke-color": colors.ring, "circle-stroke-width": 2,
    "circle-radius": ["step", ["get", "point_count"], 14, 10, 18, 50, 24] }} />
  <Layer id="cluster-count" type="symbol" filter={["has", "point_count"]}
         layout={{ "text-field": ["get", "point_count_abbreviated"], "text-font": ["Noto Sans Bold"], "text-size": 14 }}
         paint={{ "text-color": colors.ring }} />            {/* needs glyphs: style-spec.md §5 */}
  <Layer id="places-circle" type="circle" filter={["!", ["has", "point_count"]]} paint={{ … }} />
</Source>
```

```ts
onClick={async (e) => {
  const f = e.features?.[0];
  if (f?.layer.id !== "clusters") return …;
  const source = mapRef.current?.getSource("places") as GeoJSONSource | undefined;
  const zoom = await source?.getClusterExpansionZoom(f.properties.cluster_id as number);
  mapRef.current?.easeTo({ center: (f.geometry as Point).coordinates as [number, number], zoom });
}}
```

Points at the exact same coordinates never separate: at `clusterMaxZoom` show `getClusterLeaves` in a popup or
the list instead of zooming. Without glyphs, drop the count label and size the circle by count (and say the count in
the list). MapLibre bundles its own clustering; no need for supercluster.

## 5. Routes and great circles

Straight lines in Mercator are not shortest paths; over long distances and at high latitudes the difference is
obvious. Draw great circles (Turf's `greatCircle`, §14, wrapped in a small helper that flattens the result).

- **Aggregate legs** on the server by unordered origin/destination pair and status (count, last date): one feature
  per leg, `properties: { id, status, count, from, to }`. Hundreds of trips become tens of lines.
- **Layers** on one source, split by `filter`: `done` solid,
  `line-width: ["interpolate", ["linear"], ["get", "count"], 1, 1.5, 20, 6]`; `planned` dashed
  (`line-dasharray: [2, 2]`); `cancelled` hidden by default. Put them under the point layer
  (`beforeId="places-circle"`), `line-cap: "round"`.
- **Direction**: `lineMetrics` + `line-gradient` from a light to a dark token along `["line-progress"]`, or a
  `symbol` layer with `symbol-placement: "line"` and an SDF arrow image. Don't rely on direction in colour alone:
  the list says "A → B".
- **Antimeridian**: lines crossing ±180° need care (§14); if all your data is in one hemisphere's longitudes, say
  so in the helper and skip it.

## 6. Quantities as graduated circles

Size by quantity and colour by state (active, low, retired):
`circle-radius: ["interpolate", ["linear"], ["sqrt", ["get", "amount"]], 0, 4, 20, 18]` (sqrt so area tracks
quantity), `circle-color` by `match` on a server-computed `state`, a hollow look for retired (`circle-opacity: 0`,
stroke only). Legend: three reference circle sizes with their values.

## 7. Shapes and icons per kind (SDF)

Draw white shapes on a canvas once, add them as SDF images, colour them with tokens:

```ts
function addShape(map: maplibregl.Map, id: string, draw: (c: CanvasRenderingContext2D, s: number) => void, size = 32) {
  if (map.hasImage(id)) return;
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = size;
  const c = canvas.getContext("2d")!;
  c.fillStyle = "#fff";
  draw(c, size);
  map.addImage(id, c.getImageData(0, 0, size, size), { sdf: true, pixelRatio: 2 });
}
// onLoad and on "styleimagemissing": triangle, square, circle, diamond, a 4×28 bar (for orientation).
```

```ts
{ type: "symbol", layout: { "icon-image": ["match", ["get", "kind"], "site", "shape-triangle", "depot",
  "shape-square", "shape-circle"], "icon-allow-overlap": true, "icon-size": 0.9 },
  paint: { "icon-color": [...token match...], "icon-halo-color": colors.ring, "icon-halo-width": 1.5 } }
```

`#fff` here is the SDF mask, not a displayed colour; the validator's hex warning only reads style JSON.

SDF icons take one colour each. For multi-colour markers (an icon on a coloured disc, several kinds stacked at one
place), draw one non-SDF image per combination on demand, keyed by its parts.

**Orientation** (a runway, a heading): `"icon-image": "shape-bar"`, `"icon-rotate": ["get", "heading_deg"]`,
`"icon-rotation-alignment": "map"`, `"icon-size"` by length (`interpolate`). Filter out null headings, and show the
bar only from a zoom where it reads (e.g. `minzoom: 7`) unless the map is about one place.

## 8. Reference overlays (WMS / ArcGIS export)

Optional raster layers behind a toggle, off by default. Any WMS `GetMap` or ArcGIS `MapServer/export` endpoint that
can return EPSG:3857 works as tiles (style-spec.md §1):

```tsx
const GRID = "https://example.org/arcgis/rest/services/Grid/MapServer/export";
<Source id="grid" type="raster" tileSize={256} maxzoom={14}
  tiles={[`${GRID}?bbox={bbox-epsg-3857}&bboxSR=3857&imageSR=3857&size=256,256&format=png32&transparent=true&f=image`]}
  attribution={gridAttribution}>
  <Layer id="grid" type="raster" paint={{ "raster-opacity": 0.8 }}
         layout={{ visibility: showGrid ? "visible" : "none" }} beforeId="places-circle" />
</Source>
```

Server-rendered per tile, so slower than cached tiles; fine as an option. Typical uses: map-sheet indexes,
lat/long graticules, administrative boundaries. The host needs `img-src` in the CSP.

## 9. Client-side filters with global state

Filters that change what's queried (a date range over the whole dataset) stay server-driven. For toggles over data
already on the page (kinds, statuses, a slider over a period), use a layer filter on global state instead of
rebuilding the GeoJSON:

```ts
const style = useMemo(() => ({ ...baseStyle, state: { hidden: { default: [] } } }), [baseStyle]);
<Layer id="places-circle" filter={["!", ["in", ["get", "kind"], ["global-state", "hidden"]]]} … />
useEffect(() => { if (ready) mapRef.current?.setGlobalStateProperty("hidden", [...hidden]); }, [ready, hidden]);
```

A plain `filter` prop that depends on React state also works (react-map-gl calls `setFilter`); global state is
better when several layers share the condition. Keep the companion list filtered the same way, from the same state.
When a server-driven filter changes, refit the camera and show an empty-state message (`role="status"`) when nothing
matches.

## 10. Legends

Outside the map (above or beside it) when the map is small; in a custom control (`react-maplibre.md` §5) when it's
large. Each entry: the shape/colour (a swatch, or a small inline SVG of the SDF shape), the text, and what size or
width means for graduated layers. The legend doubles as the layer toggle list (checkboxes in a `<details>` panel
work well on small screens).

## 11. Globe for large or high-latitude overviews

```tsx
<Map projection="globe" … />           // a sphere at low zoom, Mercator when zoomed in
<GlobeControl position="top-right" />   // lets people switch; translate GlobeControl.Enable/Disable in locale
```

Good for continent-wide or polar views (all places, a whole network of routes). Keep Mercator for detail pages.
Check that `fitBounds` framing still looks right on the globe at the zooms you use.

## 12. Picking a coordinate

For forms that take latitude/longitude: keep the two number fields (the accessible, exact input), and add a map
with a draggable `<Marker>` bound to the same form values (`onDragEnd` → set latitude/longitude, rounded to the
precision the database stores, e.g. 6 decimals for `numeric(9,6)`; field changes move the marker). Click on the
map to place it. Validate the same ranges as the database constraints in the form schema.

## 13. Context on detail maps

A single-point map on a detail page shows a pin and nothing around it. Show neighbours (nearest related places,
routes in and out, orientation) faded behind the focused feature (`["case", ["==", ["get", "id"], focusId], 1,
0.4]` on opacity), listed by distance. Frame them with a box around the focus (a Turf `circle` of the radius, then
`bbox`; §14).

## 14. Geometry with Turf

Use the modular packages (`@turf/bbox`, `@turf/circle`, `@turf/distance`, `@turf/great-circle`, `@turf/helpers`)
through one small helper module, not scattered imports. Checked against Turf 7.4.0 docs, READMEs, types and source.

Documented:

- Coordinates are `[longitude, latitude]`. Each package ships CommonJS, ESM and its own types; GeoJSON types come
  from `geojson` (bundled with maplibre-gl via `@types/geojson`).
- `bbox(geojson)` returns `[minX, minY, maxX, maxY]`, and reuses an existing `geojson.bbox` unless `recompute` is set.
- `circle(center, radius, { steps = 64, units = "kilometers" })` returns a polygon.
- `distance(from, to, { units = "kilometers" })` is haversine, on a mean radius of 6371.0088 km.
- `greatCircle(start, end, { npoints = 100, offset = 10 })`: identical ends give `npoints` duplicate coordinates.

Not in the docs; found in the source or by running it:

- `bbox` of an empty collection returns `[Infinity, Infinity, -Infinity, -Infinity]`. Have your `boundsOf` return
  `null` for no data, and handle that (a default view).
- `greatCircle` throws on exactly antipodal points and on `NaN` coordinates, and `circle` throws on a `NaN` center.
  Guard or rely on database constraints (`NOT NULL`, range checks).
- The docs say a line spanning the antimeridian is split into a `MultiLineString`, but that isn't always so:
  `[-179, 70]` to `[179, 71]` splits, `[-170, 70]` to `[170, 70]` stays a `LineString` that jumps across the map, and
  raising `offset` to 30 changed neither. Handle the antimeridian yourself if your data can cross it.
- `greatCircle` coordinates are rounded to 6 decimals (about 0.1 m).
- `circle` longitudes aren't wrapped: near the pole or the antimeridian they go past ±180, so a box there doesn't wrap.
- `circle` can fall just short of the true east and west edges at high latitudes: pad a box built from it (~2%).

Keep:

- **Versions together.** Turf packages pin each other to exact versions, so bump all of them at once to avoid
  duplicate copies. Expect breaking changes between major versions.
- **Licence.** `arc`, used by `@turf/great-circle`, declares BSD in a legacy `licenses` field and ships a GDAL licence
  file. Automated licence scans may flag it.
- **Bundle size.** `bbox`, `distance`, `greatCircle` and `multiPoint` came to 7.9 KB minified (2.9 KB gzipped) in an
  esbuild test.

## 15. Common weaknesses of a first map, and fixes

1. **Every point is a DOM marker.** Same shape for every kind, colour the only difference (a WCAG 1.4.1 risk), no
   hover feedback, no size or state encoding. → circle/symbol layers with shape or icon per kind, feature-state
   hover and selection, a list beside the map.
2. **No lines** where movement is the point. → great-circle route layer by status, dashed planned, solid done,
   width by frequency.
3. **Stacked points** at shared locations. → aggregation per place, or clustering.
4. **No labels on the map.** Users hover or click to learn names. → self-hosted glyphs and a label layer with
   `text-variable-anchor` and collision handling.
5. **Client-only toggles re-render React or re-query the server.** → a `filter` prop or `global-state`.
6. **Mercator at high latitudes or continental scale.** Distorted overview. → globe projection at overview zooms.
7. **No reference overlays** users think in (grids, map sheets, boundaries). → optional raster overlays.
8. **Single-point detail maps** with nothing around. → neighbours faded behind the focus (§13).

## 16. Testing maps (Playwright)

- **Canvas isn't DOM.** Layer-drawn features can't be located; test the companion list or table, which is what
  users rely on without a mouse anyway. That's also why every layer map needs one.
- **Wait for the map**: set `data-map-ready` on the container in `onLoad` (and `data-map-idle` in `onIdle` if a
  test needs tiles drawn), then `await expect(page.locator('[data-map-ready="true"]')).toBeVisible()`.
- **Selection**: click a list row, assert `aria-pressed` and the detail/popup content; a map click can be tested
  with `page.mouse.click` at the projected point when needed, but prefer the list.
- **Rendered features** (only if a test really needs it): in `onIdle`, write
  `queryRenderedFeatures({ layers: [...] }).length` to a `data-rendered-count` attribute.
- Moving from DOM markers to layers breaks tests that assert on `.maplibregl-marker`: update them in the same change.
- **No WebGL**: test the fallback message by launching a context with WebGL disabled.
- WebGL runs in headless Chromium.

## 17. Moving from a DOM-marker map to layers without breaking its users

1. Pull the shared parts (style builder, locale map, colour resolution, geometry helpers) into a small map module,
   so every map component uses them.
2. Build the layer-based component (§2) beside the old one, accepting the same input types so callers can switch
   one at a time.
3. Switch the busiest map first, update its e2e spec, check every language and keyboard use.
4. Keep DOM markers only for maps that really need HTML on the map.
5. Then add new maps (routes, quantities) on the same component and helpers.
