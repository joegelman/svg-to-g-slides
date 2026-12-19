#!/usr/bin/env node
// svgslides-mcp: MCP server for svgslid.es icons and SVG → Google Slides shapes.
//
//   svgslides-mcp                       MCP over stdio (what MCP clients launch)
//   svgslides-mcp --http [--port 8787]  MCP over Streamable HTTP on 127.0.0.1:8787/mcp
//   svgslides-mcp copy <file.svg | set:name>... [--color #0066FF] [--size small|medium|large]
//   svgslides-mcp link <file.svg | set:name>... [--color ...] [--size ...]
//   svgslides-mcp payload <file.svg | set:name>...
import { callTool } from '../src/tools.js';
import { serveHttp, serveStdio } from '../src/server.js';

const argv = process.argv.slice(2);
const flag = (name, dflt) => { const i = argv.indexOf(name); return i >= 0 ? argv.splice(i, 2)[1] : dflt; };

const HELP = `svgslides-mcp: icons and SVGs into Google Slides as editable shapes (svgslid.es)

  svgslides-mcp                        run as an MCP server over stdio
  svgslides-mcp --http [--port 8787]   run as an MCP server at http://127.0.0.1:8787/mcp
  svgslides-mcp copy <file.svg | set:name>... [--color #RRGGBB] [--size small|medium|large]
                                       put them on the clipboard, then Cmd+V in Google Slides
  svgslides-mcp link <...>             print a svgslid.es Copy for Slides link
  svgslides-mcp payload <...>          print the raw Slides clipboard payload

MCP client config:  {"command": "npx", "args": ["-y", "svgslides-mcp"]}
`;

async function cli(tool) {
  const color = flag('--color');
  const size = flag('--size');
  const items = argv.slice(1);
  if (!items.length) { process.stderr.write(HELP); process.exit(2); }
  const args = { color, size, icons: [], files: [], urls: [] };
  for (const it of items) {
    if (/^https?:\/\//.test(it) && !/svgslid\.es\/icons\//.test(it)) args.urls.push(it);
    else if (/\.svg$/i.test(it)) args.files.push(it);
    else args.icons.push(it);
  }
  const res = await callTool(tool, args);
  const text = res.content[0].text;
  (res.isError ? process.stderr : process.stdout).write((tool === 'svg_to_slides_payload' && !res.isError ? res.structuredContent.payload : text) + '\n');
  process.exit(res.isError ? 1 : 0);
}

const cmd = argv[0];
if (cmd === '-h' || cmd === '--help' || cmd === 'help') process.stdout.write(HELP);
else if (cmd === 'copy') await cli('copy_for_slides');
else if (cmd === 'link') await cli('copy_for_slides_link');
else if (cmd === 'payload') await cli('svg_to_slides_payload');
else if (argv.includes('--http')) {
  const port = +flag('--port', process.env.PORT || 8787);
  const host = flag('--host', '127.0.0.1');
  await serveHttp({ port, host });
  process.stderr.write(`svgslides-mcp listening on http://${host.includes(':') ? `[${host}]` : host}:${port}/mcp\n`);
} else await serveStdio();
