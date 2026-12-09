#!/usr/bin/env node
// Answers questions about the GC Design System INSTALLED in this project, from its files in node_modules: the
// components' attributes, slots, events and methods, the design tokens, icon names, colour contrast, and whether
// the GCDS markup in a file is valid. The installed package is the source of truth; the
// skill's references describe a version and can lag behind it. Offline. Run from the project root.
//
//   node <skill-dir>/scripts/gcds-lookup.mjs <command> [args]
//
//   version                 installed @gcds-core/* packages (and deprecated @cdssnc/* ones)
//   components [filter]     every component: tag and what it is for
//   props <tag>             attributes (values, default, required), slots, events, methods, component tokens
//   tokens [filter]         --gcds-* custom properties, with var() references resolved      tokens ^--gcds-text-
//   contrast <fg> <bg>      WCAG contrast ratio of two tokens or hex colours                 contrast link-default bg-light
//   icons [filter]          names gcds-icon takes
//   check <file>...         <gcds-…> markup in any text file (HTML comments, and code in Markdown, skipped):
//                           unknown tags and attributes, missing required attributes, values outside a component's
//                           list, "false" on a boolean that's already false, invalid JSON values and option/column
//                           shapes, and form structure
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

// ---- check: a small scanner for <gcds-…> start tags in HTML and anything that holds it (templates, Markdown).

/** Attributes any HTML element takes. */
const GLOBAL_ATTRIBUTE = /^(id|class|style|slot|part|lang|dir|hidden|inert|title|role|tabindex|accesskey|autofocus|translate|nonce|on[a-z]+|aria-[\w-]+|data-[\w-]+)$/;

/**
 * Each <gcds-…> start tag in `text`: tag, line, attributes ({name, value}), spread. A value is a string, `true` (bare
 * attribute) or `{expression}` (a template expression in braces, not checked).
 */
function* gcdsTags(text) {
  for (const start of text.matchAll(/<(gcds-[a-z0-9-]+)(?=[\s/>])/g)) {
    const tag = start[1];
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
    yield {tag, index: start.index, line: text.slice(0, start.index).split('\n').length, attributes, spread};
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
  const array = /\[\]/.test(resolved);
  if (typeof data !== 'object' || data === null || Array.isArray(data) !== array) return [`must be a JSON ${array ? 'array' : 'object'}`];
  const problems = [];
  if (name === 'options' && (tag === 'gcds-radios' || tag === 'gcds-checkboxes')) {
    // The component's own checks (gcds-radios/radio.js, gcds-checkboxes/checkbox.js): failing one renders nothing.
    const radio = tag === 'gcds-radios';
    const keys = ['id', 'label', 'value', 'hint', 'checked', ...(radio ? [] : ['required'])];
    if (data.length < (radio ? 2 : 1)) problems.push(radio ? 'needs at least two options' : 'needs at least one option');
    data.forEach((option, i) => {
      const bad = [];
      if (typeof option !== 'object' || option === null) bad.push('not an object');
      else {
        for (const key of Object.keys(option)) if (!keys.includes(key)) bad.push(`unknown key "${key}"`);
        for (const key of radio ? ['id', 'label', 'value'] : ['id', 'label']) if (typeof option[key] !== 'string') bad.push(`"${key}" must be a string`);
        for (const key of ['value', 'hint']) if (option[key] !== undefined && typeof option[key] !== 'string') bad.push(`"${key}" must be a string`);
        if (option.checked !== undefined && typeof option.checked !== 'boolean') bad.push('"checked" must be true or false, not a string');
      }
      if (bad.length) problems.push(`option ${i + 1}: ${[...new Set(bad)].join(', ')}`);
    });
    if (problems.length) problems.push('(the component renders nothing)');
  }
  if (tag === 'gcds-table' && name === 'columns') {
    data.forEach((column, i) => {
      if (typeof column?.field !== 'string') problems.push(`column ${i + 1} needs a "field"`);
      else if (column.field.includes('-')) problems.push(`column "${column.field}": no "-" in field names (the sort dialog splits on it); use snake_case`);
      if (typeof column?.header !== 'string') problems.push(`column ${i + 1} needs a "header"`);
    });
  }
  return problems;
}

/** [start, end] offsets of each <form>…</form> in `text`, with its start tag's attributes. */
function forms(text) {
  const found = [];
  const open = [];
  for (const m of text.matchAll(/<form\b([^>]*)>|<\/form\s*>/gi)) {
    if (m[0][1] !== '/') open.push({start: m.index, attributes: m[1]});
    else if (open.length) found.push({...open.pop(), end: m.index});
  }
  return found;
}

function checkFile(file) {
  const problems = [];
  const text = withoutCodeAndComments(fs.readFileSync(file, 'utf8'), /\.(md|markdown)$/.test(file));
  const relative = path.relative(root, file);
  const where = (line) => `${relative.startsWith('..') ? path.resolve(file) : relative}:${line}`;
  const tags = [...gcdsTags(text)];
  for (const {tag, line, attributes, spread} of tags) {
    const at = where(line);
    const component = findComponent(tag);
    if (!component) {
      problems.push(`${at}  <${tag}> isn't a GCDS component (try: components)`);
      continue;
    }
    const byAttribute = new Map(component.properties.filter((p) => p.attribute).map((p) => [p.attribute, p]));
    for (const {name, value} of attributes) {
      if (GLOBAL_ATTRIBUTE.test(name)) continue;
      const property = byAttribute.get(name);
      if (!property) {
        const camel = component.properties.find((p) => p.name === name);
        problems.push(
          camel?.attribute
            ? `${at}  <${tag} ${name}>: attributes are kebab-case; write ${camel.attribute}`
            : camel
              ? `${at}  <${tag} ${name}>: a property with no attribute; set it from a script (element.${name} = …)`
              : `${at}  <${tag} ${name}>: no such attribute (try: props ${tag})`,
        );
        continue;
      }
      const allowed = allowedValues(property);
      if (allowed && typeof value === 'string' && !allowed.includes(value)) {
        problems.push(`${at}  <${tag} ${name}="${value}">: must be one of ${allowed.map((v) => `"${v}"`).join(', ')}`);
      }
      if (value === 'false' && property.type === 'boolean' && property.defaultValue !== 'true') {
        problems.push(`${at}  <${tag} ${name}="false">: already false by default; leave the attribute out`);
      }
      if (typeof value === 'string') {
        for (const problem of jsonProblems(tag, name, property, value)) problems.push(`${at}  <${tag} ${name}>: ${problem}`);
      }
    }
    if (!spread) {
      const given = new Set(attributes.map((a) => a.name));
      for (const p of component.properties.filter((p) => p.required && p.attribute && !given.has(p.attribute))) {
        problems.push(`${at}  <${tag}> is missing required ${p.attribute}`);
      }
    }
  }
  // Form structure, for the forms this file holds whole (a form split across several template files isn't seen). The
  // components find their form with closest('form').
  {
    const ranges = forms(text);
    const inForm = (index) => ranges.some((r) => r.start < index && index < r.end);
    const lineOf = (index) => text.slice(0, index).split('\n').length;
    for (const {tag, index, line, attributes} of tags) {
      const type = attributes.find((a) => a.name === 'type')?.value;
      const needsForm =
        tag === 'gcds-error-summary'
          ? 'it only lists errors from fields in its own <form>'
          : tag === 'gcds-input'
            ? 'Enter in it throws an error outside a <form>'
            : tag === 'gcds-button' && (type === 'submit' || type === 'reset')
              ? `a ${type} button acts on its own <form>`
              : undefined;
      if (needsForm && !inForm(index)) problems.push(`${where(line)}  <${tag}> isn't inside a <form>: ${needsForm}`);
    }
    const fieldTags = new Set(components().filter((c) => c.formAssociated).map((c) => c.tag));
    for (const form of ranges) {
      const hasFields = tags.some((t) => fieldTags.has(t.tag) && form.start < t.index && t.index < form.end);
      if (hasFields && !/\bnovalidate\b/i.test(form.attributes)) {
        problems.push(`${where(lineOf(form.start))}  <form> with GCDS fields needs noValidate (novalidate in HTML): the browser's validation would run before GCDS's and the error summary`);
      }
    }
  }
  const lineNumber = (problem) => Number(problem.match(/:(\d+) {2}/)?.[1] ?? 0);
  return problems.sort((a, b) => lineNumber(a) - lineNumber(b));
}

// ---- Commands

switch (command) {
  case 'version': {
    for (const name of ['@gcds-core/components', '@gcds-core/components-react', '@gcds-core/components-angular', '@gcds-core/components-vue', '@gcds-core/css-shortcuts', '@gcds-core/fonts', '@gcds-core/tokens']) {
      const dir = packageDir(name);
      const version = dir && JSON.parse(fs.readFileSync(path.join(dir, 'package.json'), 'utf8')).version;
      console.log(`${name.padEnd(30)} ${version ?? '(not installed)'}`);
    }
    const deprecated = ['components', 'components-react', 'components-angular', 'components-vue', 'components-react-ssr', 'tokens', 'utility', 'fonts'];
    for (const old of deprecated.map((name) => `@cdssnc/gcds-${name}`)) {
      if (packageDir(old)) console.log(`${old}: deprecated; replace it with its @gcds-core/* package (react-ssr: removed, no replacement)`);
    }
    break;
  }

  case 'components': {
    const match = matcher(filter);
    for (const c of components().filter((c) => match(c.tag) || match(c.description))) console.log(`${c.tag.padEnd(24)} ${c.description}`);
    break;
  }

  case 'props': {
    if (!filter) fail('props <tag>, for example: props gcds-notice');
    const tag = filter.startsWith('gcds-') ? filter : `gcds-${filter.replace(/^Gcds/, '').replace(/([a-z0-9])([A-Z])/g, '$1-$2').toLowerCase()}`;
    const c = findComponent(tag) ?? fail(`No component ${filter}. Try: components`);
    console.log(`<${c.tag}>\n${c.description}\n\nAttributes`);
    for (const p of c.properties) {
      const notes = [p.required && 'required', !p.attribute && `property only (${p.name}), set it from a script`, p.reflect && 'reflected'].filter(Boolean);
      console.log(`  ${(p.attribute ?? `.${p.name}`).padEnd(26)} ${typeOf(p)}${p.defaultValue ? `  = ${p.defaultValue}` : ''}${notes.length ? `  [${notes.join(', ')}]` : ''}`);
      if (p.docs?.text) console.log(`  ${''.padEnd(26)} ${p.docs.text.replace(/\s+/g, ' ')}`);
    }
    if (c.slots.length) console.log(`\nSlots\n${c.slots.map((s) => `  ${s}`).join('\n')}`);
    if (c.events.length) {
      console.log('\nEvents (element.addEventListener(name, …); they bubble and cross shadow roots)');
      for (const e of c.events) console.log(`  ${e.name.padEnd(26)} detail: ${e.complexType?.resolved ?? 'void'}  ${e.docs?.text ?? ''}`);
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
    const problems = args.flatMap((file) => (fs.existsSync(file) ? checkFile(file) : [`${file}: no such file`]));
    console.log(problems.length ? problems.join('\n') : `No problems in ${args.length} file${args.length > 1 ? 's' : ''}.`);
    process.exit(problems.length ? 1 : 0);
  }

  default:
    console.log(usage());
    process.exit(command ? 1 : 0);
}
