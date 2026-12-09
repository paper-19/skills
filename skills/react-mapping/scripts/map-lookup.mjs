#!/usr/bin/env node
// Offline lookup for MapLibre GL JS and react-map-gl, read from the packages
// installed in the current project. Run from the project root:
//   node <skill-dir>/scripts/map-lookup.mjs <command> [args]

import { createRequire } from "node:module";
import { readFileSync, existsSync } from "node:fs";
import { resolve } from "node:path";

const require = createRequire(resolve(process.cwd(), "package.json"));

function load(name) {
  try {
    return require(name);
  } catch {
    console.error(
      `Can't load ${name}. Run from the project root after npm ci.`,
    );
    process.exit(1);
  }
}

function pkgVersion(name) {
  // Read from node_modules: some packages don't export their package.json.
  const file = resolve("node_modules", name, "package.json");
  return existsSync(file)
    ? JSON.parse(readFileSync(file, "utf8")).version
    : "(not installed)";
}

const HELP = `map-lookup <command> [args]
  version                     installed maplibre-gl, react-map-gl, @vis.gl/react-maplibre, style spec
  layers                      layer types and what each draws
  props <layer-type> [filter] paint and layout properties of a layer type: value type, default,
                              data-driven or not, feature-state support, enum values
                              e.g. props circle | props symbol text- | props line dash
  source <type>               options of a source type (geojson, raster, vector, raster-dem, image)
  expressions [filter]        expression operators in the installed style spec
  root                        top-level style properties (state, glyphs, sprite, projection, …)
  locale [--from <file>]...   MapLibre UI strings (Map locale keys); with --from, marks the keys
                              found in that file (your locale map, messages JSON…), repeatable
  validate [--csp <file>] [--allow <host,host>] <file.json>...
                              validate a style JSON (or a { sources, layers } fragment) with the
                              installed style spec, plus: text without glyphs, hard-coded colours,
                              and hosts not allowed by the CSP (hosts read from --csp, a file
                              holding the policy, and/or --allow); without either, lists the hosts`;

const spec = () => load("@maplibre/maplibre-gl-style-spec");

function describeProp(name, p) {
  const bits = [p.type];
  if (p.values) {
    const values = Array.isArray(p.values) ? p.values : Object.keys(p.values);
    bits[0] = `enum(${values.join("|")})`;
  }
  if (p.type === "array" && p.value) bits[0] = `array<${p.value}>`;
  if (p.default !== undefined) bits.push(`default ${JSON.stringify(p.default)}`);
  const pt = p["property-type"];
  if (pt) bits.push(pt);
  const params = p.expression?.parameters ?? [];
  if (params.includes("feature-state")) bits.push("feature-state ok");
  if (p.requires?.length) bits.push(`requires ${JSON.stringify(p.requires)}`);
  return `  ${name.padEnd(34)} ${bits.join(" · ")}`;
}

function cmdVersion() {
  for (const name of [
    "maplibre-gl",
    "react-map-gl",
    "@vis.gl/react-maplibre",
    "@maplibre/maplibre-gl-style-spec",
  ]) {
    console.log(`${name.padEnd(36)} ${pkgVersion(name)}`);
  }
  console.log(
    "\nThe docs sites track the newest release; check an API here (props, d.ts) before using it.",
  );
}

const LAYER_USES = {
  fill: "polygons: areas, buffers, grid cells",
  line: "lines: routes, outlines, grids; dashes, gradients (lineMetrics)",
  symbol: "icons and text: labels, rotated icons, cluster counts (text needs glyphs)",
  circle: "points without images: places, clusters",
  heatmap: "point density",
  "fill-extrusion": "3D polygons",
  raster: "raster tiles or images: basemaps, WMS/ArcGIS export overlays",
  hillshade: "relief from a raster-dem source",
  "color-relief": "elevation colour ramp from a raster-dem source",
  background: "solid fill under everything",
};

function cmdLayers() {
  const { latest } = spec();
  for (const type of Object.keys(latest.layer.type.values)) {
    console.log(`${type.padEnd(16)} ${LAYER_USES[type] ?? ""}`);
  }
}

function cmdProps(type, filter) {
  if (!type) return console.error("props <layer-type> [filter]");
  const { latest } = spec();
  const paint = latest[`paint_${type}`];
  const layout = latest[`layout_${type}`];
  if (!paint && !layout) {
    console.error(`Unknown layer type ${type}. See: layers`);
    process.exit(1);
  }
  const match = (n) => !filter || n.includes(filter);
  for (const [label, group] of [
    ["layout", layout],
    ["paint", paint],
  ]) {
    if (!group) continue;
    const names = Object.keys(group).filter(match);
    if (!names.length) continue;
    console.log(`${label}:`);
    for (const n of names) console.log(describeProp(n, group[n]));
  }
}

function cmdSource(type) {
  const { latest } = spec();
  const key = type === "vector" ? "source_vector" : `source_${type}`;
  const group = latest[key];
  if (!group) {
    console.error(
      `Unknown source type ${type}: geojson, vector, raster, raster-dem, image, video`,
    );
    process.exit(1);
  }
  for (const [n, p] of Object.entries(group)) {
    if (n === "*") continue;
    console.log(describeProp(n, p));
  }
}

function cmdExpressions(filter) {
  const ops = load("@maplibre/maplibre-gl-style-spec/dist/latest.json")
    .expression_name.values;
  const byGroup = new Map();
  for (const [op, info] of Object.entries(ops)) {
    if (filter && !op.includes(filter) && !(info.group ?? "").toLowerCase().includes(filter))
      continue;
    const g = info.group ?? "Other";
    if (!byGroup.has(g)) byGroup.set(g, []);
    byGroup.get(g).push(op);
  }
  for (const [g, list] of byGroup) console.log(`${g}: ${list.join("  ")}`);
}

function cmdRoot() {
  const { latest } = spec();
  for (const [n, p] of Object.entries(latest.$root)) {
    console.log(describeProp(n, p).replace(/ · default .*/, ""));
  }
  console.log(
    "\nNote: font-faces validates in the style spec but maplibre-gl 5.x doesn't render with it; use glyphs.",
  );
}

// Pull repeatable "--flag value" options out of an argument list.
function takeOption(args, flag) {
  const values = [];
  for (let i = args.indexOf(flag); i !== -1; i = args.indexOf(flag)) {
    if (i + 1 >= args.length) {
      console.error(`${flag} needs a value`);
      process.exit(1);
    }
    values.push(args[i + 1]);
    args.splice(i, 2);
  }
  return values;
}

function readOrFail(file) {
  if (!existsSync(file)) {
    console.error(`No such file: ${file}`);
    process.exit(1);
  }
  return readFileSync(file, "utf8");
}

function cmdLocale(args) {
  const sources = takeOption(args, "--from");
  const dts = readFileSync(
    require.resolve("maplibre-gl/dist/maplibre-gl.d.ts"),
    "utf8",
  );
  const block = /declare const defaultLocale: \{([\s\S]*?)\};/.exec(dts)?.[1] ?? "";
  const keys = [...block.matchAll(/"([^"]+)": string;/g)].map((m) => m[1]);
  const passed = new Set();
  for (const file of sources) {
    for (const m of readOrFail(file).matchAll(/["'`]([A-Za-z]+\.[A-Za-z]+)["'`]/g)) passed.add(m[1]);
  }
  for (const k of keys) {
    console.log(sources.length ? `${passed.has(k) ? "✓" : " "} ${k}` : k);
  }
  if (sources.length)
    console.log(
      `\n✓ = found in ${sources.join(", ")}. A control you add needs its keys translated.`,
    );
  else console.log("\nPass --from <file> to mark the keys your locale map already translates.");
}

// Hosts a CSP allows, read from a file holding the policy (a header config, middleware, meta tag…).
function cspHosts(file) {
  return [...readOrFail(file).matchAll(/https?:\/\/([a-z0-9.*-]+)/gi)].map((m) => m[1].toLowerCase());
}

function hostAllowed(host, allowed) {
  return allowed.some((a) => a === host || (a.startsWith("*.") && host.endsWith(a.slice(1))));
}

function cmdValidate(args) {
  const cspFiles = takeOption(args, "--csp");
  const allowList = takeOption(args, "--allow").flatMap((v) => v.split(",")).map((h) => h.trim().toLowerCase());
  const files = args;
  if (!files.length) return console.error("validate [--csp <file>] [--allow <host,host>] <file.json>...");
  const { validateStyleMin } = spec();
  const checkHosts = cspFiles.length > 0 || allowList.length > 0;
  const allowed = [...allowList, ...cspFiles.flatMap(cspHosts)];
  let problems = 0;
  for (const file of files) {
    let style = JSON.parse(readOrFail(file));
    if (!style.version) style = { version: 8, sources: {}, layers: [], ...style };
    const out = [];
    for (const e of validateStyleMin(style)) out.push(e.message);
    const usesText = style.layers.some((l) => l.layout?.["text-field"] !== undefined);
    if (usesText && !style.glyphs)
      out.push(
        'a layer has "text-field" but the style has no "glyphs": the text will not draw (see references/style-spec.md §Labels)',
      );
    const json = JSON.stringify(style);
    for (const m of json.matchAll(/"(#[0-9a-f]{3,8})"/gi))
      out.push(`hard-coded colour ${m[1]}: resolve a design-token CSS custom property instead`);
    const hosts = new Set(
      [...json.matchAll(/https?:\/\/([a-z0-9.-]+)/gi)].map((m) => m[1].toLowerCase()),
    );
    hosts.delete("localhost");
    if (checkHosts) {
      for (const host of hosts)
        if (!hostAllowed(host, allowed))
          out.push(`${host} is not allowed by the CSP: requests to it will be blocked`);
    }
    problems += out.length;
    console.log(out.length ? `${file}:\n  - ${[...new Set(out)].join("\n  - ")}` : `${file}: ok`);
    if (!checkHosts && hosts.size)
      console.log(`  external hosts (check them against your CSP, or pass --csp/--allow): ${[...hosts].join(", ")}`);
  }
  process.exitCode = problems ? 1 : 0;
}

const [cmd, ...args] = process.argv.slice(2);
switch (cmd) {
  case "version":
    cmdVersion();
    break;
  case "layers":
    cmdLayers();
    break;
  case "props":
    cmdProps(args[0], args[1]);
    break;
  case "source":
    cmdSource(args[0]);
    break;
  case "expressions":
    cmdExpressions(args[0]);
    break;
  case "root":
    cmdRoot();
    break;
  case "locale":
    cmdLocale(args);
    break;
  case "validate":
    cmdValidate(args);
    break;
  default:
    console.log(HELP);
}
