import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

process.chdir(fileURLToPath(new URL('../', import.meta.url)));
const version = '1.1.1';
const date = '2026-12-27';
const author = 'omoriray';
const read = path => readFileSync(path, 'utf8');
const problems = /warning:|(?:LaTeX|Package \S+|Class \S+) Warning|Overfull|Underfull|already defined|duplicate (?:anchor|destination)|undefined (?:references|citations)|^!|^error:/im;

function inspect(path) {
  if (statSync(path).isDirectory()) {
    for (const name of readdirSync(path)) inspect(join(path, name));
    return;
  }
  if (path.toLowerCase().endsWith('.pdf')) return;
  const bytes = readFileSync(path);
  const bad = bytes.findIndex(b => b > 127 || b === 0);
  assert.equal(bad, -1, path + ' invalid text byte at ' + bad);
  if (path.endsWith('.log')) assert.doesNotMatch(read(path), problems, path);
}
for (const path of ['paper', 'scripts', '.gitignore', 'README.md', 'CITATION.cff', '.zenodo.json', '.github']) {
  inspect(path);
}

const main = read('paper/main.tex');
const submission = read('paper/tlms-submission.tex');
assert.ok(submission === main, 'Manuscript drift');
for (const path of ['paper/main.tex', 'README.md', 'CITATION.cff', '.zenodo.json']) {
  assert.doesNotMatch(read(path), /\b(?:draft|pending|placeholder|TBD|TODO|to be confirmed|subject to human review|awaiting review)\b/i, path);
}
assert.ok(main.includes('\\date{December 27, 2026 (v' + version + ')}'));
assert.ok(main.includes('hypertexnames=false'));

function keys(source, pattern) {
  return [...source.matchAll(pattern)].flatMap(m => m[1].split(',').map(x => x.trim()));
}
for (const source of [main, submission]) {
  assert.doesNotMatch(source, /(?:\.github|scripts)[/\\]|\.(?:py|mjs|js|sh|ps1)\b/i, 'Script path in prose');
  const tex = source.replace(/(?<!\\)%.*$/gm, '');
  assert.deepEqual(tex.match(/\\author\b/g), ['\\author']);
  assert.ok(tex.includes('\\author{' + author + '}'));
  assert.deepEqual(tex.match(/pdfauthor\s*=/g), ['pdfauthor=']);
  assert.ok(tex.includes('pdfauthor={' + author + '}'));
  assert.ok(tex.replace(/\s+/g, ' ').includes(
    'omoriray is the sole author and takes full responsibility for this paper. ' +
    'OpenAI and Gemini assisted with mathematical research, drafting, internal adversarial auditing and computational verification.'));
  const labels = keys(tex, /\\label\{([^}]+)\}/g);
  const bib = keys(tex, /\\bibitem(?:\[[^\]]*\])?\{([^}]+)\}/g);
  const cites = keys(tex, /\\cite(?:\[[^\]]*\])?\{([^}]+)\}/g);
  const refs = keys(tex, /\\(?:eqref|ref|pageref|autoref|cref|Cref)\*?\{([^}]+)\}/g);
  assert.equal(new Set(labels).size, labels.length, 'Duplicate label');
  assert.equal(new Set(bib).size, bib.length, 'Duplicate bibliography key');
  for (const key of ['Feng', 'Corbett', 'MM', 'HT']) assert.ok(bib.includes(key), 'Missing source ' + key);
  assert.ok(tex.includes('\\begin{maintheorem}'));
  assert.ok(tex.includes('\\tableofcontents') && tex.includes('\\setcounter{tocdepth}{1}'));
  for (const key of refs) assert.ok(labels.includes(key), 'Unresolved reference ' + key);
  for (const key of cites) assert.ok(bib.includes(key), 'Unresolved citation ' + key);
  for (const key of bib) assert.ok(cites.includes(key), 'Uncited entry ' + key);
}
const verifier = read('scripts/verify_certificates.py');
assert.ok(verifier.includes('GL(2) v' + version));
for (const [title, name] of [
  ['Half-window cosine', 'PRIMAL'], ['Extended-window cosine', 'A'],
  ['Half-window periodic dual', 'DUAL'], ['Threshold periodic dual', 'THRESHOLD_DUAL'],
]) {
  const block = main.split('\\textbf{' + title + ' array}')[1].split('\\begin{verbatim}')[1];
  const array = verifier.split('\n' + name + ' = (')[1].split(')')[0];
  assert.deepEqual(block.split('\\end{verbatim}')[0].match(/-?\d+/g), array.match(/-?\d+/g), title);
}
const metadata = JSON.parse(read('.zenodo.json'));
assert.equal(metadata.version, version);
assert.equal(metadata.publication_date, date);
assert.deepEqual(metadata.creators, [{ name: author }]);
const cff = read('CITATION.cff');
assert.ok(cff.includes('version: ' + version) && cff.includes('date-released: ' + date));
assert.ok(cff.includes('title: "' + metadata.title + '"'));
for (const path of ['README.md', '.gitignore', '.github/workflows/ci.yml']) {
  const data = read(path);
  for (const token of [version, date, author]) assert.ok(data.includes(token), path + ' missing ' + token);
}
const authorBlocks = [...cff.matchAll(/^( *)authors:\r?\n((?:\1  .*\r?\n)+)/gm)];
assert.deepEqual(authorBlocks.map(m => m[2].trim()), Array(2).fill('- name: ' + author));
execFileSync('python', ['-B', 'scripts/verify_certificates.py'], { stdio: 'inherit' });
console.log('PASS ASCII, manuscript sync, labels, citations, release metadata and available logs');

