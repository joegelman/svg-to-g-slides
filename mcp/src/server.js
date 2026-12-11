import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { StreamableHTTPServerTransport } from '@modelcontextprotocol/sdk/server/streamableHttp.js';
import { CallToolRequestSchema, ErrorCode, ListResourcesRequestSchema, ListResourceTemplatesRequestSchema, ListToolsRequestSchema, McpError, ReadResourceRequestSchema } from '@modelcontextprotocol/sdk/types.js';
import { createServer as httpServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SERVER, UI_MIME, callTool, toolList, uiResource } from './tools.js';

const PKG = JSON.parse(readFileSync(join(dirname(fileURLToPath(import.meta.url)), '..', 'package.json'), 'utf8'));

export function createServer() {
  const server = new Server(
    { name: SERVER.name, title: SERVER.title, version: PKG.version, websiteUrl: 'https://svgslid.es/mcp' },
    { capabilities: { tools: { listChanged: false }, resources: { listChanged: false }, extensions: { 'io.modelcontextprotocol/ui': { mimeTypes: [UI_MIME] } } },
      instructions: SERVER.instructions },
  );
  server.setRequestHandler(ListToolsRequestSchema, async () => ({ tools: toolList('local') }));
  server.setRequestHandler(ListResourcesRequestSchema, async () => ({ resources: [uiResource().entry] }));
  server.setRequestHandler(ListResourceTemplatesRequestSchema, async () => ({ resourceTemplates: [] }));
  server.setRequestHandler(ReadResourceRequestSchema, async (req) => {
    const { entry, content } = uiResource();
    if (req.params.uri !== entry.uri) throw new McpError(-32002, `Resource not found: ${req.params.uri}`);
    return { contents: [content] };
  });
  server.setRequestHandler(CallToolRequestSchema, async (req) => {
    const res = await callTool(req.params.name, req.params.arguments);
    if (!res) throw new McpError(ErrorCode.InvalidParams, `Unknown tool: ${req.params.name}`);
    return res;
  });
  return server;
}

export async function serveStdio() {
  await createServer().connect(new StdioServerTransport());
}

// Streamable HTTP, stateless, on this computer only by default. Each request gets a fresh server.
export function serveHttp({ port = 8787, host = '127.0.0.1' } = {}) {
  const local = ['127.0.0.1', 'localhost', '::1'].includes(host);
  const http = httpServer(async (req, res) => {
    const path = new URL(req.url, 'http://x').pathname;
    if (path !== '/mcp') { res.writeHead(404).end('Not found. The MCP endpoint is /mcp.'); return; }
    if (req.method !== 'POST') { res.writeHead(405, { Allow: 'POST' }).end(); return; }
    let body = '';
    for await (const chunk of req) body += chunk;
    let json;
    try { json = JSON.parse(body); } catch { res.writeHead(400, { 'Content-Type': 'application/json' }).end(JSON.stringify({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } })); return; }
    const server = createServer();
    const transport = new StreamableHTTPServerTransport({
      sessionIdGenerator: undefined, enableJsonResponse: true,
      // A server on 127.0.0.1 can still be reached by a web page through DNS rebinding; only answer to local names.
      ...(local ? { enableDnsRebindingProtection: true, allowedHosts: [`127.0.0.1:${port}`, `localhost:${port}`, `[::1]:${port}`] } : {}),
    });
    res.on('close', () => { transport.close(); server.close(); });
    await server.connect(transport);
    await transport.handleRequest(req, res, json);
  });
  return new Promise((resolve) => http.listen(port, host, () => resolve(http)));
}
