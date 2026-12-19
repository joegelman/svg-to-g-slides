// Put a Google Slides clipboard bundle on this computer's clipboard, so a plain Cmd+V / Ctrl+V in a
// Slides tab pastes native shapes.
//
// When a page calls clipboardData.setData() with a type of its own (Slides' drawing type is
// application/x-vnd.google-docs-drawings-object+wrapped), Chrome stores every such type together
// in one system clipboard item, "web custom data": a base::Pickle holding a uint32 count and then,
// per entry, the type and the value as UTF-16 strings. On paste, Chrome unpacks it back into the
// page's clipboardData. Writing that item ourselves is the same as the page having copied it.
// Checked byte for byte against Chrome 158's own copy, and by pasting into Chrome (Linux, X11).
//
//   macOS    NSPasteboard type org.chromium.web-custom-data   (osascript, JavaScript for Automation)
//   Windows  clipboard format "Chromium Web Custom MIME Data Format"   (PowerShell, WinForms)
//   Linux    target chromium/x-web-custom-data   (wl-copy on Wayland, xclip on X11)
import { spawn } from 'node:child_process';
import { mkdtempSync, openSync, closeSync, writeFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

// base::Pickle: uint32 payload size, then the payload in 4-byte-aligned fields.
export function webCustomData(entries) {
  const parts = [];
  const u32 = (n) => { const b = Buffer.alloc(4); b.writeUInt32LE(n >>> 0); parts.push(b); };
  const str16 = (s) => {
    const units = Buffer.from(String(s), 'utf16le');
    u32(units.length / 2);
    parts.push(units);
    const pad = (4 - (units.length % 4)) % 4;
    if (pad) parts.push(Buffer.alloc(pad));
  };
  const list = Object.entries(entries);
  u32(list.length);
  for (const [k, v] of list) { str16(k); str16(v); }
  const payload = Buffer.concat(parts);
  const head = Buffer.alloc(4);
  head.writeUInt32LE(payload.length);
  return Buffer.concat([head, payload]);
}

const MAC_JXA = `ObjC.import('AppKit');
function run(argv) {
  const data = $.NSData.dataWithContentsOfFile(argv[0]);
  if (!data || data.isNil()) return 'no data';
  const pb = $.NSPasteboard.generalPasteboard;
  pb.clearContents;
  return pb.setDataForType(data, 'org.chromium.web-custom-data') ? 'ok' : 'refused';
}`;

const WIN_PS = `$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
$bytes = [System.IO.File]::ReadAllBytes($args[0])
$ms = New-Object System.IO.MemoryStream(,$bytes)
$do = New-Object System.Windows.Forms.DataObject
$do.SetData('Chromium Web Custom MIME Data Format', $false, $ms)
[System.Windows.Forms.Clipboard]::SetDataObject($do, $true)
'ok'`;

function run(cmd, args, { stdinFile, detach = false } = {}) {
  return new Promise((resolve) => {
    const fd = stdinFile ? openSync(stdinFile, 'r') : 'ignore';
    let out = '';
    // xclip and wl-copy fork a child that keeps serving the clipboard; don't wait on its pipes.
    const p = spawn(cmd, args, { stdio: [fd, detach ? 'ignore' : 'pipe', detach ? 'ignore' : 'pipe'], detached: detach, windowsHide: true });
    if (!detach) { p.stdout.on('data', (d) => (out += d)); p.stderr.on('data', (d) => (out += d)); }
    p.on('error', (e) => { if (typeof fd === 'number') closeSync(fd); resolve({ code: -1, out: e.code === 'ENOENT' ? 'not found' : e.message }); });
    p.on('exit', (code) => { if (typeof fd === 'number') closeSync(fd); if (detach) p.unref(); resolve({ code, out: out.trim() }); });
  });
}

const LINUX_TYPE = 'chromium/x-web-custom-data';

export async function writeSlidesClipboard(bundle, platform = process.platform) {
  const bytes = webCustomData(bundle);
  const dir = mkdtempSync(join(tmpdir(), 'svgslides-'));
  const file = join(dir, 'clip.bin');
  writeFileSync(file, bytes);
  try {
    if (platform === 'darwin') {
      const script = join(dir, 'clip.js');
      writeFileSync(script, MAC_JXA);
      const r = await run('osascript', ['-l', 'JavaScript', script, file]);
      if (r.out === 'ok') return { ok: true, via: 'macOS pasteboard', bytes: bytes.length };
      return { ok: false, error: `osascript: ${r.out || 'exit ' + r.code}` };
    }
    if (platform === 'win32') {
      const script = join(dir, 'clip.ps1');
      writeFileSync(script, WIN_PS);
      const r = await run('powershell.exe', ['-NoProfile', '-NonInteractive', '-STA', '-ExecutionPolicy', 'Bypass', '-File', script, file]);
      if (/\bok\b/.test(r.out)) return { ok: true, via: 'Windows clipboard', bytes: bytes.length };
      return { ok: false, error: `PowerShell: ${r.out || 'exit ' + r.code}` };
    }
    const tries = [];
    if (process.env.WAYLAND_DISPLAY) tries.push(['wl-copy', ['--type', LINUX_TYPE], 'wl-copy']);
    if (process.env.DISPLAY) tries.push(['xclip', ['-selection', 'clipboard', '-t', LINUX_TYPE, '-i', file], 'xclip']);
    const why = [];
    for (const [cmd, args, name] of tries) {
      const r = await run(cmd, args, { stdinFile: cmd === 'wl-copy' ? file : null, detach: true });
      if (r.code === 0) return { ok: true, via: name, bytes: bytes.length };
      why.push(`${name}: ${r.out || 'exit ' + r.code}`);
    }
    return { ok: false, error: tries.length ? why.join('; ') : 'No display found. Install wl-clipboard (Wayland) or xclip (X11).' };
  } finally {
    // xclip and wl-copy read the file before they exit; the macOS and Windows helpers are done.
    setTimeout(() => rmSync(dir, { recursive: true, force: true }), platform === 'linux' ? 2000 : 0).unref?.();
  }
}
