const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { createHash } = require('node:crypto');
const { inflateSync } = require('node:zlib');

const [packageDir, projectDir] = process.argv.slice(2);
const indexName = 'media-f2aa3e82c6132ac65a4b.json';
const indexBytes = fs.readFileSync(path.join(packageDir, indexName));
const hash = bytes => createHash('sha256').update(bytes).digest('hex').slice(0, 20);
assert.equal('media-' + hash(indexBytes) + '.json', indexName);
const index = JSON.parse(indexBytes);
const project = read('video.json');
const declaredAssets = new Set();
const scenes = ['video.json', ...project.units.map(unit => unit.src)];

function read(relative) {
  return JSON.parse(fs.readFileSync(path.join(projectDir, relative)));
}

for (const relative of scenes) {
  const scene = read(relative);
  const directory = path.posix.dirname(relative);
  for (const layerFile of scene.layerFiles || []) scenes.push(path.posix.join(directory, layerFile));
  for (const asset of Object.values(scene.assets || {})) declaredAssets.add(path.posix.join(directory, asset.src));
}
assert.deepEqual([...declaredAssets].sort(), Object.keys(index).sort());
assert.equal(declaredAssets.size, 2095);
assert.equal(project.frameCount, 22081);
assert.equal(project.fps, 30);

const bundles = new Map();
function bundle(name) {
  assert.match(name, /^[a-f0-9]{20}\.bin$/);
  if (!bundles.has(name)) {
    const bytes = fs.readFileSync(path.join(packageDir, 'media', name));
    assert.equal(hash(bytes) + '.bin', name);
    bundles.set(name, bytes);
  }
  return bundles.get(name);
}

for (const [relative, [name, start, end, , compressed]] of Object.entries(index)) {
  assert.match(relative, /^assets\/(?:[a-z0-9_.-]+\/)*[a-z0-9_.-]+\.(?:png|webp|jpe?g|wav|mp3|ogg|json)$/i);
  assert(!relative.split('/').some(part => part === '.' || part === '..'));
  const packed = Array.isArray(name) ? Buffer.concat(name.map(bundle)) : bundle(name).subarray(start, end);
  assert.equal(packed.length, end - start);
  const destination = path.join(projectDir, relative);
  fs.mkdirSync(path.dirname(destination), { recursive: true });
  fs.writeFileSync(destination, compressed ? inflateSync(packed) : packed);
}

console.log('Restored ' + declaredAssets.size + ' verified Direction assets.');
