<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>blackhole.py — Meteorite Belt & Code Galaxy (Full Web)</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet" />
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body {
      margin: 0; padding: 0; width: 100%; height: 100%;
      overflow: hidden; background: #03050d; color: #f1f5f9;
      font-family: 'Inter', sans-serif;
    }
    .font-mono-code {
      font-family: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
      -webkit-font-smoothing: antialiased;
    }
    input[type="range"].cyber-slider {
      -webkit-appearance: none; appearance: none; height: 4px;
      background: rgba(255, 255, 255, 0.2); border-radius: 9999px; outline: none;
    }
    input[type="range"].cyber-slider::-webkit-slider-thumb {
      -webkit-appearance: none; appearance: none; width: 12px; height: 12px;
      border-radius: 50%; background: #f4ba4c; box-shadow: 0 0 8px rgba(244, 186, 76, 0.9); cursor: pointer;
    }
    #divider {
      height: 6px; cursor: row-resize; background: #0f172a;
      border-top: 1px solid rgba(255,255,255,0.16);
      border-bottom: 1px solid rgba(255,255,255,0.16);
      display: flex; align-items: center; justify-content: center;
      flex-shrink: 0; z-index: 20; touch-action: none;
    }
    #divider::after { content: ""; width: 44px; height: 2px; border-radius: 9999px; background: rgba(255,255,255,0.45); }
    #divider:hover, #divider.dragging { background: rgba(244,186,76,0.28); }
    #code-scroll::-webkit-scrollbar { width: 6px; height: 6px; }
    #code-scroll::-webkit-scrollbar-track { background: #020617; }
    #code-scroll::-webkit-scrollbar-thumb { background: rgba(148,163,184,0.35); border-radius: 9999px; }
    .panel-hidden { display: none !important; }
    .code-line { display: flex; line-height: 1.5; white-space: pre; font-size: 11.5px; font-weight: 500; }
    @media (min-width: 768px) { .code-
