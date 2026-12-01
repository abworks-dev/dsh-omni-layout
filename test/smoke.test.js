import assert from 'node:assert/strict'
import { existsSync, readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'
import test from 'node:test'

import { BASE_REGIONS, EXTENSION_REGIONS, REGIONS } from '../lib/client.js'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'))

test('package identity and entry points', () => {
  assert.equal(pkg.name, 'dsh-omni-layout')
  assert.equal(pkg.type, 'module')
  assert.equal(pkg.exports['.'].default, './lib/index.js')
  assert.equal(pkg.exports['./client'].default, './lib/client.js')
  assert.equal(pkg.dsh.client.platform, 'web')
  assert.equal(pkg.dsh.bundle.patch, './cordis.patch.yml')
})

test('runtime files exist', () => {
  for (const file of ['lib/index.js', 'lib/client.js', 'cordis.patch.yml', 'README.md']) {
    assert.ok(existsSync(join(root, file)), `${file} should exist`)
  }
})

test('design documents are present', () => {
  for (const file of ['docs/design/dsh-omni-layout.md', 'docs/design/dsh-omni-layout-appendix.md', 'docs/design/region-map.md']) {
    assert.ok(existsSync(join(root, file)), `${file} should exist`)
  }
})

test('regions use base/extension tiers', () => {
  assert.equal(BASE_REGIONS.length, 5)
  assert.equal(EXTENSION_REGIONS.length, 7)
  assert.deepEqual(REGIONS.map((region) => region.id), [...BASE_REGIONS, ...EXTENSION_REGIONS])

  for (const region of REGIONS) {
    const expectedTier = BASE_REGIONS.includes(region.id) ? 'base' : 'extension'
    assert.equal(region.tier, expectedTier, `${region.id} should be tier ${expectedTier}`)
  }
})
