#!/bin/sh
# Bundles the official MCP Apps host bridge for host.html (not committed).
set -e
cd "$(dirname "$0")"
tmp=$(mktemp -d)
cd "$tmp" && npm init -y >/dev/null && npm install --silent @modelcontextprotocol/ext-apps esbuild
printf "import { AppBridge, PostMessageTransport } from '@modelcontextprotocol/ext-apps/app-bridge';\nwindow.AppBridge = AppBridge;\nwindow.PostMessageTransport = PostMessageTransport;\n" > entry.js
npx esbuild entry.js --bundle --format=iife --outfile="$OLDPWD/host-bundle.js" --log-level=warning
