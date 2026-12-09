---
name: react-mapping
description: Build, extend and review maps in a React app with MapLibre GL JS (maplibre-gl 5.x) and react-map-gl 8 (`react-map-gl/maplibre`). Covers basemaps (vector, raster, ArcGIS and WMS tiles), the CSP for tiles, glyphs and workers, colours from design-system CSS custom properties, GeoJSON sources and data-driven layers (circle, symbol, line, fill, heatmap, raster), expressions, feature-state hover and selection, global-state filters, clustering, labels and self-hosted glyphs, SDF icons, routes and great-circle lines, Turf geometry, fitting bounds, globe projection and high-latitude distortion, view state, MapRef, useMap and custom controls, popups, keyboard and screen-reader access, localised map UI, Next.js, performance, and e2e tests for maps. Use it whenever you add, change or review a map, a map layer, a legend, a map popup or a page that shows places, routes or coverage on a map, or choose between DOM markers and WebGL layers. Includes an offline lookup and style validator.
---

# React mapping (MapLibre + react-map-gl)

**MapLibre GL JS** (`maplibre-gl` 5.x: WebGL, MapLibre style spec v8) through **react-map-gl 8**
(`import … from "react-map-gl/maplibre"`, which re-exports `@vis.gl/react-maplibre`). Never import `"react-map-gl"`
bare or `/mapbox` for a MapLibre map.

Docs: https://maplibre.org/maplibre-gl-js/docs/ (API, examples), https://maplibre.org/maplibre-style-spec/ (style
spec, expressions), https://visgl.github.io/react-map-gl/docs (React wrapper), https://turfjs.org/docs (Turf).
**The docs track the newest release** (MapLibre 6 by now); check every API against the installed package first.

**Source of truth, in order:** (1) the installed packages, through `scripts/map-lookup.mjs` and
`node_modules/maplibre-gl/dist/maplibre-gl.d.ts`, `node_modules/@vis.gl/react-maplibre/src/`; (2) the docs sites;
(3) these references (written against maplibre-gl 5.24.0, react-map-gl 8.1.3, style spec 24.10.0, Turf 7.4.0;
November 2026).

**Start by finding what the app already has**: an existing map component, a shared style builder, a locale map for
MapLibre's UI strings, a colour helper, the CSP. Extend those rather than starting a parallel map.

## Rules (every time)

1. **Layers for data, markers for a few interactive things.** Points, lines and polygons from your data go in a
   GeoJSON `<Source>` with `<Layer>`s (WebGL, data-driven, cheap at any count). A DOM `<Marker>` is for a handful of
   things that need HTML (a draggable pin, a rich badge). Don't render a list of places as a list of markers.
2. **Every map has a non-map way to the same content.** Canvas features can't be tabbed to or read by a screen
   reader. Pair a layer-drawn map with a list or table of the same features (links, names, status), and make map
   selection and list selection the same state (`references/recipes.md` §Accessible layer map). A map without a list
   needs a link, table or text nearby that gives the same content.
3. **Colours from the design system, resolved in the browser.** Paint properties can't take `var()`: read the CSS
   custom property with `getComputedStyle(document.documentElement).getPropertyValue("--…")` after mount
   (`references/recipes.md` §Design-token colours), never hard-code hex. Never colour alone: pair colour with shape,
   dash, icon, label or the legend's text.
4. **Only hosts the CSP allows.** If the app has a Content Security Policy, tile hosts loaded as images need
   `img-src`; glyphs, sprites, GeoJSON URLs and vector tiles load with `fetch` and need `connect-src`; MapLibre's
   worker needs `worker-src blob:` (or `workerUrl` with a self-hosted CSP worker). A new tile, glyph or sprite host
   means changing the CSP in the same change. Prefer self-hosting static assets (glyphs, sprites, icons).
5. **Localise the map UI.** Every MapLibre UI string a control shows goes through the `locale` prop
   (`map-lookup.mjs locale` lists the keys). Basemap labels follow the page language where the basemap offers it;
   feature labels come from your data or the app's translations.
6. **Text on the map needs glyphs.** A `symbol` layer with `text-field` draws nothing without a `glyphs` URL in the
   style (`references/style-spec.md` §Labels).
7. **Don't fight the wrapper.** Change sources, layers, filters, paint and style through props; react-map-gl diffs
   them. `MapRef` deliberately leaves out `setStyle`, `addLayer`, `setFilter`, `setPaintProperty`… Use
   `mapRef.current.getMap()` only for what props can't do (`setFeatureState`, `setGlobalStateProperty`,
   `getSource(id).getClusterExpansionZoom`) (`references/react-maplibre.md`).
8. **Stable objects into props.** `mapStyle`, `locale`, GeoJSON `data`, `paint`, `layout`, `filter`: memoise them
   (`useMemo`) or hoist them. A new `mapStyle` object diffs the whole style; new GeoJSON calls `setData`.
9. **Uncontrolled camera by default.** `initialViewState` (with `bounds` + `fitBoundsOptions` to frame data) and
   imperative `fitBounds`/`flyTo` on the ref. Controlled `viewState`/`onMove` only when React must drive or mirror the
   camera (a URL-synced map, two linked maps).
10. **Mind the projection.** Web Mercator inflates areas about 5× at 63° latitude and 50× at 82°, and straight lines
    aren't shortest paths. Draw long routes as great-circle lines, and consider `projection={{ type: "globe" }}` for
    overviews of large or high-latitude areas (`references/recipes.md` §Routes, §Globe).
11. **Client only, and sized.** Map components are client components (`"use client"` in Next.js), render after
    hydration and need a parent with a height (e.g. `min(<height>px, 70vh)`). Keep `cooperativeGestures` on maps
    that sit inside a scrolling page.
12. **Look before you claim it's done.** `map-lookup.mjs validate` on any style JSON you write, then the page in the
    dev server in every supported language: empty data, one feature, many features, keyboard only, at 320px, at 200%
    zoom, the browser console (MapLibre logs bad expressions and missing images there, not as page errors), and the
    e2e spec that covers the page. Say what you checked.

## Workflow for a map change

1. **What question does the map answer?** Where things are, what's near what, what moved where, how much is where.
   That picks the geometry and layer type (`references/recipes.md` §Which layer?).
2. **Data**: a server query returning plain rows → a GeoJSON `FeatureCollection` built in the page or a client
   component, with stable `id`s (`promoteId`) and only the properties the style and popup need.
3. **Style**: layer type, paint and layout from `map-lookup.mjs props <type>`, expressions from
   `map-lookup.mjs expressions`, colours from design tokens.
4. **Interaction**: `interactiveLayerIds` + `onClick`/`onMouseMove` → `event.features`; selection and hover through
   feature-state; filters through `filter` props or global state.
5. **Access and language**: the companion list, keyboard path, legend text, `locale` strings, translated labels.
6. **Check** (rule 12).

## Lookup script

Offline; reads the packages installed in the project. Run from the project root (needs Node.js); adjust the path
to wherever this skill is installed.

```
node <skill-dir>/scripts/map-lookup.mjs <command> [args]
  version                     installed maplibre-gl, react-map-gl, @vis.gl/react-maplibre, style spec
  layers                      layer types and what each is for
  props <layer-type> [filter] paint/layout properties: type, default, data-driven, feature-state support, enums
                              props circle · props symbol text- · props line dash
  source <type>               source options (geojson, raster, vector, raster-dem, image)
  expressions [filter]        expression operators in the installed spec, by group
  root                        top-level style properties (state, glyphs, sprite, projection…)
  locale [--from <file>]...   MapLibre UI string keys; with --from, marks the keys found in that file
                              (your locale map or messages JSON)
  validate [--csp <file>] [--allow <host,…>] <file.json>...
                              style or {sources, layers} fragment: spec errors, text without glyphs,
                              hard-coded colours; with --csp/--allow, hosts the CSP would block
```

## Cheat sheet

```tsx
"use client";
import { Map, Source, Layer, Popup, NavigationControl, ScaleControl, type MapRef,
  type MapLayerMouseEvent } from "react-map-gl/maplibre";
import type { FeatureCollection, Point } from "geojson";  // types come with maplibre-gl

<Map
  ref={mapRef}
  initialViewState={{ bounds: [[w, s], [e, n]], fitBoundsOptions: { padding: 40, maxZoom: 10 } }}
  mapStyle={mapStyle}                 // memoised (a style URL or a style object)
  locale={mapLocale}                  // memoised; translated MapLibre UI strings
  cooperativeGestures
  interactiveLayerIds={["places-circle"]}
  cursor={hoverId != null ? "pointer" : undefined}
  onClick={(e: MapLayerMouseEvent) => select(e.features?.[0]?.id)}
  style={{ width: "100%", height: "100%" }}
>
  <Source id="places" type="geojson" data={places} promoteId="id">
    <Layer id="places-circle" type="circle" paint={{
      "circle-radius": ["case", ["boolean", ["feature-state", "selected"], false], 9, 6],
      "circle-color": ["match", ["get", "kind"], "site", colors.site, "depot", colors.depot, colors.other],
      "circle-stroke-width": 2, "circle-stroke-color": colors.ring }} />
  </Source>
  <NavigationControl position="top-right" />
  <ScaleControl unit="metric" position="bottom-left" />
</Map>
```

**Expressions** `["get","kind"]` · `["match", input, v1, out1, v2, out2, fallback]` · `["case", cond, out, …,
fallback]` · `["step", ["get","n"], small, 10, mid, 100, big]` · `["interpolate", ["linear"], ["zoom"], 4, 3, 10, 8]` ·
`["feature-state","hover"]` (paint only, not filters or layout) · `["global-state","period"]` (filters, layout, paint).
**Imperative** `mapRef.current?.fitBounds(bbox, { padding: 40, maxZoom: 10 })` ·
`getMap().setFeatureState({ source: "places", id }, { selected: true })` ·
`await (getMap().getSource("places") as GeoJSONSource).getClusterExpansionZoom(clusterId)` (a Promise in 5.x).
**Order** layers render in JSX order within the style; `beforeId="…"` to slot one under another.

## Review checklist (any map change)

- [ ] Data in a GeoJSON source and layers; markers only where HTML is needed; `promoteId` or feature `id`s set
- [ ] A list or table carries the same content, and selection is shared; keyboard path works; focus visible
- [ ] Colours from design tokens; no colour-only meaning; legend has text; contrast against the basemap checked
- [ ] No new host, or the CSP updated in the same change; static assets self-hosted where possible
- [ ] Map UI strings translated in every supported language; basemap labels follow the locale where possible
- [ ] Text layers have glyphs; `validate` passes on any style JSON
- [ ] Style, locale, data, paint, layout, filter objects stable between renders
- [ ] Camera: uncontrolled unless there's a reason; fits the data, sensible single-feature zoom
- [ ] Long routes as great circles; projection considered for wide or high-latitude views
- [ ] Checked in the dev server: every language, empty data, one feature, many features, 320px, 200% zoom, console
      clean, e2e spec updated (canvas features aren't DOM: test through the companion list)

## References (read the one you need)

| File | Read when |
| --- | --- |
| `references/react-maplibre.md` | the React wrapper: Map props, controlled vs uncontrolled, Source/Layer diffing, events and `interactiveLayerIds`, MapRef and what it hides, `useMap`/`MapProvider`, `useControl` and custom controls, Marker, Popup, `reuseMaps`, globals and CSP, Next.js |
| `references/style-spec.md` | MapLibre itself: sources (GeoJSON options, clustering, raster and ArcGIS/WMS overlays), basemaps, layer types, expressions, feature-state, global state, **labels and glyphs**, icons and SDF images, projection, querying, performance |
| `references/recipes.md` | worked patterns: **accessible layer map**, token colours, hover and selection, clustering co-located places, **routes and great circles**, graduated symbols, shapes and rotated icons, overlays, filters with global state, legends, globe overview, picking a coordinate, **Turf** quirks, common weaknesses of first maps, e2e testing |
