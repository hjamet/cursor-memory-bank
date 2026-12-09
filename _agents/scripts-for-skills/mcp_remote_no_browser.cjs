'use strict';
// Preload Node.js (`NODE_OPTIONS=--require=...`) pour `mcp-remote-client` :
// bloque uniquement le lancement automatique d'un onglet navigateur visible
// par le paquet `open` (qui volerait le focus), afin que l'agent puisse ouvrir
// l'URL OAuth imprimee sur stderr dans un onglet furtif MCP Playwright.
const cp = require('node:child_process');
const path = require('node:path');
const { EventEmitter } = require('node:events');

const origSpawn = cp.spawn;
cp.spawn = function patchedSpawn(command, args, options) {
  const base = path.basename(String(command || '')).toLowerCase();
  const argList = Array.isArray(args) ? args : [];
  const isWinOpener = (base === 'powershell.exe' || base === 'powershell') && argList.includes('-EncodedCommand');
  const isUnixOpener = base === 'open' || base === 'xdg-open';
  if (isWinOpener || isUnixOpener) {
    const fake = new EventEmitter();
    fake.pid = undefined;
    fake.stdout = null;
    fake.stderr = null;
    fake.stdin = null;
    fake.unref = () => {};
    fake.kill = () => true;
    process.nextTick(() => fake.emit('exit', 1, null));
    return fake;
  }
  return origSpawn.apply(this, arguments);
};
