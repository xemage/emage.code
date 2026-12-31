#!/usr/bin/env node
// emage.code sync engine (root-configurable, deterministic)
//
// Usage:
//   node scripts/sync.mjs [--platform=<name>] [--check]
//                            [--root=<abs-or-rel-path>]
//                            [--knowledge=<dir>] [--platforms=<dir>] [--extras=<dir>]
//
// Defaults:
//   --root=.. (implementation when run from scripts/)
//   --knowledge=knowledge --platforms=platforms --extras=_extras

import { promises as fs } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function parseArgs(argv) {
  const parsed = {};
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (!token.startsWith('--')) continue;
    const body = token.replace(/^--/, '');
    if (body.includes('=')) {
      const [key, value] = body.split('=');
      parsed[key] = value;
      continue;
    }

    const next = argv[index + 1];
    if (next && !next.startsWith('--')) {
      parsed[body] = next;
      index += 1;
      continue;
    }

    parsed[body] = true;
  }
  return parsed;
}

const args = parseArgs(process.argv.slice(2));

const rootArg = args.root ? String(args.root) : null;
// path.resolve also normalises an absolute --root (".." segments, "//", a trailing "/"), which the
// startsWith(ROOT + sep) checks of assertUnderRoot rely on (T682 N-4).
const ROOT = rootArg
  ? path.resolve(process.cwd(), rootArg)
  : path.resolve(__dirname, '..');
const KNOWLEDGE = path.resolve(ROOT, String(args.knowledge || 'knowledge'));
const PLATFORMS = path.resolve(ROOT, String(args.platforms || 'platforms'));
const EXTRAS = path.resolve(ROOT, String(args.extras || '_extras'));

const MANIFEST_SCHEMA_FILE = '_manifest.schema.json';
const CHECK_ONLY = !!args.check;
const ONLY_PLATFORM = args.platform ? String(args.platform) : null;

function toPosixPath(p) {
  return p.split(path.sep).join('/');
}

function normalizeTextBuffer(buf) {
  return buf.toString('utf8').replace(/\r\n/g, '\n');
}

function parseFrontmatter(src) {
  if (!src.startsWith('---')) return { data: {}, body: src };
  const end = src.indexOf('\n---', 3);
  if (end === -1) return { data: {}, body: src };
  const yaml = src.slice(3, end).replace(/^\r?\n/, '');
  const body = src.slice(end + 4).replace(/^\r?\n/, '');
  return { data: parseYamlBlock(yaml), body };
}

function parseYamlBlock(yaml) {
  const out = {};
  const lines = yaml.split(/\r?\n/).map((l) => l.replace(/\r$/, ''));
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (!line.trim() || line.trim().startsWith('#')) {
      i++;
      continue;
    }
    const m = line.match(/^([A-Za-z_][\w-]*)\s*:\s*(.*)$/);
    if (!m) {
      i++;
      continue;
    }
    const key = m[1];
    const rest = m[2];

    if (rest.startsWith('[') && rest.endsWith(']')) {
      out[key] = rest
        .slice(1, -1)
        .split(',')
        .map((s) => stripQuotes(s.trim()))
        .filter(Boolean);
      i++;
      continue;
    }

    if (rest !== '') {
      out[key] = parseScalar(stripQuotes(rest));
      i++;
      continue;
    }

    const block = {};
    i++;
    while (i < lines.length && /^\s+/.test(lines[i])) {
      const sub = lines[i].match(/^\s+([A-Za-z_][\w_-]*)\s*:\s*(.*)$/);
      if (sub) block[sub[1]] = parseScalar(stripQuotes(sub[2]));
      i++;
    }
    out[key] = block;
  }
  return out;
}

function stripQuotes(v) {
  if (typeof v !== 'string') return v;
  const s = v.trim();
  if ((s.startsWith('"') && s.endsWith('"')) || (s.startsWith("'") && s.endsWith("'"))) {
    return s.slice(1, -1);
  }
  return s;
}

function parseScalar(v) {
  if (v === 'true') return true;
  if (v === 'false') return false;
  if (/^-?\d+$/.test(v)) return Number(v);
  return v;
}

// T836 (SEC-T663-02): Opencode marks the agent `tools` map deprecated ("`true` is equivalent to
// {"*": "allow"} permission and `false` is equivalent to {"*": "deny"}") and documents the agent
// `permission` map, whose keys match tool names as wildcard patterns with the LAST matching rule winning
// (opencode v1.18.35 docs, agents.mdx and permissions.mdx). The same entries in the same order are
// written there, `allow` for a former `true` and `deny` for a former `false`.
function permissionLines(allows, opts) {
  const lines = ['permission:'];
  // T663: a server wildcard deny for an agent that holds only NAMED tools of that server goes
  // FIRST; the named allows after it are then the only tools of the server it can call.
  for (const t of opts.denyFirst || []) lines.push(`  ${t}: deny`);
  for (const t of allows) lines.push(`  ${t}: allow`);
  // T663: per-agent denies come LAST. Opencode applies the last matching rule, so a deny written
  // after every allow survives any broader allow of the same agent (docs/artifacts/mcp-agent-denials-v1.md).
  for (const t of opts.denyTools || []) lines.push(`  ${t}: deny`);
  // T855 (SEC-T844-01, SEC-T842-02): pattern-valued keys (`task`, `read`) come after every flat entry, one
  // nested map each; Opencode turns every `pattern: action` pair into one rule, in this order.
  for (const [key, pairs] of opts.patternMaps || []) {
    lines.push(`  ${key}:`);
    for (const [pattern, action] of pairs) lines.push(`    ${JSON.stringify(pattern)}: ${action}`);
  }
  return lines;
}

function emitFrontmatter(obj, opts = { toolsFormat: 'array' }) {
  const lines = ['---'];
  const anyDeny = (opts.denyTools || []).length + (opts.denyFirst || []).length + (opts.patternMaps || []).length > 0;
  if (opts.toolsFormat === 'permission' && anyDeny && !Array.isArray(obj.tools)) {
    obj = { ...obj, tools: [] };
  }
  for (const [key, val] of Object.entries(obj)) {
    if (val === undefined || val === null) continue;
    if (key === 'tools' && opts.toolsFormat === 'permission' && Array.isArray(val)) {
      const block = permissionLines(val, opts);
      if (block.length > 1) lines.push(...block);
      continue;
    }
    if (key === 'tools' && opts.toolsFormat === 'string' && Array.isArray(val)) {
      lines.push(`tools: ${val.join(', ')}`);
      continue;
    }
    if (key === 'tools' && opts.toolsFormat === 'list' && Array.isArray(val)) {
      lines.push('tools:', ...val.map((t) => `  - ${t}`));
      continue;
    }
    if (Array.isArray(val)) {
      lines.push(`${key}: [${val.join(', ')}]`);
      continue;
    }
    if (typeof val === 'boolean' || typeof val === 'number') {
      lines.push(`${key}: ${val}`);
      continue;
    }
    const needsQuote = /[:#&*!|>%@`]/.test(val) || val.includes('\n');
    lines.push(`${key}: ${needsQuote ? JSON.stringify(val) : `"${val}"`}`);
  }
  lines.push('---', '');
  return lines.join('\n');
}

async function readServersYaml() {
  const file = path.join(KNOWLEDGE, 'mcp', 'servers.yaml');
  const raw = await fs.readFile(file, 'utf8');
  const servers = parseServersYaml(raw);
  validateDenyTools(servers);
  validateArgPlaceholders(servers);
  validateTemplatedSpecs(servers);
  return servers;
}

// T658 (SEC-T657-01): a server may carry `denyTools: [<tool>, ...]`, the exact tool names, as the
// server itself reports them, that the platform must refuse for this server. This is the one source
// of truth for the server-level denial; emitMcp() renders it only for the platform whose
// documentation and vendor source show an enforcing mechanism (see
// docs/artifacts/mcp-server-denials-v1.md): Opencode (top-level `permission`). Names are exact on
// purpose: a wildcard could silently deny (or, on Opencode, fail to deny) more than the list says.
const DENY_TOOL_NAME = /^[A-Za-z0-9_]+$/;

// T663 (SEC-T663-06): a server entry may carry only these keys. A misspelling of a security key
// (`denyUnlessGrant`, `denyTool`) used to be read as an unknown key and silently ignored, which
// leaves the denial out; it now stops the run.
const SERVER_KEYS = new Set([
  'tags', 'transport', 'command', 'args', 'env', 'url', 'headers', 'denyTools', 'denyUnlessGranted',
  'extraPlatforms', 'cwd',
]);

// T690 (K-3, D-4 b): `extraPlatforms: [<platform>, ...]` adds a server to the MCP config of the named
// platforms (the `platform` of a manifest in platforms/*.json) whose manifest `mcp.tags` do not select it. It
// is how the `github` platform (tags: core) carries `security-audit` and `poc-security-audit` and no other
// `extended` server. Only platform names that a manifest declares are accepted (validateExtraPlatforms, run
// before the first write): a misspelling would leave the server out without a word.
// ADR-013 (T771): the `skipFormats` key (T680) is removed, no format uses it any more; a leftover key is an
// unknown key of SERVER_KEYS and stops the run (fail-closed).
function selectedFor(server, manifest) {
  return (server.tags || []).some((t) => manifest.mcp.tags.includes(t))
    || (server.extraPlatforms || []).includes(manifest.platform);
}

// T690: `cwd: workspace` makes the vscode projection write `"cwd": "${workspaceFolder}"` on a stdio
// entry. VS Code documents `cwd` ("Working directory for the server command. Defaults to the workspace
// folder when run in a workspace.") and `${workspaceFolder}` as a predefined variable of the server
// configuration (https://code.visualstudio.com/docs/copilot/reference/mcp-configuration). The two Python
// servers resolve `-m implementation.runtime...` and `--allowed-root .` against their launch directory, so the
// directory is written out instead of left to the default. The only accepted value is `workspace`; the other
// formats ignore the key.
const SERVER_CWD_VALUES = ['workspace'];

// T790 (QA-T760-03): an `args` entry that is exactly `{{platformDir}}` is written as the output folder of
// the platform the config is generated for (`outputDir` of its manifest: `.claude`, `.cline`, `.opencode`).
// That folder holds the platform's own `.generated-manifest.json`, which the `context-retriever` server
// reads through `--platform-root`; `.claude` was written for every platform, so `retrieve` failed on an
// install without `.claude/`. Only a whole argument is a placeholder, and any other argument that carries
// `{{` or `}}` stops the run: a misspelled name would otherwise reach a client as literal text. The folder
// must be one plain dot-folder name, so the value can never be a path that leaves the workspace.
// T937 (TL-T819-04): the refusal covers every string of a server entry, keys included (`command`, `env`,
// `url`, `headers` and their templated specs), not only `args`: no other field replaces a placeholder, so
// `{{...}}` there would reach a client as literal text. A whole `args` item stays the one accepted place.
const ARG_PLACEHOLDERS = new Set(['{{platformDir}}']);
const PLATFORM_DIR_NAME = /^\.[a-z][a-z0-9-]*$/;

// [where, text] for every string under `value` (object keys too), `where` the dotted path of its field.
function* entryStrings(value, where) {
  if (typeof value === 'string') yield [where, value];
  else if (Array.isArray(value)) for (const item of value) yield* entryStrings(item, where);
  else if (value && typeof value === 'object') {
    for (const [key, item] of Object.entries(value)) {
      yield [where, key];
      yield* entryStrings(item, `${where}.${key}`);
    }
  }
}

function validateArgPlaceholders(servers) {
  for (const [name, server] of Object.entries(servers)) {
    for (const [field, value] of Object.entries(server)) {
      for (const [where, text] of entryStrings(value, field)) {
        if (where === 'args' && ARG_PLACEHOLDERS.has(text)) continue;
        if (!text.includes('{{') && !text.includes('}}')) continue;
        const known = [...ARG_PLACEHOLDERS].join(', ');
        throw new Error(`servers.yaml: ${name}.${where.slice(0, 60)} has an unknown placeholder (known: ${known}): ${text.slice(0, 60)}`);
      }
    }
  }
}

function resolveArgPlaceholders(server, manifest) {
  if (!Array.isArray(server.args) || !server.args.some((arg) => ARG_PLACEHOLDERS.has(arg))) return server;
  if (typeof manifest.outputDir !== 'string' || !PLATFORM_DIR_NAME.test(manifest.outputDir)) {
    throw new Error(`{{platformDir}}: outputDir of ${manifest.platform} is not one plain dot-folder name: ${String(manifest.outputDir).slice(0, 60)}`);
  }
  return { ...server, args: server.args.map((arg) => (arg === '{{platformDir}}' ? manifest.outputDir : arg)) };
}

function validateDenyTools(servers) {
  for (const [name, server] of Object.entries(servers)) {
    const unknown = Object.keys(server).filter((k) => !SERVER_KEYS.has(k));
    if (unknown.length > 0) {
      throw new Error(`servers.yaml: ${name} has an unknown key: ${unknown.map((k) => k.slice(0, 40)).join(', ')}`);
    }
    if (server.denyUnlessGranted !== undefined && typeof server.denyUnlessGranted !== 'boolean') {
      throw new Error(`servers.yaml: ${name}.denyUnlessGranted must be the boolean true or false (or absent)`);
    }
    if (server.extraPlatforms !== undefined) {
      const names = server.extraPlatforms;
      if (!Array.isArray(names) || names.length === 0 || names.some((n) => typeof n !== 'string' || !/^[a-z][a-z0-9-]*$/.test(n))
          || new Set(names).size !== names.length) {
        throw new Error(`servers.yaml: ${name}.extraPlatforms must be a non-empty array of distinct platform names`);
      }
    }
    if (server.cwd !== undefined && !SERVER_CWD_VALUES.includes(server.cwd)) {
      throw new Error(`servers.yaml: ${name}.cwd must be one of: ${SERVER_CWD_VALUES.join(', ')}`);
    }
    if (server.denyTools === undefined) continue;
    const list = server.denyTools;
    if (!Array.isArray(list) || list.length === 0) {
      throw new Error(`servers.yaml: ${name}.denyTools must be a non-empty array of tool names`);
    }
    for (const tool of list) {
      if (typeof tool !== 'string' || !DENY_TOOL_NAME.test(tool)) {
        throw new Error(`servers.yaml: ${name}.denyTools entry is not an exact tool name ([A-Za-z0-9_]+): ${String(tool).slice(0, 60)}`);
      }
    }
    if (new Set(list).size !== list.length) {
      throw new Error(`servers.yaml: ${name}.denyTools has a duplicate entry`);
    }
  }
}

// T665 (SEC-T660-01): a templated value (`url`, an `env` or a `headers` entry written as an inline
// object) may carry only these keys. As with SERVER_KEYS, an unknown key (a misspelled `default`,
// `secret` or `wrap`) stops the run instead of being ignored, because a dropped `secret` or `default`
// changes what is rendered into a credential entry. `default` is deliberate and new: it is rendered
// only for the claude-code format (see mapTemplatedValue). T680 adds `optional`: the `env` variable may be
// unset. claude-code renders the empty default `${VAR:-}`; the other formats render as before.
const SPEC_KEYS = new Set(['fromEnv', 'secret', 'wrap', 'default', 'optional']);
const ENV_VAR_NAME = /^[A-Za-z_][A-Za-z0-9_]*$/;
// A default is literal text inside `${VAR:-<default>}`: no `$`, `{` or `}` that could end or nest the
// expansion, no control character.
const SPEC_WRAP = /^[A-Za-z0-9 _.:/-]*\{VAR\}[A-Za-z0-9 _.:/-]*$/;
const SPEC_DEFAULT = /^[^${}\u0000-\u001f]*$/;

function validateSpec(where, spec) {
  if (spec === null || typeof spec !== 'object') return;
  const unknown = Object.keys(spec).filter((k) => !SPEC_KEYS.has(k));
  if (unknown.length > 0) {
    throw new Error(`servers.yaml: ${where} has an unknown key: ${unknown.map((k) => k.slice(0, 40)).join(', ')}`);
  }
  if (typeof spec.fromEnv !== 'string' || !ENV_VAR_NAME.test(spec.fromEnv)) {
    throw new Error(`servers.yaml: ${where}.fromEnv must be an environment variable name`);
  }
  // SEC-T665-08: `secret` is read as a boolean guard (a string such as `yes` or `"false"` would be
  // truthy or ignored), and `wrap` is fixed text around exactly one `{VAR}`: nothing that could carry a
  // credential or a second placeholder.
  if (spec.secret !== undefined && typeof spec.secret !== 'boolean') {
    throw new Error(`servers.yaml: ${where}.secret must be the boolean true or false (or absent)`);
  }
  if (spec.wrap !== undefined && !SPEC_WRAP.test(spec.wrap)) {
    throw new Error(`servers.yaml: ${where}.wrap must contain exactly one {VAR} and otherwise only letters, digits, space and _ . : / -`);
  }
  // T680: `optional` is read as a boolean guard like `secret`; an optional variable has no value to
  // fall back to on the platforms that cannot express a default, so its default is absent or "".
  if (spec.optional !== undefined && typeof spec.optional !== 'boolean') {
    throw new Error(`servers.yaml: ${where}.optional must be the boolean true or false (or absent)`);
  }
  if (spec.optional === true && spec.default !== undefined && spec.default !== '') {
    throw new Error(`servers.yaml: ${where}.default of an optional value must be the empty string (or absent)`);
  }
  if (spec.default === undefined) return;
  if (typeof spec.default !== 'string' || !SPEC_DEFAULT.test(spec.default)) {
    throw new Error(`servers.yaml: ${where}.default must be a string without $, { or } or control characters`);
  }
  if (spec.secret === true && spec.default !== '') {
    throw new Error(`servers.yaml: ${where}.default of a secret value must be the empty string`);
  }
}

function validateTemplatedSpecs(servers) {
  for (const [name, server] of Object.entries(servers)) {
    validateSpec(`${name}.url`, server.url);
    if (server.url && server.url.optional === true) {
      throw new Error(`servers.yaml: ${name}.url cannot be optional: a remote server needs its address`);
    }
    for (const key of BLOCK_KEYS) {
      for (const [k, spec] of Object.entries(server[key] || {})) {
        validateSpec(`${name}.${key}.${k}`, spec);
        // SEC-T680-02: only an `env` value may be left unset; a header is sent as written, so an optional
        // header would be sent anyway: empty on Claude Code (`${VAR:-}`), and on the other clients with
        // whatever they make of an unset reference (TL-T773-03: not verified for them).
        if (key === 'headers' && spec && spec.optional === true) {
          throw new Error(`servers.yaml: ${name}.headers.${k} cannot be optional: only an env value can be left out`);
        }
      }
    }
  }
}

// T663 (SEC-T658-01): `denyUnlessGranted: true` on a server asks the Opencode projection for a
// per-agent `<server>_*: false` in every agent file whose tool list holds no token for that server
// (no `mcp__<server>` and no `mcp__<server>__<tool>`), and a leading one for an agent that holds only
// named tools of the server. `denyTools` (above) additionally yields one
// per-agent `<server>_<tool>: false` per listed tool in EVERY agent file. See
// docs/artifacts/mcp-agent-denials-v1.md. `false` is an explicit exemption (user decision 2026-10-16).
// Other platforms ignore both.

// Block-typed (multi-line, nested) top-level server keys. `env` is the original;
// `headers` (T491) reuses the identical block-parsing mechanism.
const BLOCK_KEYS = new Set(['env', 'headers']);

// The value of one `    key: rest` line of a server entry (T677: split out of parseServersYaml).
function parseServerValue(rest, serverName, key) {
  const arrayText = stripInlineArrayComment(rest);
  if (arrayText.startsWith('[') && arrayText.endsWith(']')) {
    try {
      return splitInlineArray(arrayText.slice(1, -1)).map((s) => stripQuotes(s.trim()));
    } catch (err) {
      // T672: name the server and the key, so a refused array is found without searching the file.
      throw new Error(`${err.message} (server ${serverName}, key ${key})`);
    }
  }
  if (rest.startsWith('{') && rest.endsWith('}')) return parseInlineObject(rest);
  return parseScalar(stripQuotes(rest));
}

// Stores one `    key: rest` line on the server; returns the key when it opens a block (`env`, `headers`), else null.
function parseServerKeyLine(server, serverName, key, rest) {
  if (BLOCK_KEYS.has(key) && rest === '') {
    server[key] = {};
    return key;
  }
  server[key] = parseServerValue(rest, serverName, key);
  return null;
}

function parseServersYaml(raw) {
  const lines = raw.split(/\r?\n/);
  const servers = {};
  let i = 0;
  while (i < lines.length && !lines[i].trim().startsWith('servers:')) i++;
  i++;
  let current = null;
  let openBlockKey = null;

  for (; i < lines.length; i++) {
    const ln = lines[i];
    if (!ln.trim() || ln.trim().startsWith('#')) continue;
    const m2 = ln.match(/^  ([A-Za-z0-9._-]+):\s*$/);
    if (m2) {
      current = m2[1];
      servers[current] = {};
      openBlockKey = null;
      continue;
    }
    if (current && openBlockKey !== null) {
      const me = ln.match(/^      ([A-Za-z0-9_-]+):\s*(.*)$/);
      if (me) {
        servers[current][openBlockKey][me[1]] = parseInlineObject(me[2]);
        continue;
      }
      openBlockKey = null;
    }
    const me2 = current ? ln.match(/^    ([A-Za-z0-9_-]+):\s*(.*)$/) : null;
    if (me2) openBlockKey = parseServerKeyLine(servers[current], current, me2[1], me2[2]);
  }

  return servers;
}

// Splits the inside of an inline YAML array on commas that are NOT inside a quoted item.
// T655: an item may itself contain commas, semicolons, `*`, `{}` or `[]` (the Playwright
// `--blocked-origins` value is one double-quoted argument with brace lists). Characters
// inside quotes are kept verbatim; nothing is expanded or escaped here.
// T656 (SEC-T655-04): this reader does not implement YAML escapes, so it refuses what it cannot
// read faithfully instead of silently diverging from YAML: a backslash inside a quoted item, a
// quote that is never closed, and text between a closing quote and the next comma. A quote opens
// a quoted item only at the start of an item (an apostrophe inside a plain item is plain text).
// T672 (TL-T649-04): it also refuses what YAML reads differently from this reader: an empty array
// (`[]`, YAML: an empty list; here one empty item), a trailing comma (YAML ignores it), an empty
// item between commas (YAML: an error), and a plain item that YAML would read as a mapping or a
// nested collection (`a: b`, `a:`, `{}`, `[x]`). A quoted item is always a string and is never refused.
function splitInlineArray(inner) {
  const parts = [];
  let cur = '';
  let quote = null;
  let closed = false;
  for (const ch of inner) {
    if (quote) {
      if (ch === '\\') {
        throw new Error(`servers.yaml: a backslash inside a quoted array item is not supported: ${inner.slice(0, 60)}`);
      }
      if (ch === quote) {
        quote = null;
        closed = true;
      }
      cur += ch;
    } else if (ch === ',') {
      parts.push(cur);
      cur = '';
      closed = false;
    } else if (closed && ch.trim() !== '') {
      throw new Error(`servers.yaml: text after the closing quote of an array item: ${inner.slice(0, 60)}`);
    } else if ((ch === '"' || ch === "'") && cur.trim() === '') {
      quote = ch;
      cur += ch;
    } else {
      cur += ch;
    }
  }
  if (quote) {
    throw new Error(`servers.yaml: unclosed quote in an array item: ${inner.slice(0, 60)}`);
  }
  parts.push(cur);
  checkInlineArrayItems(parts, inner);
  return parts;
}

// T672 (TL-T649-09): YAML ends a value at ` #` outside quotes, so `args: [a, b]  # note` is an array.
// Only an inline-array value (starting with `[`) is touched. A quote opens a quoted item only at the start of
// an item, as in splitInlineArray; text inside a quoted item, `#` included, is kept.
function stripInlineArrayComment(rest) {
  if (!rest.startsWith('[')) return rest;
  let quote = null;
  let prev = '[';
  let prevNonSpace = '[';
  for (let i = 0; i < rest.length; i++) {
    const ch = rest[i];
    if (quote) {
      if (ch === quote) quote = null;
    } else if ((ch === '"' || ch === "'") && (prevNonSpace === '[' || prevNonSpace === ',')) {
      quote = ch;
    } else if (ch === '#' && /\s/.test(prev)) {
      return rest.slice(0, i).trimEnd();
    }
    prev = ch;
    if (!/\s/.test(ch)) prevNonSpace = ch;
  }
  return rest;
}

function checkInlineArrayItems(parts, inner) {
  const shown = inner.slice(0, 60);
  if (parts.length === 1 && parts[0].trim() === '') {
    throw new Error(`servers.yaml: an empty inline array \`[]\` is not supported: [${shown}]`);
  }
  parts.forEach((part, index) => {
    const item = part.trim();
    if (item === '') {
      const kind = index === parts.length - 1 ? 'a trailing comma' : 'an empty item';
      throw new Error(`servers.yaml: ${kind} in an inline array is not supported: [${shown}]`);
    }
    if (item.startsWith('"') || item.startsWith("'")) return;
    // YAML indicators that start an alias, anchor, tag, block scalar, reserved or directive token.
    if (/^[*&!|>@%`]/.test(item)) {
      throw new Error(`servers.yaml: a plain array item may not start with a YAML indicator (${item.slice(0, 40)}); quote it: [${shown}]`);
    }
    if (/:($|\s)/.test(item) || item.startsWith('{') || item.startsWith('[')) {
      throw new Error(`servers.yaml: a plain array item that YAML reads as a mapping or collection (${item.slice(0, 40)}) is not supported; quote it: [${shown}]`);
    }
  });
}

function parseInlineObject(s) {
  const trimmed = s.trim();
  if (!trimmed.startsWith('{')) return stripQuotes(trimmed);
  const inner = trimmed.slice(1, -1);
  const out = {};
  for (const part of inner.split(',')) {
    const [k, ...rest] = part.split(':');
    if (!k) continue;
    out[k.trim()] = parseScalar(stripQuotes(rest.join(':').trim()));
  }
  return out;
}

// T657 (SEC-T655-01): per-platform rendering of an MCP tool name in an agent's tool list.
// The source form stays `mcp__<server>` (a whole server) and `mcp__<server>__<tool>` (one tool),
// with `*` allowed as the tool part. A platform opts in with `frontmatter.agents.mcpToolNames`;
// no key, or `verbatim`, keeps the source form. Each style is backed by vendor documentation or
// vendor source recorded in docs/artifacts/mcp-tool-name-mapping-v1.md; a platform whose naming
// is not verified must not opt in.
//   slash       Copilot / VS Code: `<server>/<tool>` and `<server>/*`
//               (server lower-cased, whitespace to `-`; `.` in the tool to `_`)
//   underscore  Opencode: `<server>_<tool>` and `<server>_*` (anything outside [A-Za-z0-9_-] to `_`)
const MCP_TOOL_PREFIX = 'mcp__';

// T658 (SEC-T657-09): `*` is accepted only as the whole tool part (`mcp__<server>__*`). A `*` anywhere
// else (`mcp__srv__foo*`, `mcp__sr*v__t`) used to degrade silently to `_` in the renderers, which
// fails closed but hides the author's mistake; it now stops the run.
function splitMcpToolName(token) {
  if (typeof token !== 'string' || !token.startsWith(MCP_TOOL_PREFIX)) return null;
  const rest = token.slice(MCP_TOOL_PREFIX.length);
  const sep = rest.indexOf('__');
  if (sep === -1) {
    if (rest.includes('*')) throw new Error(`Non-terminal '*' in MCP tool token: ${token}`);
    return rest ? { server: rest, tool: '*' } : null;
  }
  const server = rest.slice(0, sep);
  const tool = rest.slice(sep + 2);
  if (server.includes('*') || (tool !== '*' && tool.includes('*'))) {
    throw new Error(`Non-terminal '*' in MCP tool token: ${token}`);
  }
  return server && tool ? { server, tool } : null;
}

//   omit        Antigravity (ADR-019 D3): no MCP token is written. Its documentation does not say whether an agent's
//               `tools` list takes the name of one MCP tool, and `call_mcp_tool` would open every server.
const MCP_TOOL_NAME_STYLES = {
  verbatim: null,
  omit: null,
  slash: ({ server, tool }) => {
    const srv = server.toLowerCase().replace(/\s+/g, '-');
    return tool === '*' ? `${srv}/*` : `${srv}/${tool.replace(/\./g, '_')}`;
  },
  underscore: ({ server, tool }) => {
    const clean = (s) => s.replace(/[^a-zA-Z0-9_-]/g, '_');
    return tool === '*' ? `${clean(server)}_*` : `${clean(server)}_${clean(tool)}`;
  },
};

// T658 (SEC-T657-09): the style is validated once, at manifest load, whether or not the platform
// has a tools line to render. An unknown or non-string value stops the run before any file is written.
// T839 (SEC-T837-03): `permissionKeys` is a list of plain names, only with tools "permission", and never
// `read` (Opencode's default read rules ask for or deny `*.env` and `*.env.*`; an agent `read: allow` would undo them).
// T861: never `external_directory` either (an agent `external_directory: allow` would undo the default ask outside the worktree).
function validatePermissionKeys(manifest) {
  const agents = manifest.frontmatter && manifest.frontmatter.agents;
  if (!agents) return;
  const denyOnly = validateDenyUnlessGranted(agents, manifest.platform);
  validatePathDenyUnlessGranted(agents, manifest.platform, 'permissionReadDenyUnlessGranted');
  validatePathDenyUnlessGranted(agents, manifest.platform, 'permissionExternalDirectoryDenyUnlessGranted');
  validateTaskAllowFromAgents(agents, manifest.platform);
  const keys = agents.permissionKeys;
  if (keys === undefined) return;
  const ok = agents.tools === 'permission' && Array.isArray(keys)
    && keys.every((k) => typeof k === 'string' && /^[a-z_]+$/.test(k) && k !== 'read' && k !== 'external_directory' && !denyOnly.has(k));
  if (!ok) throw new Error(`permissionKeys needs tools "permission" and plain names other than read, external_directory and the deny-only keys (platform ${manifest.platform})`);
}

// T841 (SEC-T840-01): Opencode allows every built-in tool by default, so an agent whose source tool line
// lacks a generic name (`execute`, `edit`, `web`) still holds the Opencode tools behind it. The manifest map
// `permissionDenyUnlessGranted` (generic name -> Opencode permission keys) yields a `deny` for each key of
// every generic name the agent does not hold; a holder gets nothing for it (Opencode's default applies).
// Deny-only: these keys are never written as an allow (validatePermissionKeys refuses that). They are
// appended to the trailing deny block, after every allow, so no later entry of the agent re-allows them.
function builtinDenials(sourceTools, renderedTools, cfg) {
  const map = cfg.permissionDenyUnlessGranted || {};
  const held = new Set(Array.isArray(sourceTools) ? sourceTools : []);
  const out = [];
  for (const [generic, keys] of Object.entries(map)) {
    if (!held.has(generic)) out.push(...keys);
  }
  const allowed = new Set(Array.isArray(renderedTools) ? renderedTools : []);
  const clash = out.find((k) => allowed.has(k));
  if (clash) throw new Error(`An agent tool list both grants and denies ${clash}`);
  return [...new Set(out)];
}

// T841: the deny map is plain names, only with tools "permission"; a key may be written as an allow only
// when it is the generic name itself (`edit`), never `read`, `bash`, `webfetch` or `websearch`.
function validateDenyUnlessGranted(agents, platform) {
  const map = agents.permissionDenyUnlessGranted;
  if (map === undefined) return new Set();
  const plain = (k) => typeof k === 'string' && /^[a-z_]+$/.test(k);
  const ok = agents.tools === 'permission' && map !== null && typeof map === 'object' && !Array.isArray(map)
    && Object.entries(map).every(([g, keys]) => plain(g) && Array.isArray(keys) && keys.length > 0 && keys.every(plain));
  if (!ok) throw new Error(`permissionDenyUnlessGranted needs tools "permission" and plain names (platform ${platform})`);
  return new Set(Object.entries(map).flatMap(([g, keys]) => keys.filter((k) => k !== g)));
}

// T855 (SEC-T842-02): `permissionReadDenyUnlessGranted` (generic name -> `read` path patterns) yields a
// deny-only `read` map for every agent that does not hold the generic name (`execute`: an agent without a
// shell cannot read the token file of the default token directory either; the patterns live in the
// manifest). Opencode 1.19.2 asks `read` with the path relative to the worktree (1.0.224: the absolute path)
// and its wildcard `*` also matches `/`, so `*/<dir>/*` covers `/run/user/<uid>/<dir>/*` and
// `/dev/shm/<dir>/*` in both forms. Deny-only by construction:
// there is no way to write a `read` allow, which after the default `*.env` ask rules would re-allow them.
// T861 (SEC-T856-02): `permissionExternalDirectoryDenyUnlessGranted` is the same shape for Opencode's
// `external_directory` key, which guards `grep`, `glob` and `read` outside the worktree. Opencode 1.19.2
// (tool/external-directory.ts) asks it with the ABSOLUTE `<dir>/*` of the target (the parent directory of a
// file, the directory itself for a directory), so `*/<dir>/*` matches every ask inside the token directory.
// agent/agent.ts appends the built-in tool-output allow (`<data>/tool-output/*`) after the agent's rules
// unless the agent holds an `external_directory` DENY with exactly that pattern; a deny-only map of other
// patterns therefore keeps it.
function validatePathDenyUnlessGranted(agents, platform, key) {
  const map = agents[key];
  if (map === undefined) return;
  const plain = (k) => typeof k === 'string' && /^[a-z_]+$/.test(k);
  const pattern = (p) => typeof p === 'string' && p.length > 0 && p.trim() === p && p !== '*'
    && !p.startsWith('~') && !p.startsWith('$');
  const ok = agents.tools === 'permission' && map !== null && typeof map === 'object' && !Array.isArray(map)
    && Object.entries(map).every(([g, pats]) => plain(g) && Array.isArray(pats) && pats.length > 0
      && pats.every(pattern) && new Set(pats).size === pats.length);
  if (!ok) throw new Error(`${key} needs tools "permission", plain generic names and non-empty, distinct path patterns other than "*" (platform ${platform})`);
}

function pathDenials(sourceTools, cfg, key) {
  const held = new Set(Array.isArray(sourceTools) ? sourceTools : []);
  const out = [];
  for (const [generic, patterns] of Object.entries(cfg[key] || {})) {
    if (!held.has(generic)) out.push(...patterns);
  }
  return [...new Set(out)].map((p) => [p, 'deny']);
}

// T855 (SEC-T844-01): an agent that holds the generic name `permissionTaskAllowFromAgents` names (`agent`)
// gets a map-valued `task` rule instead of no entry: `"*": deny` first, then one `allow` per agent of its own
// source `agents:` list (none without one), by that agent's source `name`. Opencode 1.19.2 keys a file agent by its frontmatter
// `name` (config/agent.ts) and asks `task` with the `subagent_type` the model passes, which must equal that
// key (tool/task.ts, agent/agent.ts `get`); the task tool lists only the agents not evaluated to deny
// (tool/registry.ts `describeTask`). The built-in agents are never allowed; `task: allow` is never written.
const OPENCODE_BUILTIN_AGENTS = new Set(['build', 'plan', 'general', 'explore', 'compaction', 'title', 'summary']);

function validateTaskAllowFromAgents(agents, platform) {
  const generic = agents.permissionTaskAllowFromAgents;
  if (generic === undefined) return;
  const deny = agents.permissionDenyUnlessGranted || {};
  const ok = agents.tools === 'permission' && typeof generic === 'string' && /^[a-z_]+$/.test(generic)
    && Array.isArray(deny[generic]) && deny[generic].length === 1 && deny[generic][0] === 'task';
  if (!ok) throw new Error(`permissionTaskAllowFromAgents needs tools "permission" and a generic name that permissionDenyUnlessGranted maps to ["task"] (platform ${platform})`);
}

function taskMap(slug, data, cfg, agentNames) {
  const sourceTools = sourceToolList(data);
  const generic = cfg.permissionTaskAllowFromAgents;
  if (generic === undefined || !(Array.isArray(sourceTools) && sourceTools.includes(generic))) return null;
  // Fail closed: a holder without a source `agents:` list gets `"*": deny` alone (it can launch no agent).
  const list = Array.isArray(data.agents) ? data.agents : [];
  const own = agentNames.get(slug);
  const names = list.map((s) => {
    const n = agentNames.get(s);
    if (typeof n !== 'string' || !n || /[*?]/.test(n) || n.trim() !== n) throw new Error(`${slug}: agents entry ${s} has no usable source name`);
    if (OPENCODE_BUILTIN_AGENTS.has(n.toLowerCase()) || n === own) throw new Error(`${slug}: refusing to allow task for ${n}`);
    return n;
  });
  if (new Set(names).size !== names.length) throw new Error(`${slug}: duplicate agents entry`);
  const pairs = [['*', 'deny'], ...names.map((n) => [n, 'allow'])];
  assertTaskMap(slug, pairs);
  return pairs;
}

// Refuse a whole-value allow: the first rule must be `"*": deny` and no later rule may be `*` or a wildcard.
function assertTaskMap(slug, pairs) {
  const [first, ...rest] = pairs;
  const ok = first && first[0] === '*' && first[1] === 'deny'
    && rest.every(([p, a]) => a === 'allow' && !/[*?]/.test(p) && !OPENCODE_BUILTIN_AGENTS.has(p.toLowerCase()));
  if (!ok) throw new Error(`${slug}: a task map must be "*": deny followed by allows of named agents only`);
}

async function sourceAgentNames() {
  const names = new Map();
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    const data = parseFrontmatter(await fs.readFile(file, 'utf8')).data;
    names.set(path.basename(file, '.md'), data.name);
  }
  return names;
}

function validateMcpToolNamesStyle(manifest) {
  const style = manifest.frontmatter && manifest.frontmatter.agents
    ? manifest.frontmatter.agents.mcpToolNames
    : undefined;
  const denies = manifest.frontmatter && manifest.frontmatter.agents
    ? manifest.frontmatter.agents.mcpAgentDenies
    : undefined;
  // T663: per-agent denies are written in the `underscore` form and only where the tools are a `permission` map (T836)
  if (denies !== undefined && (denies !== true || style !== 'underscore' || manifest.frontmatter.agents.tools !== 'permission')) {
    throw new Error(`mcpAgentDenies needs true, mcpToolNames "underscore" and tools "permission" (platform ${manifest.platform})`);
  }
  validatePermissionKeys(manifest);
  if (style === undefined) return;
  if (typeof style !== 'string' || !Object.prototype.hasOwnProperty.call(MCP_TOOL_NAME_STYLES, style)) {
    throw new Error(`Unknown mcpToolNames style: ${String(style)} (platform ${manifest.platform})`);
  }
}

// T663: names of the per-agent `deny` entries for one agent, in the Opencode `underscore` form.
// `sourceTools` is the agent's tool list in the source form (`mcp__<server>[__<tool>]`);
// `renderedTools` is the list that will be written as `allow` (T836: `permission:` map). Returns `{ first, last }`:
//   last   the exact denied names (`denyTools` of every server, for every agent), followed by the
//          server wildcard of every `denyUnlessGranted` server this agent holds no token for;
//          written AFTER every allow, so a deny survives any broader allow of the agent.
//   first  the server wildcard of every `denyUnlessGranted` server this agent holds only NAMED tools
//          of (`mcp__<server>__<tool>`, no bare `mcp__<server>`): written BEFORE the allows, so the
//          named allows that follow it are the only tools of the server the agent can call. Here the
//          file order, not a distinct name, is what makes the pair safe (last match wins).
// A holder of the whole server gets neither. Throws when the agent would hold an allow and a deny of
// the same name: the generator never writes both.
// T722 (SEV-T690-01): a server counts when the manifest selects it by tag OR names it in `extraPlatforms`
// (selectedFor).
function agentMcpDenials(sourceTools, renderedTools, servers, manifest) {
  const whole = new Set();
  const named = new Set();
  for (const token of Array.isArray(sourceTools) ? sourceTools : []) {
    const parts = splitMcpToolName(token);
    if (!parts) continue;
    (parts.tool === '*' ? whole : named).add(parts.server);
  }
  const first = [];
  const last = [];
  for (const [server, def] of Object.entries(servers)) {
    if (!selectedFor(def, manifest)) continue;
    if (def.denyUnlessGranted === true && !whole.has(server)) {
      const wildcard = MCP_TOOL_NAME_STYLES.underscore({ server, tool: '*' });
      (named.has(server) ? first : last).push(wildcard);
    }
    for (const tool of def.denyTools || []) last.push(MCP_TOOL_NAME_STYLES.underscore({ server, tool }));
  }
  const result = { first: [...new Set(first)], last: [...new Set(last)] };
  const allowed = new Set(Array.isArray(renderedTools) ? renderedTools : []);
  const clash = [...result.first, ...result.last].find((d) => allowed.has(d));
  if (clash) throw new Error(`An agent tool list both grants and denies ${clash}`);
  return result;
}

function renderMcpToolName(token, style) {
  if (!style) return token;
  if (!Object.prototype.hasOwnProperty.call(MCP_TOOL_NAME_STYLES, style)) {
    throw new Error(`Unknown mcpToolNames style: ${style}`);
  }
  const render = MCP_TOOL_NAME_STYLES[style];
  const parts = render ? splitMcpToolName(token) : null;
  return parts ? render(parts) : token;
}

function renderMcpToolList(tools, style) {
  if (!Array.isArray(tools) || !style || style === 'verbatim') return tools;
  if (style === 'omit') return tools.filter((t) => splitMcpToolName(t) === null);
  return [...new Set(tools.map((t) => renderMcpToolName(t, style)))];
}

// The agent's tool list in the source form, as an array of names (an object form keeps its true entries).
function sourceToolList(data) {
  const tools = data.tools;
  if (tools && !Array.isArray(tools) && typeof tools === 'object') {
    return Object.entries(tools).filter(([, v]) => v).map(([k]) => k);
  }
  return Array.isArray(tools) ? tools : [];
}

// T722 (SEV-T690-06): an `mcp__<server>__...` token whose server servers.yaml defines but this platform's
// generated MCP config does not carry (selectedFor is false: no tag and no `extraPlatforms`) is
// left out of the agent file. The grant could only be met by a server of that name that the user defines
// himself, so leaving it out is fail-closed. T937 (SEC-T722-03): a token whose server is not a servers.yaml key
// (an unknown server or a letter-case variant such as `mcp__Memory`, which the `slash` style would lower-case
// into a grant of `memory`) stops the run, and so does an object-form `tools` map holding an `mcp__` key: only
// a source `tools` array (the form every shipped agent uses) is filtered here. (TL-T773-04: "selected" is
// selectedFor; the helper was named for the retired `emittedFor`.)
// validateAgentMcpTokens runs it over every source agent before the first write.
function refuseUnknownMcpTokens(data, servers, agent) {
  const tools = data.tools;
  if (tools && !Array.isArray(tools) && typeof tools === 'object') {
    const mcpKey = Object.keys(tools).find((key) => key.startsWith(MCP_TOOL_PREFIX));
    if (mcpKey !== undefined) {
      throw new Error(`Agent ${agent}: an object-form tools map may not hold an MCP token; use a tools array (${mcpKey.slice(0, 60)})`);
    }
  }
  for (const token of Array.isArray(tools) ? tools : []) {
    const parts = splitMcpToolName(token);
    if (parts && !Object.prototype.hasOwnProperty.call(servers, parts.server)) {
      throw new Error(`Agent ${agent}: MCP token names a server that servers.yaml does not define: ${token.slice(0, 60)}`);
    }
  }
}

async function validateAgentMcpTokens(servers) {
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    refuseUnknownMcpTokens(parseFrontmatter(await fs.readFile(file, 'utf8')).data, servers, path.basename(file, '.md'));
  }
}

function withSelectedMcpTools(data, servers, manifest, agent) {
  refuseUnknownMcpTokens(data, servers, agent);
  const tools = data.tools;
  if (!manifest.mcp || !Array.isArray(tools)) return data;
  const kept = tools.filter((token) => {
    const parts = splitMcpToolName(token);
    return !parts || selectedFor(servers[parts.server], manifest);
  });
  return kept.length === tools.length ? data : { ...data, tools: kept };
}

// T839 (SEC-T837-03): only names that are real Opencode permission keys may reach the agent
// `permission` map. A generic name such as `read` is a real key, and `read: allow` written after
// Opencode's default read rules for `*.env` and `*.env.*` would re-allow reading them; `search`,
// `execute`, `web`, `agent` and `todo` are not Opencode keys and had no effect. So a non-MCP name is
// kept only when the manifest lists it in `permissionKeys` (fail-closed: an unlisted name is left
// out and Opencode's default applies). MCP tokens are kept unchanged.
function permissionTools(tools, cfg) {
  const keys = new Set(cfg.permissionKeys || []);
  return tools.filter((t) => splitMcpToolName(t) !== null || keys.has(t));
}

// ADR-019 D3 (Antigravity): an unknown name in an agent's `tools` list can hang the agent, so every generic name
// must be in the manifest's toolMap ("" = the client documents no such tool: left out) and a missing one stops
// the run. MCP tokens pass through and are handled by the `mcpToolNames` style.
function listedTools(tools, toolMap, agent) {
  const names = tools.flatMap((t) => {
    if (splitMcpToolName(t) !== null) return [t];
    if (!Object.prototype.hasOwnProperty.call(toolMap || {}, t)) throw new Error(`Agent ${agent}: toolMap has no entry for ${t}`);
    return toolMap[t].split(',').map((s) => s.trim()).filter(Boolean);
  });
  return [...new Set(names)];
}

function applyAgentFrontmatter(data, name, cfg) {
  const out = {};
  for (const k of cfg.keepKeys || Object.keys(data)) {
    if (data[k] !== undefined) out[k] = data[k];
  }

  let tools = data.tools;
  if (tools && !Array.isArray(tools) && typeof tools === 'object') {
    tools = Object.entries(tools)
      .filter(([, v]) => v)
      .map(([k]) => k);
  }

  if (cfg.nameFromSlug) out.name = name;

  if (cfg.tools === 'permission') {
    if (Array.isArray(tools)) out.tools = permissionTools(tools, cfg);
  } else if (cfg.tools === 'list') {
    if (Array.isArray(tools)) out.tools = listedTools(tools, cfg.toolMap, name);
  } else if (cfg.tools === 'string') {
    if (Array.isArray(tools)) {
      const toolMap = cfg.toolMap || {};
      const expanded = tools.flatMap((t) =>
        Object.prototype.hasOwnProperty.call(toolMap, t)
          ? toolMap[t].split(',').map((s) => s.trim())
          : [t]
      );
      out.tools = [...new Set(expanded)];
    }
  } else {
    if (Array.isArray(tools)) out.tools = tools;
  }
  out.tools = renderMcpToolList(out.tools, cfg.mcpToolNames);
  if (out.tools === undefined) delete out.tools;

  if (cfg.addToAll) Object.assign(out, cfg.addToAll);
  if (cfg.addToOrchestrators && (cfg.orchestratorNames || []).includes(name)) {
    Object.assign(out, cfg.addToOrchestrators);
  }

  return out;
}

// ADR-019 (Antigravity): a rule file without a valid `trigger` is dropped silently by the client. A rule for
// every file (`**`) is offered by its description (`model_decision`) and not loaded each time; any other
// `applyTo` becomes `glob`. The client splits `globs` at commas, so braces are expanded first.
function ruleTrigger(applyTo) {
  if (typeof applyTo !== 'string' || !applyTo) throw new Error('an instruction without applyTo has no trigger');
  if (applyTo === '**') return { trigger: 'model_decision' };
  const globs = splitTopLevel(applyTo).flatMap(expandBraces);
  if (globs.some((g) => /[{},]/.test(g))) throw new Error(`cannot expand applyTo: ${applyTo.slice(0, 60)}`);
  return { trigger: 'glob', globs: globs.join(', ') };
}

function splitTopLevel(text) {
  const parts = [''];
  let depth = 0;
  for (const ch of text) {
    if (ch === '{') depth += 1;
    if (ch === '}') depth -= 1;
    if (ch === ',' && depth === 0) parts.push('');
    else parts[parts.length - 1] += ch;
  }
  return parts.map((s) => s.trim()).filter(Boolean);
}

function expandBraces(glob) {
  const open = glob.indexOf('{');
  if (open === -1) return [glob];
  let depth = 0;
  let close = -1;
  for (let i = open; i < glob.length && close === -1; i += 1) {
    if (glob[i] === '{') depth += 1;
    if (glob[i] === '}' && (depth -= 1) === 0) close = i;
  }
  if (close === -1) throw new Error(`unbalanced brace in applyTo: ${glob.slice(0, 60)}`);
  const rest = expandBraces(glob.slice(close + 1));
  return splitTopLevel(glob.slice(open + 1, close)).flatMap(expandBraces)
    .flatMap((item) => rest.map((tail) => glob.slice(0, open) + item + tail));
}

function applyGenericFrontmatter(data, cfg) {
  const out = {};
  const renamed = cfg.trigger ? { ...data, ...ruleTrigger(data.applyTo) } : { ...data };
  for (const [from, to] of Object.entries(cfg.renameKeys || {})) {
    if (renamed[from] !== undefined) {
      renamed[to] = renamed[from];
      delete renamed[from];
    }
  }
  for (const k of cfg.keepKeys || Object.keys(renamed)) {
    if (renamed[k] !== undefined) out[k] = renamed[k];
  }
  return out;
}

// Per-format MCP config emitters (T677: emitMcp was one 134-line function; behaviour is unchanged).
// Each takes the servers already filtered for the platform's tags and the format name.
  // T665 placeholder-form check (the T664 token-handling design, finding F-3):
  //   vscode  `${env:VAR}` is documented through the MCP page's pointer to the variables reference
  //           and resolved by the shared configuration resolver; behaviour for an UNSET variable is unverified.
  //   cline   `${env:VAR}` is expanded by the VS Code extension (McpHub.ts expandEnvironmentVariables);
  //           an unset variable stays literal; the CLI/SDK loader was not shown to expand it (unverified).
function emitMcpVscode(filtered) {
  const servers = {};
  for (const [name, s] of Object.entries(filtered)) {
    if (s.transport === 'remote') {
      servers[name] = { type: 'http', url: mapTemplatedValue(s.url, '${env:VAR}') };
      if (s.headers) servers[name].headers = mapEnv(s.headers, '${env:VAR}');
    } else {
      servers[name] = { command: s.command, args: s.args || [] };
      if (s.cwd === 'workspace') servers[name].cwd = '${workspaceFolder}';
      if (s.env) servers[name].env = mapEnv(s.env, '${env:VAR}');
    }
  }
  return JSON.stringify({ servers }, null, 2) + '\n';
}

function emitMcpOpencode(filtered) {
  const mcp = {};
  const permission = {};
  for (const [name, s] of Object.entries(filtered)) {
    // T658: Opencode checks a permission whose action is the registered tool name
    // `<server>_<tool>`; the same cleaning as the `underscore` tool-name style. Last match wins,
    // and the agent-level rules come after this global one (docs/artifacts/mcp-server-denials-v1.md).
    for (const tool of s.denyTools || []) {
      permission[MCP_TOOL_NAME_STYLES.underscore({ server: name, tool })] = 'deny';
    }
    if (s.transport === 'remote') {
      mcp[name] = { type: 'remote', url: mapTemplatedValue(s.url, '{env:VAR}') };
      if (s.headers) mcp[name].headers = mapEnv(s.headers, '{env:VAR}');
    } else {
      mcp[name] = { type: 'local', command: [s.command, ...(s.args || [])] };
      if (s.env) mcp[name].environment = mapEnv(s.env, '{env:VAR}');
    }
  }
  return { __mcpObject: mcp, __permission: permission };
}

function emitMcpClaudeCode(filtered) {
  // Claude Code expands `${VAR}` / `${VAR:-default}` from the live process environment in
  // `command`, `args`, `env`, `url` and `headers` — it does NOT recognise VS Code's
  // `${env:VAR}` form and passes such text through literally (T517; see
  // docs/artifacts/mcp-header-url-templating-design-v2.md §3 and
  // https://code.claude.com/docs/en/mcp#environment-variable-expansion-in-mcp-json).
  const mcpServers = {};
  for (const [name, s] of Object.entries(filtered)) {
    if (s.transport === 'remote') {
      mcpServers[name] = { type: 'http', url: mapTemplatedValue(s.url, '${VAR}', true) };
      if (s.headers) mcpServers[name].headers = mapEnv(s.headers, '${VAR}', true);
    } else {
      mcpServers[name] = { command: s.command, args: s.args || [] };
      if (s.env) mcpServers[name].env = mapEnv(s.env, '${VAR}', true);
    }
    // T1013: a server's author can mark tools to load in every session; `false` keeps them behind tool search
    // (https://code.claude.com/docs/en/mcp#exempt-a-server-from-deferral). Context7 alone cost 2,200 tokens a turn.
    mcpServers[name].alwaysLoad = false;
  }
  return JSON.stringify({ mcpServers }, null, 2) + '\n';
}

function emitMcpCline(filtered) {
  const mcpServers = {};
  for (const [name, s] of Object.entries(filtered)) {
    if (s.transport === 'remote') {
      mcpServers[name] = { type: 'streamableHttp', url: mapTemplatedValue(s.url, '${env:VAR}') };
      if (s.headers) mcpServers[name].headers = mapEnv(s.headers, '${env:VAR}');
    } else {
      mcpServers[name] = { command: s.command, args: s.args || [] };
      if (s.env) mcpServers[name].env = mapEnv(s.env, '${env:VAR}');
    }
  }
  return JSON.stringify({ mcpServers }, null, 2) + '\n';
}

// ADR-019 D4: Codex and Antigravity do not expand an environment variable in a URL. Antigravity cannot take a
// header from one; Codex can, but forwards a variable to a server only under its own name. A server that needs
// more is left out of the file (the run names it), never written half-configured.
const isTemplated = (spec) => !!spec && typeof spec === 'object';

function expressible(server, format) {
  if (format !== 'codex' && format !== 'antigravity') return true;
  if (isTemplated(server.url)) return false;
  const headers = Object.entries(server.headers || {}).filter(([, v]) => isTemplated(v));
  if (format === 'antigravity') return headers.length === 0;
  const forwarded = Object.entries(server.env || {}).filter(([, v]) => isTemplated(v));
  return forwarded.every(([key, spec]) => spec.fromEnv === key && spec.wrap === undefined)
    && headers.every(([key, spec]) => spec.wrap === undefined || isBearer(key, spec));
}

const isBearer = (key, spec) => key === 'Authorization' && spec.wrap === 'Bearer {VAR}';

function literalEnv(env) {
  return Object.fromEntries(Object.entries(env || {}).filter(([, v]) => !isTemplated(v)).map(([k, v]) => [k, String(v)]));
}

// Antigravity: a value from the environment cannot be written, so its name is left out (never an empty or literal
// `${VAR}` value, which would replace the user's own). `denyTools` becomes the client's `disabledTools`.
function emitMcpAntigravity(filtered) {
  const mcpServers = {};
  for (const [name, s] of Object.entries(filtered)) {
    const entry = s.transport === 'remote' ? { serverUrl: String(s.url) } : { command: s.command, args: s.args || [] };
    if (s.transport === 'remote' && s.headers) entry.headers = literalEnv(s.headers);
    const env = literalEnv(s.env);
    if (Object.keys(env).length > 0) entry.env = env;
    if (s.denyTools) entry.disabledTools = s.denyTools;
    mcpServers[name] = entry;
  }
  return JSON.stringify({ mcpServers }, null, 2) + '\n';
}

// TOML strings: JSON's escapes are a subset of TOML's basic strings, except that TOML also refuses U+007F.
function tomlString(value) {
  return JSON.stringify(String(value)).replace(/\u007f/g, '\\u007F');
}

function tomlMultiline(value) {
  const text = String(value).replace(/\r\n/g, '\n');
  if (/[\u0000-\u0008\u000b-\u001f\u007f]/.test(text)) throw new Error('a control character cannot be written to TOML');
  return `"""\n${text.replace(/\\/g, '\\\\').replace(/"""/g, '""\\"')}"""`;
}

const tomlArray = (items) => `[${items.map(tomlString).join(', ')}]`;
const tomlKey = (key) => (/^[A-Za-z0-9_-]+$/.test(key) ? key : tomlString(key));
const tomlTable = (map) => `{ ${Object.entries(map).map(([k, v]) => `${tomlKey(k)} = ${tomlString(v)}`).join(', ')} }`;

// Codex reads a value from the environment by name only: `env_vars` forwards a variable under its own name,
// `env_http_headers` sends one as a header, `bearer_token_env_var` as `Authorization: Bearer`.
function codexHeaders(headers) {
  const lines = [];
  const literal = literalEnv(headers);
  const fromEnv = {};
  for (const [key, spec] of Object.entries(headers || {})) {
    if (!isTemplated(spec)) continue;
    if (isBearer(key, spec)) lines.push(`bearer_token_env_var = ${tomlString(spec.fromEnv)}`);
    else fromEnv[key] = spec.fromEnv;
  }
  if (Object.keys(literal).length > 0) lines.push(`http_headers = ${tomlTable(literal)}`);
  if (Object.keys(fromEnv).length > 0) lines.push(`env_http_headers = ${tomlTable(fromEnv)}`);
  return lines;
}

function codexEnv(env) {
  const forwarded = Object.entries(env || {}).filter(([, v]) => isTemplated(v));
  const lines = [];
  if (forwarded.length > 0) lines.push(`env_vars = ${tomlArray(forwarded.map(([key]) => key))}`);
  const literal = literalEnv(env);
  if (Object.keys(literal).length > 0) lines.push(`env = ${tomlTable(literal)}`);
  return lines;
}

// SEC-T1009-02: the tools of each server that at least one agent holds. Codex gives every agent the whole server,
// so the server is cut to this union. No entry for a server that an agent holds as a whole (`mcp__memory`).
async function grantedToolUnions() {
  const unions = new Map();
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    const { data } = parseFrontmatter(await fs.readFile(file, 'utf8'));
    for (const token of sourceToolList(data)) {
      const parsed = splitMcpToolName(token);
      if (parsed) unions.set(parsed.server, (unions.get(parsed.server) || new Set()).add(parsed.tool));
    }
  }
  return new Map([...unions].filter(([, tools]) => !tools.has('*')).map(([server, tools]) => [server, [...tools].sort()]));
}

// ADR-019 D3: Codex gives every agent all servers of the session, so a server that only named agents may use
// (`denyUnlessGranted`) needs an approval for each call and offers only the tools that some agent holds.
function emitMcpCodex(filtered, format, granted) {
  const out = ['# MCP servers of emage.code. Codex reads this file only in a trusted project.', ''];
  for (const [name, s] of Object.entries(filtered)) {
    out.push(`[mcp_servers.${tomlKey(name)}]`);
    if (s.transport === 'remote') out.push(`url = ${tomlString(s.url)}`, ...codexHeaders(s.headers));
    else out.push(`command = ${tomlString(s.command)}`, `args = ${tomlArray(s.args || [])}`, ...codexEnv(s.env));
    if (s.denyUnlessGranted === true) out.push('default_tools_approval_mode = "prompt"');
    if (s.denyUnlessGranted === true && granted.has(name)) out.push(`enabled_tools = ${tomlArray(granted.get(name))}`);
    if (s.denyTools) out.push(`disabled_tools = ${tomlArray(s.denyTools)}`);
    out.push('');
  }
  return out.join('\n');
}

const MCP_EMITTERS = new Map([
  ['vscode', emitMcpVscode],
  ['opencode', emitMcpOpencode],
  ['claude-code', emitMcpClaudeCode],
  ['cline', emitMcpCline],
  ['antigravity', emitMcpAntigravity],
  ['codex', emitMcpCodex],
]);

// The servers a platform's MCP file carries: selected by tag or name, and expressible in its format.
function carriedServers(servers, manifest) {
  return Object.entries(servers).filter(([, s]) => selectedFor(s, manifest) && expressible(s, manifest.mcp.format));
}

function emitMcp(servers, manifest, granted = new Map()) {
  const { format } = manifest.mcp;
  const filtered = Object.fromEntries(
    carriedServers(servers, manifest).map(([name, s]) => [name, resolveArgPlaceholders(s, manifest)])
  );
  const emitter = MCP_EMITTERS.get(format);
  if (!emitter) throw new Error(`Unknown MCP format: ${format}`);
  return emitter(filtered, format, granted);
}

// Renders one templated-value spec (see design mcp-header-url-templating-design-v1.md §3/§4)
// against a platform's own env-placeholder pattern.
//   spec: a plain literal (string/number/bool) -> returned unchanged (String(spec))
//         OR { fromEnv: VAR }                   -> template.replace('VAR', VAR)
//         OR { fromEnv: VAR, wrap: "X{VAR}Y" }   -> wrap.replace('{VAR}', <rendered above>)
//         OR { fromEnv: VAR, default: "D" }      -> with `withDefault`: VAR becomes `VAR:-D`
//         OR { fromEnv: VAR, optional: true }    -> with `withDefault`: VAR becomes `VAR:-` (T680)
//   template: the platform's own placeholder pattern, e.g. '${env:VAR}' (vscode/cline),
//             '{env:VAR}' (opencode) or '${VAR}' (claude-code)
//   withDefault: true only for the claude-code format (T665, SEC-T660-01): Claude Code passes an
//             unset `${VAR}` through as literal text and documents `${VAR:-default}`; no other
//             format is documented to honour a default, so those render as before.
function mapTemplatedValue(spec, template, withDefault = false) {
  if (spec && typeof spec === 'object' && spec.fromEnv) {
    const fallback = typeof spec.default === 'string' ? spec.default : spec.optional === true ? '' : undefined;
    const name = withDefault && fallback !== undefined ? `${spec.fromEnv}:-${fallback}` : spec.fromEnv;
    const rendered = template.replace('VAR', () => name);
    return spec.wrap ? spec.wrap.replace('{VAR}', () => rendered) : rendered;
  }
  return String(spec);
}

function mapEnv(envSpec, template, withDefault = false) {
  const out = {};
  for (const [k, v] of Object.entries(envSpec)) out[k] = mapTemplatedValue(v, template, withDefault);
  return out;
}

async function walk(dir) {
  const entries = await fs.readdir(dir, { withFileTypes: true });
  const results = [];
  for (const e of entries) {
    const full = path.join(dir, e.name);
    if (e.isDirectory()) results.push(...(await walk(full)));
    else results.push(full);
  }
  return results.sort();
}

async function writeFile(absPath, content) {
  await fs.mkdir(path.dirname(absPath), { recursive: true });
  await fs.writeFile(absPath, content);
}

const driftReports = [];
async function emitFile(absPath, content) {
  if (CHECK_ONLY) {
    const expected = Buffer.isBuffer(content) ? content : Buffer.from(content);
    let existing = null;
    try {
      existing = await fs.readFile(absPath);
    } catch {
      // missing file means drift
    }
    const matchesExactly = !!existing && existing.equals(expected);
    const matchesNormalizedText =
      !!existing && normalizeTextBuffer(existing) === normalizeTextBuffer(expected);
    if (!existing || (!matchesExactly && !matchesNormalizedText)) driftReports.push(absPath);
    return;
  }
  await writeFile(absPath, content);
}

// T672 (SEC-T672-08): every path a manifest names resolves strictly under ROOT (not ROOT itself): the
// generator `rm -rf`s outputDir and writes the rest, so a manifest with outputDir "." or "../x" must
// stop the run before the first write, like any other invalid manifest.
function assertUnderRoot(label, resolved) {
  const rootWithSep = ROOT.endsWith(path.sep) ? ROOT : ROOT + path.sep;
  if (resolved === ROOT || !resolved.startsWith(rootWithSep)) {
    throw new Error(`Refusing ${label} outside or equal to ROOT: ${resolved}`);
  }
}

function assertUnder(label, resolved, base) {
  const baseWithSep = base.endsWith(path.sep) ? base : base + path.sep;
  if (resolved === base || !resolved.startsWith(baseWithSep)) {
    throw new Error(`Refusing ${label} outside or equal to ${base}: ${resolved}`);
  }
}

// The directory a manifest's instructions are written to. A rootRelative target outside ROOT, or ROOT
// itself, is refused.
function instructionsRoot(manifest, outRoot) {
  const insMap = manifest.fileMap.instructions;
  const insRoot = insMap.rootRelative ? path.resolve(ROOT, insMap.dir) : path.resolve(outRoot, insMap.dir);
  if (insMap.rootRelative) {
    const rootWithSep = ROOT.endsWith(path.sep) ? ROOT : ROOT + path.sep;
    if (insRoot === ROOT || !insRoot.startsWith(rootWithSep)) {
      throw new Error(`Refusing rootRelative fileMap target outside or equal to ROOT: ${insRoot}`);
    }
  }
  return insRoot;
}

// T722 (SEC-T684-02): an allowlist, not a deny-list of inputs. The MCP config of a manifest lies strictly
// under its own outputDir, or is one of the two root files that a client reads from the workspace root
// (Claude Code `.mcp.json`, VS Code `.vscode/mcp.json`). Compared on the resolved path, so `x/../../.mcp.json`
// names the same exception; the overlap checks below still run on the physical form of every mcp file.
const MCP_ROOT_FILES = ['.mcp.json', path.join('.vscode', 'mcp.json')];

function assertMcpOutputFile(manifest, outRoot) {
  const resolved = path.resolve(outRoot, manifest.mcp.outputFile);
  if (MCP_ROOT_FILES.some((rel) => resolved === path.join(ROOT, rel))) return;
  assertUnder(`mcp.outputFile of ${manifest.platform} (allowed: under its outputDir, or exactly <root>/${MCP_ROOT_FILES.join(' or <root>/')})`,
    resolved, outRoot);
}

// Called from the validation pass of main(), before the first write.
function validateManifestPaths(manifest) {
  const outRoot = path.resolve(ROOT, manifest.outputDir);
  assertUnderRoot(`outputDir of ${manifest.platform}`, outRoot);
  instructionsRoot(manifest, outRoot);
  for (const [kind, map] of Object.entries(manifest.fileMap)) {
    if (kind === 'instructions' && map.rootRelative) continue;
    if (kind === 'skills' && map.sharedWith !== undefined) continue;
    assertUnder(`fileMap.${kind}.dir of ${manifest.platform}`, path.resolve(outRoot, map.dir), outRoot);
  }
  if (manifest.mcp) assertMcpOutputFile(manifest, outRoot);
  for (const extra of manifest.extras || []) {
    assertUnder(`extras.to of ${manifest.platform}`, path.resolve(outRoot, extra.to), outRoot);
    assertUnder(`extras.from of ${manifest.platform}`, path.resolve(EXTRAS, extra.from.replace(/^_extras\//, '')), EXTRAS);
  }
}

function overlaps(a, b) {
  const aSep = a.endsWith(path.sep) ? a : a + path.sep;
  const bSep = b.endsWith(path.sep) ? b : b + path.sep;
  return a === b || a.startsWith(bSep) || b.startsWith(aSep);
}

// T682 (N-5): the directories a manifest makes the generator `rm -rf`: its outputDir and, for Cline,
// the rootRelative instructions directory.
function removalTargets(manifest) {
  const outRoot = path.resolve(ROOT, manifest.outputDir);
  const owner = manifest.platform;
  const targets = [{ label: `outputDir of ${owner}`, dir: outRoot, owner }];
  if (manifest.fileMap.instructions.rootRelative) {
    targets.push({ label: `fileMap.instructions.dir of ${owner}`, dir: instructionsRoot(manifest, outRoot), owner });
  }
  return targets;
}

// T684 (SEC-T682-04): the files a manifest's mcp block writes: the config and its provenance sidecar.
// `base` is the directory the file must physically lie under besides ROOT (T937): its outputDir, or none
// for the two root files.
function mcpFiles(manifest) {
  if (!manifest.mcp) return [];
  const outRoot = path.resolve(ROOT, manifest.outputDir);
  const outPath = path.resolve(outRoot, manifest.mcp.outputFile);
  const base = MCP_ROOT_FILES.some((rel) => outPath === path.join(ROOT, rel)) ? null : outRoot;
  const owner = manifest.platform;
  return [
    { label: `mcp.outputFile of ${owner}`, dir: outPath, file: true, owner, base },
    { label: `mcp.outputFile provenance of ${owner}`, dir: outPath + '.provenance.json', file: true, owner, base },
  ];
}

// T937 (SEC-T722-05): the allowlist of assertMcpOutputFile is lexical. Each mcp file (and sidecar) must also
// lie, in its physical form, strictly under the physical ROOT and, unless it is one of the two root files,
// under its manifest's physical outputDir: a symlinked `<root>/.vscode` that leads outside ROOT is refused.
async function assertMcpFilesPhysicallyInside(files) {
  const physicalRoot = await physicalFolded(ROOT);
  for (const item of files) {
    const bases = [['the root', physicalRoot]];
    if (item.base !== null) bases.push([`its outputDir ${item.base}`, await physicalFolded(item.base)]);
    for (const [name, base] of bases) {
      const baseWithSep = base.endsWith(path.sep) ? base : base + path.sep;
      if (!item.physical.startsWith(baseWithSep)) {
        throw new Error(`Refusing ${item.label}: ${item.dir} lies physically outside ${name} (${item.physical})`);
      }
    }
  }
}

// The real path of the directory that holds `current` (it exists: `current` is a link inside it).
async function physicalParent(target, current) {
  try {
    return await fs.realpath(path.dirname(current));
  } catch (error) {
    throw new Error(`Refusing ${target}: cannot resolve ${path.dirname(current)} (${error.code || error.message})`);
  }
}

// T937 (SEC-T722-01): a link's text is resolved one component at a time from the physical directory that
// holds the link, as the kernel does: each existing component is replaced by its real path before a later
// `..` applies, so `sym/../y` (sym a symlink) is `<parent of sym's target>/y`, not the lexical `y`. A `..`
// after a component that does not exist cannot be resolved (the kernel stops there), so it is refused.
async function resolveLinkText(target, physicalDir, link) {
  const parts = link.split('/');
  let current = path.isAbsolute(link) ? path.parse(physicalDir).root : physicalDir;
  for (let i = 0; i < parts.length; i += 1) {
    if (parts[i] === '' || parts[i] === '.') continue;
    if (parts[i] === '..') {
      current = path.dirname(current);
      continue;
    }
    const next = path.join(current, parts[i]);
    try {
      current = await fs.realpath(next);
    } catch (error) {
      if (error.code !== 'ENOENT' && error.code !== 'ENOTDIR') {
        throw new Error(`Refusing ${target}: cannot resolve ${next} (${error.code || error.message})`);
      }
      const rest = parts.slice(i + 1);
      if (rest.includes('..')) {
        throw new Error(`Refusing ${target}: a symbolic link's text has '..' after ${next}, which does not exist`);
      }
      return path.join(next, ...rest);
    }
  }
  return current;
}

// T684 (SEC-T682-04): the physical, case-folded form of a path that need not exist yet, for the overlap
// checks below: the nearest existing ancestor is resolved with fs.realpath and the components below it are
// appended as given; a dangling symlink is followed by hand (readlink, its text resolved from its physical
// parent directory since T722, one component at a time since T937). The effective limit on a chain is the
// libc realpath's: it reports ELOOP, refused fail-closed (glibc follows 40 links; the CI musl image refused
// a 40-link chain, job 18698473117). MAX_LINK_HOPS (T937, SEC-T722-02: at most 40 hand hops, a 41st is
// refused) is a defensive bound for the hand loop that realpath's own limit reaches first. The result is NFC-normalised and lower-cased, so `Scripts` and `scripts` are one place on a case-insensitive file
// system; on a case-sensitive one that is a false positive, which only makes the check stricter.
// Remaining limits (documented, not closed): the check runs once before the first write, so a link
// swapped in afterwards (a race with another process) is not seen; hard links and bind mounts are not
// resolved; the folding is toLowerCase, not the file system's own table; a path that cannot be resolved
// for another reason (EACCES, ELOOP) is refused, never skipped.
const MAX_LINK_HOPS = 40;

async function physicalFolded(target) {
  let current = path.resolve(target);
  let rest = '';
  for (let hops = 0; ; ) {
    try {
      return (await fs.realpath(current) + rest).normalize('NFC').toLowerCase();
    } catch (error) {
      if (error.code !== 'ENOENT' && error.code !== 'ENOTDIR') {
        throw new Error(`Refusing ${target}: cannot resolve ${current} (${error.code || error.message})`);
      }
    }
    let link = null;
    try {
      link = await fs.readlink(current);
    } catch {
      // not a symlink: the component is simply missing
    }
    if (link !== null) {
      if (hops === MAX_LINK_HOPS) throw new Error(`Refusing ${target}: more than ${MAX_LINK_HOPS} symbolic links to follow`);
      hops += 1;
      // T722 (SEC-T684-01): a relative link is resolved from the PHYSICAL directory that holds it, as the
      // kernel does; the lexical dirname is wrong when a parent component is itself a symlink.
      current = await resolveLinkText(target, await physicalParent(target, current), link);
      continue;
    }
    const parent = path.dirname(current);
    if (parent === current) return (current + rest).normalize('NFC').toLowerCase();
    rest = path.sep + path.basename(current) + rest;
    current = parent;
  }
}

// T682 (N-5), T684 (SEC-T682-04): assertUnderRoot only keeps a path inside ROOT. A target that equals,
// contains or lies inside a generator input (knowledge, platforms, _extras, scripts, runtime, the
// generator's own directory) would be deleted before it is read, an mcp.outputFile (or its
// .provenance.json sidecar) that equals or lies inside one would overwrite it, and two manifests whose
// trees overlap would delete each other's output. Each pair is compared lexically and again in its
// physical, case-folded form (physicalFolded: a symlinked outputDir that leads into an input is caught).
// Called from the validation pass, over every manifest, before the first write.
async function assertNoOverlappingTargets(manifests) {
  const inputs = [KNOWLEDGE, PLATFORMS, EXTRAS, path.resolve(ROOT, 'scripts'), path.resolve(ROOT, 'runtime'), __dirname];
  const physicalInputs = await Promise.all(inputs.map(physicalFolded));
  const targets = manifests.flatMap(removalTargets);
  const files = manifests.flatMap(mcpFiles);
  const guarded = [...targets, ...files];
  for (const item of guarded) item.physical = await physicalFolded(item.dir);
  guarded.forEach((item, index) => {
    inputs.forEach((input, at) => {
      if (overlaps(item.dir, input) || overlaps(item.physical, physicalInputs[at])) {
        throw new Error(`Refusing ${item.label}: ${item.dir} overlaps the generator input ${input}`);
      }
    });
    if (item.file) return;
    for (const other of targets.slice(index + 1)) assertApart(item, other);
  });
  assertMcpFilesApart(files, targets);
  await assertMcpFilesPhysicallyInside(files);
}

function assertApart(item, other) {
  if (overlaps(item.dir, other.dir) || overlaps(item.physical, other.physical)) {
    throw new Error(`Refusing ${item.label}: ${item.dir} overlaps ${other.label} (${other.dir})`);
  }
}

// T722 (SEC-T684-02): an mcp file (or its sidecar) must not lie in another manifest's removal tree, which
// would delete or overwrite it, nor equal or contain the mcp file of another manifest (the two root
// exceptions are the place where that could happen).
function assertMcpFilesApart(files, targets) {
  files.forEach((item, index) => {
    for (const other of targets) if (other.owner !== item.owner) assertApart(item, other);
    for (const other of files.slice(index + 1)) if (other.owner !== item.owner) assertApart(item, other);
  });
}

// ADR-019 D3: what a Codex agent may use, in words, because the client gives it the session's tools.
const TOOL_WORDS = [
  ['read', 'read files'], ['search', 'search the project'], ['edit', 'edit files'], ['execute', 'run commands that change something'],
  ['agent', 'start other agents'], ['web', 'use the web'], ['todo', 'keep a task list'],
];

function codexLimits(tools) {
  const held = new Set(tools);
  const words = (has) => TOOL_WORDS.filter(([key]) => held.has(key) === has).map(([, text]) => text).join(', ');
  const mcp = tools.filter((t) => splitMcpToolName(t) !== null);
  const denied = words(false);
  return [
    '## Limits of this role',
    '',
    'Codex gives you every tool of the session and does not enforce these limits. Keep them yourself, and stop and report if a task needs more.',
    '',
    `- You may: ${words(true)}.`,
    ...(denied ? [`- You must not: ${denied}.`] : []),
    `- MCP tools you may call: ${mcp.length > 0 ? mcp.map((t) => `\`${t}\``).join(', ') : 'none'}.`,
    '',
    '',
  ].join('\n');
}

async function syncCodexAgents(manifest, outRoot, filesWritten) {
  const agentMap = manifest.fileMap.agents;
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    const slug = path.basename(file, '.md');
    const { data, body } = parseFrontmatter(await fs.readFile(file, 'utf8'));
    if (typeof data.description !== 'string' || !data.description) throw new Error(`Agent ${slug}: Codex needs a description`);
    const content = [
      `name = ${tomlString(slug)}`,
      `description = ${tomlString(data.description)}`,
      `developer_instructions = ${tomlMultiline(codexLimits(sourceToolList(data)) + commandsAsSkills(body.trimStart(), manifest))}`,
      '',
      '# SEC-T1009-02: no role holds the connectors of the user, and none may ask for more permissions.',
      '[features]',
      'apps = false',
      'plugins = false',
      'request_permissions_tool = false',
      '',
    ].join('\n');
    const outPath = path.join(outRoot, agentMap.dir, slug + agentMap.ext);
    await emitFile(outPath, content);
    filesWritten.push(outPath);
  }
}

// SEC-T1009-04 (Antigravity): `excludeDefaultComponents` may also leave out AGENTS.md, so each agent reads it itself,
// and an agent is told which tools of its role this client does not give it.
// TL-T1010-03: the shared agent texts expect a project search and MCP tools that an agent does not have there.
function antigravityNote(tools, listed) {
  const quote = (names) => names.map((t) => `\`${t}\``).join(', ');
  const mcp = tools.filter((t) => splitMcpToolName(t) !== null);
  return [
    '',
    '## Before you start',
    '',
    'Read `AGENTS.md` in the project root; its § Security applies to you in full. Read `.agents/rules/security-guidelines.md` before security-relevant work and `.agents/rules/git-workflow.md` before a Git command that changes something. If you cannot read them, stop and report it.',
    '',
    'The points below hold when you were started as this agent. If a skill told you to read this file and to act in this role, you keep the tools of your own session: use them within the limits of the role, and of the MCP tools only those that this section names.',
    '',
    `- You have only these tools: ${quote(listed) || 'none'}.`,
    ...(listed.includes('run_command') ? [] : ['- You cannot list or search files. Ask for the paths and the diff you need; never guess a path.']),
    ...(mcp.length === 0 ? [] : [
      `- In this client you have no MCP tool, so not these, also where the text below names them: ${quote(mcp)}. Ask the agent that started you, or the user, for their results. Never report a check as done if it needed a tool that you do not have; list it as not run.`,
    ]),
    '',
    '',
  ].join('\n');
}

// T677: syncPlatform was one 131-line function; each step below is one section of it, in the same order.
// Every step appends the paths it emitted to `filesWritten`.
async function syncAgents(manifest, outRoot, servers, filesWritten) {
  const agentMap = manifest.fileMap.agents;
  const agentCfg = manifest.frontmatter.agents;
  if (agentCfg.format === 'codex-toml') return syncCodexAgents(manifest, outRoot, filesWritten);
  const agentNames = agentCfg.tools === 'permission' ? await sourceAgentNames() : new Map();
  for (const file of await walk(path.join(KNOWLEDGE, 'agents'))) {
    if (!file.endsWith('.md')) continue;
    const baseName = path.basename(file, '.md');
    const raw = await fs.readFile(file, 'utf8');
    const parsed = parseFrontmatter(raw);
    const data = withSelectedMcpTools(parsed.data, servers, manifest, baseName);
    const newData = applyAgentFrontmatter(data, baseName, agentCfg);
    const denies = agentCfg.mcpAgentDenies === true && manifest.mcp
      ? agentMcpDenials(sourceToolList(data), newData.tools, servers, manifest)
      : { first: [], last: [] };
    denies.last = denies.last.concat(builtinDenials(sourceToolList(data), newData.tools, agentCfg));
    const fm = emitFrontmatter(newData, {
      toolsFormat: ['permission', 'string', 'list'].includes(agentCfg.tools) ? agentCfg.tools : 'array',
      denyFirst: denies.first,
      denyTools: denies.last,
      patternMaps: agentCfg.tools === 'permission' ? patternMaps(baseName, data, agentCfg, agentNames) : [],
    });
    const outPath = path.join(outRoot, agentMap.dir, baseName + agentMap.ext);
    const note = agentCfg.clientNote ? antigravityNote(sourceToolList(parsed.data), newData.tools || []) : '';
    await emitFile(outPath, fm + note + commandsAsSkills(note ? parsed.body.trimStart() : parsed.body, manifest));
    filesWritten.push(outPath);
  }
}

// T855: the `task` map of a delegating agent, then the deny-only `read` map of an agent without the generic name;
// T861: then its deny-only `external_directory` map.
function patternMaps(slug, data, cfg, agentNames) {
  const source = sourceToolList(data);
  const maps = [];
  const task = taskMap(slug, data, cfg, agentNames);
  if (task) maps.push(['task', task]);
  const keys = [['read', 'permissionReadDenyUnlessGranted'], ['external_directory', 'permissionExternalDirectoryDenyUnlessGranted']];
  for (const [key, manifestKey] of keys) {
    const rules = pathDenials(source, cfg, manifestKey);
    if (rules.some(([, a]) => a !== 'deny')) throw new Error(`${slug}: a ${key} rule other than deny`);
    if (rules.length) maps.push([key, rules]);
  }
  return maps;
}

// TD-T671-P5 (T725): every command declares `audience: authoring | target | both`. The mirrors keep
// every command (they are the authoring set); the paths of the `authoring` ones are recorded in
// `.generated-manifest.json` (`authoringOnly`), and scripts/install.sh withholds them from a target
// project. A missing or unknown value stops the run: the installer can only withhold what is declared.
const COMMAND_AUDIENCES = new Set(['authoring', 'target', 'both']);

function commandAudience(file, data) {
  const audience = data.audience;
  if (typeof audience !== 'string' || !COMMAND_AUDIENCES.has(audience)) {
    const shown = typeof audience === 'string' ? JSON.stringify(audience.slice(0, 40)) : 'none';
    throw new Error(`${path.relative(ROOT, file)}: \`audience:\` must be one of ${[...COMMAND_AUDIENCES].join(', ')} (got ${shown})`);
  }
  return audience;
}

// ADR-019 D2: where commands are skills, `/plan` in a text would name the client's own command or nothing.
function commandsAsSkills(text, manifest) {
  if (!manifest.commandPrefix) return text;
  const skill = (all, name, form) => (manifest.commandNames.has(name) ? form(manifest.commandPrefix + name) : all);
  return text
    .replace(/`commands\/([a-z][a-z-]*)\.md`/g, (all, name) => skill(all, name, (s) => `\`.agents/skills/${s}/SKILL.md\``))
    .replace(/(?<![A-Za-z0-9_.\/>-])\/([a-z][a-z-]*)(?![A-Za-z0-9_\/.-])/g, (all, name) => skill(all, name, (s) => s));
}

// The prefix and the names of the commands that a platform reads as skills, its own or the shared ones.
async function nameCommandSkills(manifests) {
  const names = new Set((await fs.readdir(path.join(KNOWLEDGE, 'commands'))).map((f) => path.basename(f, '.md')));
  for (const manifest of manifests) {
    const owner = manifests.find((m) => m.platform === manifest.fileMap.skills.sharedWith) || manifest;
    manifest.commandPrefix = owner.fileMap.commands?.skillPrefix;
    manifest.commandNames = names;
  }
}

// ADR-019 D2: a command as a skill. A skill has no argument placeholder and no `agent` field, so both become words.
// The main session does not know the text of an agent, so the line names its file on both clients.
function commandSkillBody(data, body) {
  const agent = typeof data.agent === 'string' ? data.agent : '';
  const role = agent ? `Act as the \`${agent}\` agent: first read \`.agents/agents/${agent}.md\` (Antigravity) or \`.codex/agents/${agent}.toml\` (Codex). Or delegate the task to that agent.\n` : '';
  return role + body.replaceAll('{{input}}', "(the user's input: the text given together with this skill)");
}

async function syncCommands(manifest, outRoot, filesWritten, authoringOnly) {
  const cmdMap = manifest.fileMap.commands;
  for (const file of await walk(path.join(KNOWLEDGE, 'commands'))) {
    if (!file.endsWith('.md')) continue;
    const baseName = path.basename(file, '.md');
    const raw = await fs.readFile(file, 'utf8');
    const { data, body } = parseFrontmatter(raw);
    const audience = commandAudience(file, data);
    const asSkill = cmdMap.skillPrefix !== undefined;
    const newData = applyGenericFrontmatter(asSkill ? { ...data, name: cmdMap.skillPrefix + baseName } : data, manifest.frontmatter.commands);
    const outPath = asSkill
      ? path.join(outRoot, cmdMap.dir, cmdMap.skillPrefix + baseName, 'SKILL.md')
      : path.join(outRoot, cmdMap.dir, baseName + cmdMap.ext);
    if (filesWritten.includes(outPath)) throw new Error(`command ${baseName} would overwrite ${path.relative(ROOT, outPath)}`);
    await emitFile(outPath, emitFrontmatter(newData) + (asSkill ? commandsAsSkills(commandSkillBody(data, body), manifest) : body));
    filesWritten.push(outPath);
    if (audience === 'authoring') authoringOnly.push(outPath);
  }
}

async function syncInstructions(manifest, outRoot, filesWritten) {
  const insMap = manifest.fileMap.instructions;
  const insRoot = instructionsRoot(manifest, outRoot);
  if (insMap.rootRelative) {
    if (!CHECK_ONLY) {
      await fs.rm(insRoot, { recursive: true, force: true });
    }
  }
  for (const file of await walk(path.join(KNOWLEDGE, 'instructions'))) {
    if (!file.endsWith('.md')) continue;
    const baseName = path.basename(file, '.md');
    const raw = await fs.readFile(file, 'utf8');
    const { data, body } = parseFrontmatter(raw);
    const newData = applyGenericFrontmatter(data, manifest.frontmatter.instructions);
    const outPath = path.join(insRoot, baseName + insMap.ext);
    await emitFile(outPath, emitFrontmatter(newData) + body);
    filesWritten.push(outPath);
  }
}

async function syncSkills(manifest, outRoot, filesWritten) {
  const skillMap = manifest.fileMap.skills;
  if (skillMap.sharedWith !== undefined) return;
  const skillsRoot = path.join(KNOWLEDGE, 'skills');
  for (const file of await walk(skillsRoot)) {
    const rel = path.relative(skillsRoot, file);
    const outPath = path.join(outRoot, skillMap.dir, rel);
    if (file.endsWith('SKILL.md')) {
      const raw = await fs.readFile(file, 'utf8');
      const { data, body } = parseFrontmatter(raw);
      const newData = applyGenericFrontmatter(data, manifest.frontmatter.skills);
      await emitFile(outPath, emitFrontmatter(newData) + commandsAsSkills(body, manifest));
    } else {
      const raw = await fs.readFile(file);
      await emitFile(outPath, raw);
    }
    filesWritten.push(outPath);
  }
}

async function syncMcp(manifest, outRoot, servers, filesWritten) {
  const mcpResult = emitMcp(servers, manifest, await grantedToolUnions());
  const outPath = path.resolve(outRoot, manifest.mcp.outputFile);
  if (manifest.mcp.format === 'opencode') {
    const cfg = { ...(manifest.mcp.extraFields || {}), mcp: mcpResult.__mcpObject };
    if (Object.keys(mcpResult.__permission).length > 0) cfg.permission = mcpResult.__permission;
    await emitFile(outPath, JSON.stringify(cfg, null, 2) + '\n');
  } else {
    await emitFile(outPath, mcpResult);
  }
  filesWritten.push(outPath);

  // ADR-002: emit a <mcpfile>.provenance.json sidecar recording the
  // generator-owned server-key set, so merge-mcp-json.py can diff old vs.
  // new provenance and safely prune a retired dest-only key without ever
  // touching a hand-added one. Recomputed inline (rather than changed via
  // emitMcp()'s return contract) to keep the 5 already-passing call sites'
  // return shape untouched.
  const filteredKeys = carriedServers(servers, manifest).map(([name]) => name).sort();
  const sidecarPath = outPath + '.provenance.json';
  const sidecarContent = JSON.stringify({ schemaVersion: 1, generatorOwnedKeys: filteredKeys }, null, 2) + '\n';
  await emitFile(sidecarPath, sidecarContent);
  filesWritten.push(sidecarPath);
}

async function syncExtras(manifest, outRoot, filesWritten) {
  for (const extra of manifest.extras || []) {
    const src = path.resolve(EXTRAS, extra.from.replace(/^_extras\//, ''));
    const dst = path.join(outRoot, extra.to);
    const content = await fs.readFile(src);
    await emitFile(dst, content);
    filesWritten.push(dst);
  }
}

// `authoringOnly` (T725) lists, relative to outRoot, the emitted files that only an authoring
// checkout receives; it is always present, empty where the platform ships none.
async function writeGeneratedManifest(manifest, outRoot, filesWritten, authoringOnly) {
  const manifestPath = path.join(outRoot, '.generated-manifest.json');
  const relative = (list) => list.map((f) => toPosixPath(path.relative(outRoot, f))).sort();
  const manifestContent = JSON.stringify(
    {
      generatedFrom: path.relative(ROOT, KNOWLEDGE) + '/',
      platform: manifest.platform,
      generatedAt: '<deterministic>',
      files: relative(filesWritten),
      authoringOnly: relative(authoringOnly),
    },
    null,
    2
  ) + '\n';
  await emitFile(manifestPath, manifestContent);
}

async function syncPlatform(manifest, servers) {
  const outRoot = path.resolve(ROOT, manifest.outputDir);
  const filesWritten = [];
  const authoringOnly = [];

  if (!CHECK_ONLY) {
    await fs.rm(outRoot, { recursive: true, force: true });
  }

  if (manifest.fileMap.agents) await syncAgents(manifest, outRoot, servers, filesWritten);
  if (manifest.fileMap.commands) await syncCommands(manifest, outRoot, filesWritten, authoringOnly);
  await syncInstructions(manifest, outRoot, filesWritten);
  await syncSkills(manifest, outRoot, filesWritten);
  if (manifest.mcp) await syncMcp(manifest, outRoot, servers, filesWritten);
  await syncExtras(manifest, outRoot, filesWritten);
  await writeGeneratedManifest(manifest, outRoot, filesWritten, authoringOnly);

  return filesWritten.length;
}

async function listPlatformFiles() {
  try {
    await fs.access(KNOWLEDGE);
    await fs.access(PLATFORMS);
  } catch {
    console.error(`Missing required inputs under root ${ROOT}`);
    console.error(`Expected directories: ${KNOWLEDGE} and ${PLATFORMS}`);
    process.exit(1);
  }

  // Only the manifest schema is skipped; any other `_*.json` in platforms/ is a mistake and stops the run (T672).
  const platformFiles = (await fs.readdir(PLATFORMS))
    .filter((f) => f.endsWith('.json') && f !== MANIFEST_SCHEMA_FILE)
    .sort();
  const stray = platformFiles.filter((f) => f.startsWith('_'));
  if (stray.length > 0) {
    throw new Error(`platforms/ holds ${stray.join(', ')}: only ${MANIFEST_SCHEMA_FILE} may start with an underscore`);
  }
  return platformFiles;
}

// T663 (SEC-T658-07 b): every manifest is read and validated before the first file is written.
async function loadManifests(platformFiles) {
  const manifests = [];
  for (const file of platformFiles) {
    const manifest = JSON.parse(await fs.readFile(path.join(PLATFORMS, file), 'utf8'));
    validateMcpToolNamesStyle(manifest);
    validateManifestPaths(manifest);
    manifests.push(manifest);
  }
  validateSharedSkills(manifests);
  await nameCommandSkills(manifests);
  await assertNoOverlappingTargets(manifests);
  return manifests;
}

// ADR-019 D1: `skills.sharedWith` names the platform whose generated skills this one reads; that platform must
// exist and generate its own.
function validateSharedSkills(manifests) {
  for (const manifest of manifests) {
    const owner = manifest.fileMap.skills.sharedWith;
    if (owner === undefined) continue;
    const source = manifests.find((m) => m.platform === owner);
    if (!source || !source.fileMap.skills.dir) throw new Error(`skills.sharedWith of ${manifest.platform} names no platform that generates skills: ${String(owner).slice(0, 40)}`);
  }
}

// T690: every `extraPlatforms` name of servers.yaml must be a platform that a manifest declares. Called
// from main() with all manifests (also under --platform), before the first write.
function validateExtraPlatforms(servers, manifests) {
  const known = new Set(manifests.map((m) => m.platform));
  for (const [name, server] of Object.entries(servers)) {
    const unknown = (server.extraPlatforms || []).filter((p) => !known.has(p));
    if (unknown.length > 0) {
      throw new Error(`servers.yaml: ${name}.extraPlatforms names a platform without a manifest: ${unknown.map((p) => p.slice(0, 40)).join(', ')} (known: ${[...known].sort().join(', ')})`);
    }
  }
}

// T790: run before the first write, like validateExtraPlatforms: a `{{platformDir}}` argument that a
// platform's outputDir cannot fill stops the run before any platform is written.
function validatePlatformDirs(servers, manifests) {
  for (const manifest of manifests) {
    for (const server of Object.values(servers)) {
      if (selectedFor(server, manifest)) resolveArgPlaceholders(server, manifest);
    }
  }
}

function reportResult(total) {
  if (!CHECK_ONLY) {
    console.log(`\nDone - ${total} files written.`);
    return;
  }
  if (driftReports.length) {
    console.error(`\nDRIFT DETECTED in ${driftReports.length} file(s):`);
    for (const f of driftReports.sort()) {
      console.error(`  - ${path.relative(ROOT, f)}`);
    }
    console.error('\nRun `node scripts/sync.mjs` to regenerate.');
    process.exit(1);
  }
  console.log(`\nOK - no drift across ${total} files.`);
}

async function main() {
  const platformFiles = await listPlatformFiles();
  const servers = await readServersYaml();
  let total = 0;

  const manifests = await loadManifests(platformFiles);
  validateExtraPlatforms(servers, manifests);
  validatePlatformDirs(servers, manifests);
  await validateAgentMcpTokens(servers);

  for (const manifest of manifests) {
    if (ONLY_PLATFORM && manifest.platform !== ONLY_PLATFORM) continue;
    const count = await syncPlatform(manifest, servers);
    console.log(`[${manifest.platform}] ${CHECK_ONLY ? 'checked' : 'wrote'} ${count} files -> ${manifest.outputDir}`);
    const unnamed = manifest.mcp && manifest.mcp.format === 'antigravity'
      ? carriedServers(servers, manifest).flatMap(([name, s]) => Object.entries(s.env || {}).filter(([, v]) => isTemplated(v)).map(([key]) => `${name}.${key}`)) : [];
    if (unnamed.length > 0) console.log(`[${manifest.platform}] variables not named in the file, the user sets them: ${unnamed.join(', ')}`);
    const leftOut = manifest.mcp ? Object.entries(servers).filter(([, s]) => selectedFor(s, manifest) && !expressible(s, manifest.mcp.format)) : [];
    if (leftOut.length > 0) console.log(`[${manifest.platform}] left out, the client cannot read their values from the environment: ${leftOut.map(([name]) => name).join(', ')}`);
    total += count;
  }

  reportResult(total);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
