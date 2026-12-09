# react-map-gl 8 with MapLibre

`react-map-gl/maplibre` re-exports `@vis.gl/react-maplibre` 8.1.3. Its source is short and readable:
`node_modules/@vis.gl/react-maplibre/src/` (`components/map.tsx`, `source.ts`, `layer.ts`, `maplibre/maplibre.ts`,
`maplibre/create-ref.ts`). Read it when behaviour surprises you; what follows was read there.

Exports: `Map` (also default), `Marker`, `Popup`, `Source`, `Layer`, `NavigationControl`, `ScaleControl`,
`AttributionControl`, `FullscreenControl`, `GeolocateControl`, `TerrainControl`, `GlobeControl`, `LogoControl`,
`useControl`, `useMap`, `MapProvider`; types `MapProps`, `MapRef`, `SourceProps`, `LayerProps`, `MarkerProps`,
`PopupProps`, `ViewState`, `MapLayerMouseEvent`, `ViewStateChangeEvent`, `MapGeoJSONFeature`, `LngLatBoundsLike`, and
the style-spec types.

## 1. `<Map>`

- **Loads `maplibre-gl` itself** with a dynamic `import()` in an effect, then creates the map. Children render only
  after that, inside `MapContext`. So: client component, no SSR output for the map, children can assume the map.
- **Container**: a `div` with `position: relative; width: 100%; height: 100%` plus your `style`. The parent needs a
  height.
- **Props that set up the map** (any `MapOptions` except `style`, `container`, `bounds`, `fitBoundsOptions`,
  `center`): `cooperativeGestures`, `locale`, `attributionControl` (`false` or `{ compact, customAttribution }`),
  `hash`, `maxTileCacheSize`, `fadeDuration`, `pixelRatio`, `interactive`, `transformRequest`, `validateStyle`,
  `canvasContextAttributes`, `cancelPendingTileRequestsWhileZooming`, `localIdeographFontFamily`… These are read at
  creation; changing them later does nothing unless listed below.
- **Props that update live**: `mapStyle`, `styleDiffing` (default true), `projection`, `light`, `sky`, `terrain`,
  `minZoom`, `maxZoom`, `minPitch`, `maxPitch`, `maxBounds`, `renderWorldCopies`, `cursor`,
  `interactiveLayerIds`, the handler toggles (`scrollZoom`, `boxZoom`, `dragRotate`, `dragPan`, `keyboard`,
  `doubleClickZoom`, `touchZoomRotate`, `touchPitch`), view state (controlled), and every `on…` callback.
- **`mapStyle`** changes call `setStyle(style, { diff: true })`. Layers and sources declared as JSX children are
  re-added after a style change (they listen to `styledata`). Memoise the style object: a fresh object each render
  forces a diff each render. Memoise a built style per locale (`useMemo(() => buildStyle(locale), [locale])`).
- **Global settings** (applied once per page): `workerCount`, `maxParallelImageRequests`, `workerUrl`,
  `RTLTextPlugin`. The default worker runs from a `blob:` URL, so a CSP needs `worker-src blob:`; under a stricter
  CSP set `workerUrl` to a self-hosted copy of `maplibre-gl-csp-worker.js` (from `maplibre-gl/dist/`).
- **`reuseMaps`**: keeps the map instance when the component unmounts and reuses it on the next mount (same style).
  Saves WebGL context creation when switching tabs back and forth. Browsers cap live WebGL contexts (about 16): a
  page with many maps should have one map and switch data, not many maps.
- **`id`** names the map for `useMap()` under a `MapProvider`.

### Camera: uncontrolled (the default to reach for) vs controlled

```tsx
// Uncontrolled: the map owns its camera. React says where to start.
<Map initialViewState={{ bounds: [[-10, 35], [30, 60]], fitBoundsOptions: { padding: 40, maxZoom: 10 } }} />
mapRef.current?.fitBounds(bbox, { padding: 40, maxZoom: 10, duration: 0 });   // later moves, imperatively

// Controlled: React owns it. Every frame of a pan re-renders the component that holds viewState.
const [view, setView] = useState({ longitude: 10, latitude: 50, zoom: 3 });
<Map {...view} onMove={(e) => setView(e.viewState)} />
```

Use controlled only to sync the camera with something (URL, a second map, a slider). Keep the state in a small
component so the rest of the page doesn't re-render while panning. `initialViewState.bounds` is better than
`jumpTo`/`fitBounds` in `onLoad` for the first frame: the map starts framed, no jump. For a single feature use
`longitude`/`latitude`/`zoom` instead (bounds of one point zoom to `maxZoom`).

## 2. `<Source>` and `<Layer>`

```tsx
<Source id="routes" type="geojson" data={routes} promoteId="id" lineMetrics>
  <Layer id="routes-line" type="line" layout={{ "line-cap": "round" }} paint={{ … }} filter={…} beforeId="places-circle" />
  <Layer id="routes-arrow" type="symbol" … />
</Source>
```

- **Ids**: give both explicit, stable ids (you need them for `interactiveLayerIds`, `beforeId`, feature-state,
  `getSource`). Changing a source's `id` or `type`, or a layer's `id` or `type`, after mount throws an assertion:
  remount with a new React `key` instead.
- **Children of `<Source>`** get `source` set to its id. A `<Layer>` outside a `<Source>` must name `source` itself.
- **Updates are diffs**: for GeoJSON, any changed prop calls `source.setData(data)` (keep `data` referentially stable
  when it hasn't changed). For layers: changed `paint`/`layout` keys call `setPaintProperty`/`setLayoutProperty`;
  `filter` → `setFilter`; `minzoom`/`maxzoom` → `setLayerZoomRange`; `beforeId` → `moveLayer`. These are cheap; don't
  remount layers to restyle them.
- **Order**: layers are added in render order on top of the basemap. `beforeId` puts a layer under another one
  (e.g. routes under points). A layer whose `beforeId` doesn't exist yet is added on top.
- **`data` can be a URL** (served from `'self'`, e.g. a route handler returning GeoJSON). The worker fetches it.
  Prefer that for large data that shouldn't sit in the RSC payload.
- **Unmount** removes the source's layers and then the source.

## 3. Events and picking features

```tsx
<Map
  interactiveLayerIds={["places-circle", "routes-line"]}
  onClick={(e) => { const f = e.features?.[0]; … }}               // features under the pointer, top first
  onMouseEnter={(e) => setHover(e.features?.[0]?.id ?? null)}       // synthesised: entering any listed layer
  onMouseLeave={() => setHover(null)}
  onMouseMove={…}
  cursor={hover != null ? "pointer" : undefined}
/>
```

- `e.features` is only filled for layers in `interactiveLayerIds`, on pointer events. Each is a
  `MapGeoJSONFeature`: `id` (from `promoteId` or the feature id), `properties` (flattened: nested objects come back
  as JSON strings), `layer.id`, `source`, and `geometry` (tile-clipped and rounded, don't use it for computation; use
  your own data by id).
- `onMouseEnter`/`onMouseLeave` fire on entering/leaving the listed layers (react-map-gl tracks it), only when
  `interactiveLayerIds` is set.
- Camera events: `onMove`, `onMoveEnd`, `onZoomEnd`… give `e.viewState`. Lifecycle: `onLoad`, `onIdle`
  (everything rendered: good for "fit then announce"), `onError` (log it; a failed tile is an `error` event).
- Clicks on a `<Marker>` reach the map too; stop propagation in the marker's `onClick`
  (`e.originalEvent.stopPropagation()`) if the map's `onClick` would otherwise clear the selection.

## 4. `MapRef`

`ref` on `<Map>` gives a `MapRef`: every public method of the MapLibre `Map`, bound, **except** `setStyle`,
`addSource`, `removeSource`, `addLayer`, `removeLayer`, `setFilter`, `setPaintProperty`, `setLayoutProperty`,
`setLayerZoomRange`, `setLight`, `setTerrain`, `setFog`, `setProjection`, `setMaxBounds`, `setMinZoom`, `setMaxZoom`,
`setMinPitch`, `setMaxPitch`, `setRenderWorldCopies`, `remove`. Those belong to props; calling them through
`getMap()` makes React and the map disagree, and the next render undoes it.

Useful on the ref: `fitBounds`, `flyTo`, `easeTo`, `jumpTo`, `getBounds`, `project`/`unproject`,
`queryRenderedFeatures`, `querySourceFeatures`, `setFeatureState`, `removeFeatureState`, `getFeatureState`,
`setGlobalStateProperty`, `getSource(id)` (then `GeoJSONSource.getClusterExpansionZoom`, `getClusterLeaves`),
`loadImage`, `addImage`, `hasImage`, `getContainer`, `getCanvas`, `resize`, `once("idle")`. `getMap()` returns the
raw `maplibregl.Map` when a type needs it.

The ref is `null` until the map exists (after the dynamic import). Guard every use (`mapRef.current?.`), and act in
`onLoad` or effects that depend on state set in `onLoad`.

## 5. `useMap`, `MapProvider`, `useControl`

- **`useMap()`** inside a child of `<Map>` returns `{ current }`, the parent map's `MapRef`. Use it for components
  that live in the map (a legend that fits bounds, a custom layer component).
- **`MapProvider`** around a tree with `<Map id="overview">` lets any component call `useMap().overview`, e.g. a
  list beside the map that flies to a row. Ids must be unique; `"current"` is reserved.
- **`useControl(onCreate, onAdd?, onRemove?, { position })`** wraps any `IControl` (an object with
  `onAdd(map) → HTMLElement` and `onRemove()`). The control is created once (`onCreate` runs in a `useMemo` with
  `[]`). Pass changing values through refs or `useMap`, not by recreating it. A React-rendered control:

```tsx
function LegendControl({ children }: { children: React.ReactNode }) {
  const [host] = useState(() => document.createElement("div"));
  useControl(() => ({
    onAdd: () => { host.className = "maplibregl-ctrl maplibregl-ctrl-group map-legend"; return host; },
    onRemove: () => host.remove(),
  }), { position: "bottom-right" });
  return createPortal(children, host);
}
```

  Controls sit in MapLibre's corner containers; give them design tokens for background, border and text, and make
  every button keyboard-usable with a visible focus outline (style `.maplibregl-ctrl button:focus-visible` and
  `.maplibregl-marker:focus-visible` with the app's focus ring).

## 6. `<Marker>` and `<Popup>`

- **Marker** props: `longitude`, `latitude`, MapLibre `MarkerOptions` (`color`, `anchor`, `offset`, `draggable`,
  `rotation`, `rotationAlignment`, `pitchAlignment`, `scale`, `subpixelPositioning`, `opacity`, `className`), `style`,
  `onClick`, `onDragStart/onDrag/onDragEnd`, `children` (your own HTML instead of the teardrop), `popup`. Position,
  offset, draggable and rotation update live. The `ref` is the MapLibre `Marker` (`getElement()`).
  Markers are DOM nodes repositioned every frame: fine for tens, slow and noisy for hundreds, and every one is a
  separate tab stop.
- **Draggable marker** is the right tool for picking a coordinate (a new place in a form): `draggable`,
  `onDragEnd={(e) => setLngLat(e.lngLat)}`, plus number fields for exact entry and keyboard users.
- **Popup** props: `longitude`, `latitude`, `PopupOptions` (`anchor`, `offset`, `closeButton`, `closeOnClick`,
  `closeOnMove`, `focusAfterOpen`, `maxWidth`, `className`, `subpixelPositioning`, `padding`), `style`, `onOpen`,
  `onClose`, `children` (rendered by React into the popup). Render it conditionally (`{selected && <Popup …/>}`).
  When popups open from the keyboard, manage focus yourself: `focusAfterOpen={false}`, move focus into the popup's
  first link or button (for a web component, wait until it has rendered its inner element), and return it to the
  opener on close. Translate MapLibre's `Popup.Close` string in `locale`.
- **Accessible DOM markers** (when you do use them): `tabIndex=0` and an `aria-label` on each marker element,
  Enter/Space opens its popup, and a visible focus outline.

## 7. Next.js specifics

- `"use client"` on any file that renders `<Map>`. Pages (server components) query data and pass plain
  props: numbers (convert ORM `numeric`/`decimal` strings with `Number()`), strings, GeoJSON. Don't pass functions or
  class instances.
- Import `maplibre-gl/dist/maplibre-gl.css` once (in the global stylesheet or root layout).
- Code-split heavy maps that aren't above the fold with `next/dynamic(() => import("./RouteMap"), { ssr: false })`;
  `maplibre-gl` is already lazy-loaded by `<Map>`, so the win is your own component code.
- If the React Compiler is on, it memoises components and hooks, but don't rely on it for objects you pass to the
  map: write `useMemo` for style, data and paint objects, so stability is visible in review.
- Hydration: anything derived from CSS custom properties, `window` or the map is client-only. Use the
  `useSyncExternalStore(subscribeNever, () => true, () => false)` pattern (`recipes.md` §1) to render it after
  hydration without a mismatch.
- A map below the fold can be created only near the viewport (an `IntersectionObserver` gate around `<Map>`),
  rendering its list and legend at once; MapLibre and tiles load when it's needed.
- A map that streams in with its own server queries can use a fixed-height placeholder as its Suspense fallback, so
  the layout doesn't jump.
