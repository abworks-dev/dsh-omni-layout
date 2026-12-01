/**
 * Browser half of dsh-omni-layout.
 *
 * Scaffold status: exposes a small, versioned global for smoke checks and
 * future debugging. Region adapters and the management panel are added in
 * the implementation milestones described in docs/design/dsh-omni-layout.md.
 */

export const name = 'dsh-omni-layout'
export const version = '0.1.0'

/** Base layout regions: stable in v1, `tier: 'base'`. */
export const BASE_REGIONS = Object.freeze([
  'sidebar.top',
  'sidebar.footer',
  'rightbar',
  'conversation.header',
  'conversation.viewtabs',
])

/** Extension layout regions: adapter-backed in v0.2, `tier: 'extension'`. */
export const EXTENSION_REGIONS = Object.freeze([
  'conversation.composer',
  'conversation.message-actions',
  'conversation.session-panel',
  'settings',
  'sidebar.workspaces',
  'shell.bottom',
  'conversation.hero.options',
])

/** Region descriptors consumed by the runtime and diagnostics UI. */
export const REGIONS = Object.freeze([
  ...BASE_REGIONS.map((id) => Object.freeze({ id, tier: 'base' })),
  ...EXTENSION_REGIONS.map((id) => Object.freeze({ id, tier: 'extension' })),
])

const API = Object.freeze({
  version,
  status: 'scaffold',
  regions: REGIONS,
  baseRegions: BASE_REGIONS,
  extensionRegions: EXTENSION_REGIONS,
})

export function apply(ctx) {
  globalThis.__dshOmniLayout = API

  if (typeof ctx?.effect === 'function') {
    ctx.effect(() => () => {
      if (globalThis.__dshOmniLayout === API) delete globalThis.__dshOmniLayout
    })
  }
}
