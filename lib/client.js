/**
 * Browser half of dsh-omni-layout.
 *
 * Scaffold status: exposes a small, versioned global for smoke checks and
 * future debugging. Region adapters and the management panel are added in
 * the implementation milestones described in docs/design/dsh-omni-layout.md.
 */

export const name = 'dsh-omni-layout'
export const version = '0.1.0'

const API = Object.freeze({
  version,
  status: 'scaffold',
  regions: ['sidebar.top', 'sidebar.footer', 'rightbar', 'conversation.header', 'conversation.viewtabs'],
})

export function apply(ctx) {
  globalThis.__dshOmniLayout = API

  if (typeof ctx?.effect === 'function') {
    ctx.effect(() => () => {
      if (globalThis.__dshOmniLayout === API) delete globalThis.__dshOmniLayout
    })
  }
}
