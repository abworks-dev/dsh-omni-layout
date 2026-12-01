/**
 * Host half of dsh-omni-layout.
 *
 * The layout manager is a browser-side plugin: all UI and DOM observation
 * happen in lib/client.js. The host half is intentionally a no-op so the
 * package can be loaded by the standard DSH plugin tree without adding a
 * host service before one is needed.
 */
export function apply() {}
