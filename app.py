from __future__ import annotations
import json
import os
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote
from scripts.create_jppturismo_orcamento import generate_budget
from scripts.create_jppturismo_ordem import DEFAULT_DATA, generate
ROOT = Path(__file__).resolve().parent
ORDERS_DIR = ROOT / "output" / "pdf" / "ordens"
QUOTES_DIR = ROOT / "output" / "pdf" / "orcamentos"
ORDERS_DIR.mkdir(parents=True, exist_ok=True)
QUOTES_DIR.mkdir(parents=True, exist_ok=True)
PAGE = r"""<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>JPP Turismo - Ordem de Embarque</title>
  <link rel="manifest" href="/manifest.webmanifest">
  <meta name="theme-color" content="#0f3b5f">
  <meta name="apple-mobile-web-app-capable" content="yes">
  <meta name="apple-mobile-web-app-title" content="JPP Turismo">
  <style>
    :root {
      --ink: #162433;
      --muted: #627083;
      --line: #d7dde5;
      --soft: #f5f7fa;
      --blue: #0f3b5f;
      --gold: #b98a32;
      --red: #c82d2d;
      --white: #ffffff;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      min-height: 100vh;
      font-family: Arial, Helvetica, sans-serif;
      color: var(--ink);
      background: #eef2f6;
    }
    header {
      background: var(--white);
      border-bottom: 1px solid var(--line);
    }
    .bar {
      max-width: 1180px;
      margin: 0 auto;
      padding: 18px 22px;
      display: flex;
      justify-content: space-between;
      gap: 18px;
      align-items: center;
    }
    .brand {
      display: flex;
      align-items: baseline;
      gap: 12px;
      min-width: 220px;
    }
    .brand strong {
      font-size: 42px;
      line-height: 1;
      color: var(--blue);
      letter-spacing: 0;
    }
    .brand span {
      display: block;
      font-weight: 700;
      color: var(--gold);
      font-size: 18px;
    }
    .brand small {
      display: block;
      color: var(--blue);
      font-size: 12px;
      margin-top: 2px;
    }
    .company {
      text-align: right;
      color: var(--muted);
      font-size: 13px;
      line-height: 1.35;
    }
    main {
      max-width: 1180px;
      margin: 0 auto;
      padding: 22px;
    }
    .layout {
      display: grid;
      grid-template-columns: 1fr 320px;
      gap: 18px;
      align-items: start;
    }
    form {
      background: var(--white);
      border: 1px solid var(--line);
      border-radius: 8px;
      overflow: hidden;
    }
    .section {
      padding: 18px;
      border-bottom: 1px solid var(--line);
    }
    .section:last-child { border-bottom: 0; }
    h1, h2 {
      margin: 0;
      letter-spacing: 0;
    }
    h1 {
      font-size: 22px;
      line-height: 1.2;
    }
    h2 {
      font-size: 14px;
      text-transform: uppercase;
      color: var(--blue);
      margin-bottom: 14px;
    }
    .grid {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
    }
    .span-2 { grid-column: span 2; }
    .span-3 { grid-column: span 3; }
    .span-4 { grid-column: span 4; }
    .tabs {
      display: flex;
      gap: 8px;
      padding: 0 18px 14px;
      background: var(--white);
      border-bottom: 1px solid var(--line);
      flex-wrap: wrap;
    }
    .tabs button {
      min-height: 36px;
      padding: 8px 12px;
      background: var(--white);
      color: var(--blue);
      border: 1px solid var(--line);
    }
    .tabs button.active {
      background: var(--blue);
      color: var(--white);
      border-color: var(--blue);
    }
    .tab-panel.hidden {
      display: none;
    }
    .manual-content.hidden {
      display: none;
    }
    label {
      display: grid;
      gap: 5px;
      color: var(--muted);
      font-size: 12px;
      font-weight: 700;
    }
    input, textarea {
      width: 100%;
      min-width: 0;
      border: 1px solid var(--line);
      border-radius: 6px;
      padding: 10px 11px;
      font: inherit;
      color: var(--ink);
      background: var(--white);
    }
    textarea {
      min-height: 42px;
      resize: vertical;
    }
    .paste-area {
      min-height: 260px;
      line-height: 1.45;
    }
    .suggestions {
      display: grid;
      gap: 10px;
      margin-top: 14px;
    }
    .suggestion {
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 12px;
      background: var(--soft);
      display: grid;
      gap: 8px;
    }
    .suggestion strong {
      font-size: 14px;
      color: var(--ink);
    }
    .suggestion p {
      margin: 0;
      color: var(--muted);
