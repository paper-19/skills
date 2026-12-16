#!/usr/bin/env node
// Answers questions about the GC Design System INSTALLED in this project, from its files in node_modules: the
// components' attributes, slots, events and methods, the design tokens, icon names, colour contrast, and whether
// the GCDS markup in a file is valid. The installed package is the source of truth; the
// skill's references describe a version and can lag behind it. Offline. Run from the project root.
//
//   node <skill-dir>/scripts/gcds-lookup.mjs <command> [args]
//
//   version                 installed @gcds-core/* packages (and deprecated @cdssnc/* ones, and a GCDS newer than the
//                           release the skill's notes were checked against)
//   components [filter]     every component: tag and what it is for
//   props <tag>             attributes (values, default, required), slots, events, methods, component tokens
//   tokens [filter]         --gcds-* custom properties, with var() references resolved      tokens ^--gcds-text-
//   contrast <fg> <bg>      WCAG contrast ratio of two tokens or hex colours                 contrast link-default bg-light
//   icons [filter]          names gcds-icon takes
//   check <file>...         <gcds-…> markup in any text file, and React's <Gcds…> components in .jsx and .tsx
//                           (comments, and code in Markdown, skipped):
//                           unknown tags and attributes, missing required attributes, values outside a component's
//                           list, "false" on a boolean that's already false, invalid JSON values and option/column
//                           shapes, and form structure. What can't be known from the file is listed, not passed
import fs from 'node:fs';
import path from 'node:path';
import {createRequire} from 'node:module';

const root = process.cwd();
const [command, ...args] = process.argv.slice(2);
const filter = args.join(' ');

function fail(message) {
  console.error(message);
  process.exit(1);
}

function usage() {
  const lines = fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n');
  const start = lines.findIndex((line) => line.startsWith('//   node '));
  return lines.slice(start, lines.findIndex((line, i) => i > start && !line.startsWith('//'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n');
}

/** A case-insensitive test from a regular expression, or a substring when it isn't one. */
function matcher(text) {
  if (!text) return () => true;
  try {
    const re = new RegExp(text, 'i');
    return (s) => re.test(s);
  } catch {
    return (s) => s.toLowerCase().includes(text.toLowerCase());
  }
}

/** The directory of an installed package, or undefined. */
function packageDir(name) {
  try {
    return path.dirname(createRequire(path.join(root, 'package.json')).resolve(`${name}/package.json`));
  } catch {
    const dir = path.join(root, 'node_modules', name);
    return fs.existsSync(path.join(dir, 'package.json')) ? dir : undefined;
  }
}

function requirePackage(name) {
  return packageDir(name) ?? fail(`${name} isn't installed here. Run this from the project root, after npm install.`);
}

function packageVersion(name) {
  const dir = packageDir(name);
  return dir && JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8')).version;
}

/** A warning when the project's GCDS is newer than the release the notes were checked against (stated in SKILL.md). */
function driftWarning() {
  const skill = fs.readFileSync(new URL('../SKILL.md', import.meta.url), 'utf8');
  const checked = skill.match(/last checked against GCDS (\d+\.\d+\.\d+)/)?.[1];
  const installed = packageVersion('@gcds-core/components');
  if (!checked || !installed) return undefined;
  const [a, b] = [installed, checked].map((v) => v.split(/[.-]/).slice(0, 3).map(Number));
  const newer = a.map((n, i) => n - b[i]).find((d) => d !== 0) > 0;
  return newer ? `The skill's notes were checked against GCDS ${checked} and you have ${installed}. Trust the package over the notes.` : undefined;
}

// ---- Components, from the Stencil collection the package ships: dist/collection/components/<tag>/<tag>.js

/** The value returned by a component class's `static get <name>() { return … }`, parsed as JSON. */
function staticGetter(source, name, fallback) {
  const at = source.indexOf(`static get ${name}() {`);
  if (at < 0) return fallback;
  const from = source.indexOf('return ', at) + 'return '.length;
  const open = source[from];
  const close = {'{': '}', '[': ']'}[open];
  if (!close) return fallback;
  let depth = 0;
  for (let i = from, quote = null; i < source.length; i++) {
    const c = source[i];
    if (quote) {
      if (c === '\\') i++;
      else if (c === quote) quote = null;
    } else if (c === '"' || c === "'" || c === '`') quote = c;
    else if (c === open) depth++;
    else if (c === close && --depth === 0) {
      try {
        return JSON.parse(source.slice(from, i + 1));
      } catch {
        return fallback;
      }
    }
  }
  return fallback;
}

let componentCache;
function components() {
  if (componentCache) return componentCache;
  const dir = path.join(requirePackage('@gcds-core/components'), 'dist/collection/components');
  componentCache = fs
    .readdirSync(dir)
    .filter((tag) => fs.existsSync(path.join(dir, tag, `${tag}.js`)))
    .sort()
    .map((tag) => {
      const source = fs.readFileSync(path.join(dir, tag, `${tag}.js`), 'utf8');
      // The class's JSDoc: a description, then @tags (a line that starts no tag continues the previous one).
      const jsdoc = source.slice(0, source.indexOf('export class')).match(/\/\*\*([\s\S]*?)\*\//)?.[1] ?? '';
      const parts = [''];
      for (const line of jsdoc.split('\n').map((l) => l.replace(/^\s*\*\s?/, '').trim()).filter(Boolean)) {
        if (line.startsWith('@')) parts.push(line);
        else parts[parts.length - 1] += (parts[parts.length - 1] ? ' ' : '') + line;
      }
      return {
        tag,
        description: parts[0],
        slots: parts.filter((p) => p.startsWith('@slot')).map((p) => p.replace(/^@slot\s+/, '')),
        properties: Object.entries(staticGetter(source, 'properties', {})).map(([name, p]) => ({name, ...p})),
        events: staticGetter(source, 'events', []),
        formAssociated: /static get formAssociated\(\) \{\s*return true;/.test(source),
        methods: Object.entries(staticGetter(source, 'methods', {})).map(([name, m]) => ({name, ...m})),
      };
    });
  return componentCache;
}

const findComponent = (tag) => components().find((c) => c.tag === tag);
const typeOf = (p) => p.complexType?.resolved ?? p.type;

/** The values an attribute is limited to, when its type is a union of string literals; otherwise undefined. */
function allowedValues(p) {
  const members = typeOf(p).split('|').map((m) => m.trim());
  if (!members.every((m) => /^(["'][^"']*["']|undefined)$/.test(m))) return undefined;
  return members.filter((m) => m !== 'undefined').map((m) => m.slice(1, -1));
}

// ---- Tokens, from the :root blocks of dist/gcds/gcds.css (every global, palette and component token).

let tokenCache;
function tokens() {
  if (tokenCache) return tokenCache;
  const css = fs.readFileSync(path.join(requirePackage('@gcds-core/components'), 'dist/gcds/gcds.css'), 'utf8');
  tokenCache = new Map();
  for (const block of css.matchAll(/:root\s*\{([^}]*)\}/g)) {
    for (const m of block[1].matchAll(/(--gcds-[\w-]+)\s*:\s*([^;]+)/g)) tokenCache.set(m[1], m[2].trim());
  }
  return tokenCache;
}

function resolveToken(value, seen = new Set()) {
  return value.replace(/var\((--[\w-]+)(?:,\s*([^)]+))?\)/g, (all, name, fallback) => {
    if (seen.has(name)) return all;
    const next = tokens().get(name);
    return next === undefined ? (fallback ?? all) : resolveToken(next, new Set([...seen, name]));
  });
}

/** [r, g, b] of a hex colour or a token (`link-default`, `gcds-link-default` or `--gcds-link-default`). */
const NAMED_COLOURS = {white: '#ffffff', black: '#000000', grey: '#808080', gray: '#808080'};

function rgb(input) {
  let value = input.trim();
  if (!value.startsWith('#') && !NAMED_COLOURS[value]) {
    const name = value.startsWith('--') ? value : `--gcds-${value.replace(/^gcds-/, '')}`;
    if (!tokens().has(name)) fail(`No token ${name}. Try: tokens ${value}`);
    value = resolveToken(tokens().get(name)).trim();
  }
  value = NAMED_COLOURS[value] ?? value;
  const hex = value.match(/^#([0-9a-f]{3}|[0-9a-f]{6})$/i)?.[1] ?? fail(`${input} is ${value}, not a plain colour.`);
  const full = hex.length === 3 ? [...hex].map((c) => c + c).join('') : hex;
  return [0, 2, 4].map((i) => parseInt(full.slice(i, i + 2), 16));
}

function luminance(colour) {
  const [r, g, b] = colour.map((c) => ((c /= 255) <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

// ---- check: a small scanner for <gcds-…> start tags in HTML and anything that holds it (templates, Markdown), and
// for the React wrappers' <Gcds…> tags.

/** `GcdsDateInput` or `GcdsSrOnly` as the element's tag. */
const kebab = (name) => name.replace(/([a-z0-9])([A-Z])/g, '$1-$2').toLowerCase();

/** Stands for a value the file doesn't settle: a variable, a call, a function. */
const UNKNOWN = Symbol('unknown');

/**
 * The value of a JavaScript literal at the start of `source`: strings, numbers, booleans, null, arrays and objects.
 * Any part that isn't a literal is UNKNOWN, and so is an array or object with a spread.
 */
function literal(source) {
  let i = 0;
  const space = () => {
    i += source.slice(i).match(/^\s*/)[0].length;
  };
  /** Moves past an expression, to the comma or bracket that ends it. */
  const skip = () => {
    for (let depth = 0, quote = null; i < source.length; i++) {
      const c = source[i];
      if (quote) {
        if (c === '\\') i++;
        else if (c === quote) quote = null;
      } else if (c === '"' || c === "'" || c === '`') quote = c;
      else if ('([{'.includes(c)) depth++;
      else if (')]}'.includes(c)) {
        if (depth-- === 0) return;
      } else if (c === ',' && depth === 0) return;
    }
  };
  const value = () => {
    space();
    const from = i;
    let result = UNKNOWN;
    const simple = source.slice(i).match(/^(?:"((?:[^"\\\n]|\\.)*)"|'((?:[^'\\\n]|\\.)*)'|`([^`\\$]*)`|(-?\d+(?:\.\d+)?|true|false|null)\b)/);
    if (simple) {
      i += simple[0].length;
      result = simple[4] !== undefined ? JSON.parse(simple[4]) : (simple[1] ?? simple[2] ?? simple[3]);
    } else if (source[i] === '[' || source[i] === '{') {
      const array = source[i++] === '[';
      const close = array ? ']' : '}';
      result = array ? [] : {};
      for (space(); i < source.length && source[i] !== close; space()) {
        const before = i;
        if (source.startsWith('...', i)) {
          result = UNKNOWN;
          skip();
        } else if (array) {
          const item = value();
          if (result !== UNKNOWN) result.push(item);
        } else {
          const key = source.slice(i).match(/^(?:([\w$]+)|"([^"]*)"|'([^']*)')\s*(:?)/);
          i += key?.[0].length ?? 0;
          const item = key?.[4] ? value() : UNKNOWN; // a shorthand property or a method is UNKNOWN
          if (!key?.[4]) skip();
          if (result !== UNKNOWN && key) result[key[1] ?? key[2] ?? key[3]] = item;
        }
        space();
        if (source[i] === ',') i++;
        if (i === before) return UNKNOWN;
      }
      i++;
    }
    space();
    const rest = source.slice(i).match(/^(as\s+const|as\s+[\w.<>[\]]+|satisfies\s+[\w.<>[\]]+)/);
    if (rest) i += rest[0].length;
    space();
    if (i < source.length && !',]};'.includes(source[i]) && source[i - 1] !== '\n') {
      i = from; // part of a longer expression, such as `a + b`
      skip();
      return UNKNOWN;
    }
    return result;
  };
  return value();
}

/** The value of an attribute's {expression}, following a name to its one `const` in the same file. */
function expressionValue(expression, text) {
  if (!/^[A-Za-z_$][\w$]*$/.test(expression) || /^(true|false|null|undefined)$/.test(expression)) return literal(expression);
  const found = [...text.matchAll(new RegExp(`\\b(const|let|var)\\s+${expression.replace(/\$/g, '\\$')}\\s*(?::[^=]+)?=(?![=>])`, 'g'))];
  return found.length === 1 && found[0][1] === 'const' ? literal(text.slice(found[0].index + found[0][0].length)) : UNKNOWN;
}

/** What any element takes in JSX. */
const REACT_ATTRIBUTE = /^(key|ref|className|tabIndex|accessKey|autoFocus|suppressHydrationWarning|dangerouslySetInnerHTML|children|on(?!Gcds)[A-Z]\w*)$/;
/** Attributes any HTML element takes. */
const GLOBAL_ATTRIBUTE = /^(id|class|style|slot|part|lang|dir|hidden|inert|title|role|tabindex|accesskey|autofocus|translate|nonce|on[a-z]+|aria-[\w-]+|data-[\w-]+)$/;

const HTML_TAG = /<(gcds-[a-z0-9-]+)(?=[\s/>])/g;
// Not after a word or a closing bracket: useRef<GcdsThing> is a type.
const REACT_TAG = /(?<![\w)\]])<(?:[A-Za-z_$][\w$]*\.)?(Gcds[A-Z]\w*)(?=[\s/>])/g;

/**
 * Each start tag in `text` that `pattern` finds: name, line, attributes ({name, value}), spread. A value is a string,
 * `true` (bare attribute) or `{expression}` (a template expression in braces).
 */
function* startTags(text, pattern) {
  for (const start of text.matchAll(pattern)) {
    const attributes = [];
    let spread = false;
    let i = start.index + start[0].length;
    const skipSpace = () => {
      while (/\s/.test(text[i] ?? '')) i++;
    };
    /** From `{` to its matching `}`, skipping strings; returns the index after it. */
    const skipBraces = () => {
      for (let depth = 0, quote = null; i < text.length; i++) {
        const c = text[i];
        if (quote) {
          if (c === '\\') i++;
          else if (c === quote) quote = null;
        } else if (c === '"' || c === "'" || c === '`') quote = c;
        else if (c === '{') depth++;
        else if (c === '}' && --depth === 0) return ++i;
      }
      return i;
    };
    for (;;) {
      skipSpace();
      if (i >= text.length || text[i] === '>' || text.startsWith('/>', i)) break;
      if (text[i] === '{') {
        spread ||= /^\{\s*\.\.\./.test(text.slice(i, i + 10));
        skipBraces();
        continue;
      }
      const name = text.slice(i).match(/^[^\s=/>{]+/)?.[0];
      if (!name) {
        i++;
        continue;
      }
      i += name.length;
      skipSpace();
      let value = true;
      if (text[i] === '=') {
        i++;
        skipSpace();
        if (text[i] === '"' || text[i] === "'") {
          const end = text.indexOf(text[i], i + 1);
          value = text.slice(i + 1, end);
          i = end + 1;
        } else if (text[i] === '{') {
          const from = i;
          skipBraces();
          // A plain string in braces ({"info"}, {'info'}) is still a known value; anything else is an expression.
          const expression = text.slice(from + 1, i - 1).trim();
          value = expression.match(/^(["'])([^"'`]*)\1$/)?.[2] ?? {expression};
        } else {
          value = text.slice(i).match(/^[^\s>]+/)?.[0] ?? '';
          i += value.length;
        }
      }
      attributes.push({name, value});
    }
    yield {name: start[1], index: start.index, line: text.slice(0, start.index).split('\n').length, attributes, spread};
  }
}

/** `text` with code and comments blanked out (newlines kept, so line numbers stay right). */
function withoutCodeAndComments(text, markdown) {
  const blank = (match) => match.replace(/[^\n]/g, ' ');
  let out = text.replace(/<!--[\s\S]*?-->/g, blank);
  if (markdown) {
    out = out.replace(/^( {0,3})(`{3,}|~{3,})[^\n]*\n[\s\S]*?^\1\2[^\n]*$/gm, blank).replace(/(`+)[^`\n][\s\S]*?\1/g, blank);
  } else {
    out = out.replace(/\/\*[\s\S]*?\*\//g, blank).replace(/^\s*\/\/.*$/gm, blank);
  }
  return out;
}

/**
 * What's wrong with the JSON string `value` of an attribute that takes an object or array: not JSON, the wrong kind,
 * or (radios and checkboxes options, table columns) a shape the component rejects.
 */
function jsonProblems(tag, name, property, value) {
  const resolved = typeOf(property);
  if (!/object|\[\]/.test(resolved)) return [];
  if (tag === 'gcds-checkboxes' && name === 'value' && !value.trim().startsWith('[')) return []; // one value
  let data;
  try {
    data = JSON.parse(value);
  } catch {
    return ['is not valid JSON: double quotes around keys and strings, no trailing commas (the component logs an error and ignores it)'];
  }
  return shapeProblems(tag, name, property, data, 'JSON ');
}

/** What the component rejects in the array or object `data`. UNKNOWN parts are let through. */
function shapeProblems(tag, name, property, data, kind = '') {
  if (data === UNKNOWN) return [];
  const array = /\[\]/.test(typeOf(property));
  if (typeof data !== 'object' || data === null || Array.isArray(data) !== array) return [`must be a ${kind}${array ? 'array' : 'object'}`];
  const problems = [];
  const not = (value, type) => value !== UNKNOWN && typeof value !== type;
  if (name === 'options' && (tag === 'gcds-radios' || tag === 'gcds-checkboxes')) {
    // The component's own checks (gcds-radios/radio.js, gcds-checkboxes/checkbox.js): failing one renders nothing.
    const radio = tag === 'gcds-radios';
    const keys = ['id', 'label', 'value', 'hint', 'checked', ...(radio ? [] : ['required'])];
    if (data.length < (radio ? 2 : 1)) problems.push(radio ? 'needs at least two options' : 'needs at least one option');
    data.forEach((option, i) => {
      const bad = [];
      if (option === UNKNOWN) return;
      if (typeof option !== 'object' || option === null) bad.push('not an object');
      else {
        for (const key of Object.keys(option)) if (!keys.includes(key)) bad.push(`unknown key "${key}"`);
        for (const key of radio ? ['id', 'label', 'value'] : ['id', 'label']) if (not(option[key], 'string')) bad.push(`"${key}" must be a string`);
        for (const key of ['value', 'hint']) if (option[key] !== undefined && not(option[key], 'string')) bad.push(`"${key}" must be a string`);
        if (option.checked !== undefined && not(option.checked, 'boolean')) bad.push('"checked" must be true or false, not a string');
      }
      if (bad.length) problems.push(`option ${i + 1}: ${[...new Set(bad)].join(', ')}`);
    });
    if (problems.length) problems.push('(the component renders nothing)');
  }
  if (tag === 'gcds-table' && name === 'columns') {
    data.forEach((column, i) => {
      if (column === UNKNOWN) return;
      if (not(column?.field, 'string')) problems.push(`column ${i + 1} needs a "field"`);
      else if (typeof column.field === 'string' && column.field.includes('-')) problems.push(`column "${column.field}": no "-" in field names (the sort dialog splits on it); use snake_case`);
      if (not(column?.header, 'string')) problems.push(`column ${i + 1} needs a "header"`);
    });
  }
  return problems;
}

/** The offsets of each <form>…</form> in `text`, with its start tag's attributes. */
function forms(text) {
  const marks = [...startTags(text, /<(form)(?=[\s/>])/gi)];
  for (const m of text.matchAll(/<\/form\s*>/gi)) marks.push({index: m.index, close: true});
  const found = [];
  const open = [];
  for (const mark of marks.sort((a, b) => a.index - b.index)) {
    if (!mark.close) open.push(mark);
    else if (open.length) {
      const {index, line, attributes, spread} = open.pop();
      found.push({start: index, line, attributes, spread, end: mark.index});
    }
  }
  return found;
}

/** {problems, notes}: what's wrong in a file, and what can't be known from the file alone. */
function checkFile(file) {
  const problems = [];
  const notes = [];
  const text = withoutCodeAndComments(fs.readFileSync(file, 'utf8'), /\.(md|markdown)$/.test(file));
  const relative = path.relative(root, file);
  const where = (line) => `${relative.startsWith('..') ? path.resolve(file) : relative}:${line}`;
  const isReact = /\.(jsx?|tsx?|mdx|mjs|cjs)$/.test(file);
  const tags = [...startTags(text, HTML_TAG)].map((t) => ({...t, tag: t.name, react: false}));
  const wrappers = [...startTags(text, REACT_TAG)];
  if (isReact) tags.push(...wrappers.map((t) => ({...t, tag: kebab(t.name), react: true})));
  else if (wrappers.length) notes.push(`${where(wrappers[0].line)}  <${wrappers[0].name}> and other Gcds… components aren't checked in this kind of file`);
  const next = isReact && packageDir('next') !== undefined;

  for (const {tag, name: shown, react, line, attributes, spread} of tags) {
    const at = where(line);
    const component = findComponent(tag);
    if (!component) {
      problems.push(`${at}  <${shown}> isn't a GCDS component (try: components)`);
      continue;
    }
    const byAttribute = new Map(component.properties.filter((p) => p.attribute).map((p) => [p.attribute, p]));
    const byProperty = new Map(component.properties.map((p) => [p.name, p]));
    const events = component.events.map((e) => `on${e.name[0].toUpperCase()}${e.name.slice(1)}`);
    const label = (p) => (react ? p.name : p.attribute);
    const values = new Map(); // by property name, for checks that need several
    for (const {name, value: written} of attributes) {
      const property = (react && byProperty.get(name)) || byAttribute.get(name);
      if (!property) {
        if (GLOBAL_ATTRIBUTE.test(name) || (isReact && REACT_ATTRIBUTE.test(name))) continue;
        if (react) {
          if (!events.includes(name)) problems.push(`${at}  <${shown} ${name}>: no such ${/^onGcds/.test(name) ? 'event' : 'prop'} (try: props ${shown})`);
          continue;
        }
        const camel = byProperty.get(name);
        problems.push(
          camel?.attribute
            ? `${at}  <${tag} ${name}>: attributes are kebab-case; write ${camel.attribute}`
            : camel
              ? `${at}  <${tag} ${name}>: a property with no attribute; set it from a script (element.${name} = …)`
              : `${at}  <${tag} ${name}>: no such attribute (try: props ${tag})`,
        );
        continue;
      }
      const value = typeof written === 'object' ? expressionValue(written.expression, text) : written;
      const expression = typeof written === 'object';
      values.set(property.name, value);
      const allowed = allowedValues(property);
      const shaped = /object|\[\]/.test(typeOf(property));
      if (expression && value === UNKNOWN && (allowed || (shaped && property.name !== 'validator'))) {
        notes.push(`${at}  <${shown} ${name}>: its value isn't in this file`);
        continue;
      }
      if (allowed && typeof value === 'string' && !allowed.includes(value)) {
        problems.push(`${at}  <${shown} ${name}="${value}">: must be one of ${allowed.map((v) => `"${v}"`).join(', ')}`);
      }
      if (value === 'false' && property.type === 'boolean' && property.defaultValue !== 'true') {
        problems.push(`${at}  <${shown} ${name}="false">: already false by default; leave ${react ? 'it' : 'the attribute'} out`);
      }
      if (!shaped || property.name === 'validator') continue;
      // An element in JSX takes a JSON string; the React components take the array or object itself.
      if (typeof value === 'string') for (const problem of jsonProblems(tag, name, property, value)) problems.push(`${at}  <${shown} ${name}>: ${problem}`);
      else if (react) for (const problem of shapeProblems(tag, property.name, property, value)) problems.push(`${at}  <${shown} ${name}>: ${problem}`);
    }
    const missing = component.properties.filter((p) => p.required && p.attribute && !values.has(p.name));
    for (const p of missing) {
      if (spread) notes.push(`${at}  <${shown}>: required ${label(p)} isn't written out; check that the spread supplies it`);
      else problems.push(`${at}  <${shown}> is missing required ${label(p)}`);
    }
    if (react && tag === 'gcds-table' && Array.isArray(values.get('columns'))) {
      const custom = values.get('columns').filter((c) => c !== UNKNOWN && c && 'renderCell' in c);
      for (const c of custom) {
        if (c.slotted !== true && c.slotted !== UNKNOWN) problems.push(`${at}  <${shown} columns>: column "${String(c.field)}" has renderCell but not slotted: true, so its cells are empty`);
      }
      const data = values.get('data');
      if (custom.length && Array.isArray(data) && data.some((row) => row !== UNKNOWN && row && 'id' in row)) {
        problems.push(`${at}  <${shown} data>: rows with an "id" key leave renderCell cells empty; name it something else`);
      }
    }
    if (react && next && tag === 'gcds-notice' && !spread && !attributes.some((a) => a.name === 'notice-role')) {
      notes.push(`${at}  <${shown}> can stay empty when the server renders it; see the skill's references/react.md`);
    }
  }
  // Form structure, for the forms this file holds whole (a form split across several template files isn't seen). The
  // components find their form with closest('form').
  const ranges = forms(text);
  const inForm = (index) => ranges.some((r) => r.start < index && index < r.end);
  for (const {tag, name, react, index, line, attributes} of tags) {
    const type = attributes.find((a) => a.name === 'type')?.value;
    const needsForm =
      tag === 'gcds-error-summary'
        ? 'it only lists errors from fields in its own <form>'
        : tag === 'gcds-input'
          ? 'Enter in it throws an error outside a <form>'
          : tag === 'gcds-button' && (type === 'submit' || type === 'reset')
            ? `a ${type} button acts on its own <form>`
            : undefined;
    if (!needsForm || inForm(index)) continue;
    // A React component often holds one part of a form that its parent draws.
    if (react) notes.push(`${where(line)}  <${name}> isn't inside a <form> in this file; check that its parent has one: ${needsForm}`);
    else problems.push(`${where(line)}  <${name}> isn't inside a <form>: ${needsForm}`);
  }
  const fieldTags = new Set(components().filter((c) => c.formAssociated).map((c) => c.tag));
  for (const form of ranges) {
    const fields = tags.filter((t) => fieldTags.has(t.tag) && form.start < t.index && t.index < form.end);
    if (fields.length && !form.spread && !form.attributes.some((a) => a.name.toLowerCase() === 'novalidate')) {
      problems.push(`${where(form.line)}  <form> with GCDS fields needs noValidate (novalidate in HTML): the browser's validation would run before GCDS's and the error summary`);
    }
    const wrapped = fields.filter((t) => t.react);
    const unnamed = wrapped.filter((t) => ['gcds-input', 'gcds-textarea', 'gcds-file-uploader'].includes(t.tag) && !t.attributes.some((a) => a.name === 'ref'));
    if (unnamed.length) notes.push(`${where(unnamed[0].line)}  <${unnamed[0].name}>: its value isn't in FormData unless a ref sets the name attribute; see the skill's references/react.md`);
    if (next && wrapped.some((t) => t.attributes.some((a) => a.name === 'required'))) {
      notes.push(`${where(form.line)}  <form>: required checks can be lost when the server renders it; see the skill's references/react.md`);
    }
  }
  const lineNumber = (problem) => Number(problem.match(/:(\d+) {2}/)?.[1] ?? 0);
  const sorted = (list) => list.sort((a, b) => lineNumber(a) - lineNumber(b));
  return {problems: sorted(problems), notes: sorted(notes)};
}

// ---- Commands

switch (command) {
  case 'version': {
    for (const name of ['@gcds-core/components', '@gcds-core/components-react', '@gcds-core/components-angular', '@gcds-core/components-vue', '@gcds-core/css-shortcuts', '@gcds-core/fonts', '@gcds-core/tokens']) {
      console.log(`${name.padEnd(30)} ${packageVersion(name) ?? '(not installed)'}`);
    }
    const deprecated = ['components', 'components-react', 'components-angular', 'components-vue', 'components-react-ssr', 'tokens', 'utility', 'fonts'];
    for (const old of deprecated.map((name) => `@cdssnc/gcds-${name}`)) {
      if (packageDir(old)) console.log(`${old}: deprecated; replace it with its @gcds-core/* package (react-ssr: removed, no replacement)`);
    }
    const drift = driftWarning();
    if (drift) console.log(drift);
    break;
  }

  case 'components': {
    const match = matcher(filter);
    for (const c of components().filter((c) => match(c.tag) || match(c.description))) console.log(`${c.tag.padEnd(24)} ${c.description}`);
    break;
  }

  case 'props': {
    if (!filter) fail('props <tag>, for example: props gcds-notice');
    const tag = filter.startsWith('gcds-') ? filter : `gcds-${kebab(filter.replace(/^Gcds/, ''))}`;
    const c = findComponent(tag) ?? fail(`No component ${filter}. Try: components`);
    const react = /^Gcds/.test(filter); // asked for by its React name: list props as React takes them
    console.log(`<${react ? filter : c.tag}>\n${c.description}\n\n${react ? 'Props' : 'Attributes'}`);
    for (const p of c.properties) {
      const notes = [p.required && 'required', !react && !p.attribute && `property only (${p.name}), set it from a script`, p.reflect && 'reflected'].filter(Boolean);
      console.log(`  ${(react ? p.name : (p.attribute ?? `.${p.name}`)).padEnd(26)} ${typeOf(p)}${p.defaultValue ? `  = ${p.defaultValue}` : ''}${notes.length ? `  [${notes.join(', ')}]` : ''}`);
      if (p.docs?.text) console.log(`  ${''.padEnd(26)} ${p.docs.text.replace(/\s+/g, ' ')}`);
    }
    if (c.slots.length) console.log(`\nSlots\n${c.slots.map((s) => `  ${s}`).join('\n')}`);
    if (c.events.length) {
      console.log(react ? '\nEvents' : '\nEvents (element.addEventListener(name, …); they bubble and cross shadow roots)');
      for (const e of c.events) console.log(`  ${(react ? `on${e.name[0].toUpperCase()}${e.name.slice(1)}` : e.name).padEnd(26)} detail: ${e.complexType?.resolved ?? 'void'}  ${e.docs?.text ?? ''}`);
    }
    if (c.methods.length) console.log(`\nMethods\n${c.methods.map((m) => `  ${m.name}${m.complexType?.signature ?? '()'}  ${m.docs?.text ?? ''}`).join('\n')}`);
    const own = [...tokens()].filter(([name]) => name.startsWith(`--${c.tag}-`));
    if (own.length) {
      console.log('\nComponent tokens (set them on the element to restyle it: its inside is shadow DOM)');
      for (const [name, value] of own) console.log(`  ${name.padEnd(48)} ${value}`);
    }
    break;
  }

  case 'tokens': {
    const match = matcher(filter);
    for (const [name, value] of tokens()) {
      if (!match(name)) continue;
      const resolved = resolveToken(value);
      console.log(`${name.padEnd(52)} ${value}${resolved !== value ? `  → ${resolved}` : ''}`);
    }
    break;
  }

  case 'contrast': {
    if (args.length < 2) fail('contrast <fg> <bg>, for example: contrast text-secondary bg-light');
    const [a, b] = [luminance(rgb(args[0])), luminance(rgb(args[1]))];
    const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
    const verdict = ratio >= 7 ? 'AAA text' : ratio >= 4.5 ? 'AA text' : ratio >= 3 ? 'AA large text and UI parts only' : 'fails AA';
    console.log(`${args[0]} on ${args[1]}: ${ratio.toFixed(2)}:1 (${verdict})`);
    break;
  }

  case 'icons': {
    const icon = findComponent('gcds-icon')?.properties.find((p) => p.name === 'name');
    console.log([...(icon ? typeOf(icon) : '').matchAll(/"([^"]+)"/g)].map((m) => m[1]).filter(matcher(filter)).join('\n'));
    break;
  }

  case 'check': {
    if (!args.length) fail('check <file>..., for example: check index.html templates/form.html');
    const results = args.map((file) => (fs.existsSync(file) ? checkFile(file) : {problems: [`${file}: no such file`], notes: []}));
    const problems = results.flatMap((result) => result.problems);
    const notes = results.flatMap((result) => result.notes);
    console.log(problems.length ? problems.join('\n') : `No problems in ${args.length} file${args.length > 1 ? 's' : ''}.`);
    if (notes.length) console.log(`\nNot settled by the file${args.length > 1 ? 's' : ''}, check by hand:\n${notes.join('\n')}`);
    process.exit(problems.length ? 1 : 0);
  }

  default:
    console.log(usage());
    process.exit(command ? 1 : 0);
}
