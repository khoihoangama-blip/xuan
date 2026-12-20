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
    @media (min-width: 768px) { .code-line { font-size: 12.5px; } }
    .code-ln { width: 42px; flex-shrink: 0; text-align: right; padding-right: 12px; color: rgba(148,163,184,0.68); user-select: none; }
    .code-txt { color: #e2e8f0; }
    .code-cmt { color: #7dd3fc; }
  </style>
</head>
<body class="select-none">

  <!-- THANH ĐIỀU KHIỂN GÓC TRÁI -->
  <div class="fixed top-3 left-3 z-50 flex flex-col gap-2 max-w-[94vw] sm:max-w-xs">
    <div class="flex flex-wrap items-center gap-1.5 p-1.5 rounded-2xl border border-white/15 bg-black/75 backdrop-blur-md shadow-2xl">
      <button id="btn-visual" type="button"
        class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-amber-500/25 text-amber-200 border border-amber-400/40 hover:bg-amber-500/35">
        <span id="dot-visual" class="w-2 h-2 rounded-full bg-amber-400 shadow-[0_0_6px_#fbbf24]"></span>Hình ảnh
      </button>
      <button id="btn-code" type="button"
        class="flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-sky-500/20 text-sky-200 border border-sky-400/40 hover:bg-sky-500/30">
        <span id="dot-code" class="w-2 h-2 rounded-full bg-sky-400 shadow-[0_0_6px_#38bdf8]"></span>Code
      </button>
      <button id="btn-play" type="button"
        class="px-2.5 py-1.5 rounded-xl text-xs font-medium bg-white/10 text-white border border-white/15 hover:bg-white/20">
        Tạm dừng
      </button>
      <button id="btn-gear" type="button"
        class="px-2 py-1.5 rounded-xl text-xs font-medium bg-white/5 text-slate-300 border border-white/10 hover:bg-white/15">
        ⚙
      </button>
    </div>

    <div id="adv-panel" class="hidden flex-col gap-2.5 p-3 rounded-2xl border border-white/15 bg-black/85 backdrop-blur-xl shadow-2xl text-xs">
      <div class="flex items-center justify-between border-b border-white/10 pb-2 font-mono-code">
        <span>FPS: <b id="stat-fps" class="text-sky-300">60</b></span>
        <span>t=<b id="stat-time" class="text-amber-300">0.0s</b></span>
      </div>
      <div class="flex flex-col gap-1">
        <div class="flex justify-between">
          <span class="text-slate-300">Pha:</span>
          <span id="stat-phase" class="text-amber-300 font-mono-code text-[11px]">DRIFT_DUST</span>
        </div>
        <input id="slider-t" type="range" min="0" max="1000" value="0" class="cyber-slider w-full" />
        <div class="flex flex-wrap gap-1 pt-1">
          <button data-t="1.6" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-cyan-500/30 text-[10px]">Code Tear</button>
          <button data-t="3.0" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-sky-500/30 text-[10px]">Mở mắt</button>
          <button data-t="9.5" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-amber-500/30 text-[10px]">Tia & Vành</button>
          <button data-t="13.5" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-orange-500/30 text-[10px]">Thiên thạch</button>
          <button data-t="21.1" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-yellow-500/30 text-[10px]">Big Bang</button>
          <button data-t="26.2" class="jump-btn px-1.5 py-0.5 rounded bg-white/10 hover:bg-fuchsia-500/30 text-[10px]">4 Nhánh Code</button>
        </div>
      </div>
      <div class="flex gap-1.5 pt-1 border-t border-white/10">
        <button id="btn-cam" class="flex-1 py-1.5 rounded-xl bg-sky-500/20 text-sky-200 border border-sky-400/30 text-[11px]">3D Auto: BẬT</button>
        <button id="btn-reset" class="px-3 py-1.5 rounded-xl bg-white/10 text-slate-200 border border-white/15 text-[11px]">Đặt lại</button>
      </div>
    </div>
  </div>

  <!-- LAYOUT CHIA 2 PHẦN -->
  <div class="flex flex-col w-full h-full">
    <div id="visual-panel" class="relative w-full overflow-hidden bg-[#03050d]" style="height: 62%;">
      <canvas id="c" class="block w-full h-full cursor-grab active:cursor-grabbing"></canvas>
      <div class="pointer-events-none absolute bottom-2 right-3 text-[10px] font-mono-code text-white/60 bg-black/50 px-2 py-0.5 rounded-full border border-white/15 hidden sm:block">
        <span id="corner-info">meteor_v6 · 3D auto · 60 FPS</span>
      </div>
    </div>
    <div id="divider" title="Kéo để chỉnh tỷ lệ Hình ảnh / Code"></div>
    <div id="code-panel" class="relative w-full overflow-hidden bg-[#020617]" style="height: calc(38% - 6px);">
      <div id="code-scroll" class="w-full h-full overflow-y-auto overflow-x-auto px-3 sm:px-5 py-2 font-mono-code select-text">
        <div id="code-inner"></div>
      </div>
    </div>
  </div>

<script>
(() => {
  // =========================================================================
  // 1. TIMELINE 38s & CẤU HÌNH ĐẦY ĐỦ TỪ blackhole.py
  // =========================================================================
  const T_CYCLE = 38.0;
  const PHASES = [
    { name: "DRIFT_DUST",       start: 0.0,  end: 1.2 },
    { name: "CODE_TEAR",        start: 1.2,  end: 2.4 },
    { name: "EYE_AWAKENING",    start: 2.4,  end: 5.6 },
    { name: "RING_EMERGENCE",   start: 5.6,  end: 13.0 },
    { name: "METEOR_BELT_RING", start: 13.0, end: 16.8 },
    { name: "COLLAPSE_SLIT",    start: 16.8, end: 19.8 },
    { name: "SINGULARITY",      start: 19.8, end: 21.1 },
    { name: "BIG_BANG",         start: 21.1, end: 22.1 },
    { name: "CORE_REBIRTH",     start: 22.1, end: 25.6 },
    { name: "FOUR_ARM_CODE",    start: 25.6, end: 32.8 },
    { name: "OUTFLOW_MIST",     start: 32.8, end: 36.2 },
    { name: "BLINK_OUTRO",      start: 36.2, end: 38.0 }
  ];

  const CODE_LOW = ".,:;-~";
  const CODE_MID = "=+*/\\<>;:vx";
  const CODE_HI  = "01{}[]#%&@";
  const METEOR_CHARS = "#%@&0OMW";
  const STAR_CHARS = ".,:+*";
  const EYE_RAMP = " .,:;-~=+*x#%@";

  const ARM_COLORS = [
    [26, 224, 250],  // Cyan
    [250, 189, 51],  // Gold
    [245, 56, 173],  // Magenta
    [148, 61, 255]   // Violet
  ];
  const ARM_OUTER = [
    [41, 117, 250],  // Sapphire
    [245, 87, 117],  // Coral Rose
    [179, 51, 240],  // Orchid
    [36, 179, 255]   // Azure
  ];

  const CODE_LINES = [
    "# blackhole.py — Meteorite Belt & Code Galaxy v6 (Full Web 60 FPS)",
    "PHASE_SPECS = (",
    '  (0, "DRIFT_DUST", 0.0, 1.2),       (1, "CODE_TEAR", 1.2, 2.4),',
    '  (2, "EYE_AWAKENING", 2.4, 5.6),    (3, "RING_EMERGENCE", 5.6, 13.0),',
    '  (4, "METEOR_BELT_RING", 13.0, 16.8),(5, "COLLAPSE_SLIT", 16.8, 19.8),',
    '  (6, "SINGULARITY", 19.8, 21.1),    (7, "BIG_BANG", 21.1, 22.1),',
    '  (8, "CORE_REBIRTH", 22.1, 25.6),   (9, "FOUR_ARM_CODE", 25.6, 32.8),',
    '  (10, "OUTFLOW_MIST", 32.8, 36.2),  (11, "BLINK_OUTRO", 36.2, 38.0),',
    ")",
    "",
    "def bezier_tendril(p0, p1, p2, u):",
    "  # 24 tia Bézier 3D chui từ quanh đồng tử cắm vào vành đai",
    "  om = 1.0 - u",
    "  return (om*om)*p0 + (2*om*u)*p1 + (u*u)*p2",
    "",
    "def meteor_belt_orbit(rock_id, t, slow_omega):",
    "  # 78 tảng thiên thạch rời rạc đổ bóng 3D + đuôi bụi quay chậm",
    "  m_ang = rock_ang0[rock_id] + t * slow_omega",
    "  rc = (r * cos(m_ang), y0, r * sin(m_ang))",
    "  return rc + rotate_tumble(offset, t * tumble_spd)",
    "",
    "def four_arm_code_galaxy(arm_id, u, swirl_rot):",
    "  # 4 nhánh code 5 sợi bện (Cyan / Gold / Magenta / Violet)",
    "  spiral_twist = lerp(1.74, 2.28, arm_reach) * (u ** 0.86)",
    "  ang = arm_id * (pi / 2) + swirl_rot - spiral_twist",
    "  return (r * cos(ang), r * sin(ang), z)"
  ];
  const codeInner = document.getElementById('code-inner');
  for (let rep = 0; rep < 4; rep++) {
    CODE_LINES.forEach((ln, i) => {
      const div = document.createElement('div');
      div.className = 'code-line';
      const n = document.createElement('span');
      n.className = 'code-ln';
      n.textContent = String(rep * CODE_LINES.length + i + 1).padStart(3, ' ');
      const t = document.createElement('span');
      t.className = ln.trimStart().startsWith('#') ? 'code-cmt' : 'code-txt';
      t.textContent = ln;
      div.append(n, t);
      codeInner.appendChild(div);
    });
  }

  // =========================================================================
  // 2. TOÁN HỌC & KEYFRAMES
  // =========================================================================
  const clamp = (x, lo = 0, hi = 1) => x < lo ? lo : (x > hi ? hi : x);
  const lerp = (a, b, t) => a + (b - a) * t;
  const smoothstep = (e0, e1, x) => { const t = clamp((x - e0) / Math.max(1e-6, e1 - e0)); return t * t * (3 - 2 * t); };
  const easeInOutCubic = t => { t = clamp(t); return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
  const easeOutExpo = t => { t = clamp(t); return t >= 1 ? 1 : 1 - Math.pow(2, -8.5 * t); };
  const findPhase = t => PHASES.find(p => t >= p.start && t < p.end) || PHASES[PHASES.length - 1];

  const CAM_KF = [
    [0.0, 0.00, 0.00, 0.00, 20.6], [2.4, 0.00, 0.00, 0.00, 20.2],
    [5.6, -0.02, -0.14, 0.00, 22.0], [9.8, -0.09, -0.30, 0.00, 27.0],
    [13.2, 0.07, -0.32, 0.00, 27.8], [16.8, -0.04, -0.35, 0.00, 27.2],
    [19.8, 0.00, -0.14, 0.00, 17.6], [21.05, 0.00, 0.00, 0.00, 16.0],
    [21.55, 0.00, 0.00, 0.00, 20.6], [25.6, 0.02, 0.02, 0.00, 20.2],
    [30.0, -0.03, 0.03, 0.00, 20.0], [32.8, 0.02, 0.04, 0.00, 20.4],
    [36.2, 0.00, 0.01, 0.00, 20.6], [38.0, 0.00, 0.00, 0.00, 20.6]
  ];
  const EYE_KF = [
    [0.00, 0.00, 0.84, 0.44, 0.62, 0.00, 245, 184, 61],
    [2.40, 0.06, 0.94, 0.54, 0.28, 0.00, 31, 219, 250],
    [4.00, 0.96, 1.06, 0.45, 0.54, 1.00, 71, 214, 245],
    [5.60, 1.02, 1.08, 0.43, 0.62, 1.04, 245, 189, 77],
    [9.50, 1.02, 1.08, 0.43, 0.66, 1.04, 250, 163, 46],
    [16.80, 1.00, 1.06, 0.43, 0.66, 1.04, 250, 138, 46],
    [19.80, 0.78, 0.86, 0.64, 0.18, 1.06, 240, 61, 71],
    [21.05, 0.16, 0.26, 0.34, 0.22, 1.10, 255, 235, 209],
    [21.40, 0.02, 0.30, 0.36, 0.26, 0.08, 255, 235, 204],
    [22.55, 0.58, 0.84, 0.42, 0.50, 0.88, 230, 143, 219],
    [23.85, 0.98, 1.06, 0.43, 0.72, 1.04, 112, 214, 250],
    [30.00, 1.00, 1.06, 0.43, 0.76, 1.04, 214, 199, 158],
    [32.80, 0.98, 1.04, 0.43, 0.74, 0.98, 245, 184, 82],
    [36.20, 0.92, 1.00, 0.44, 0.68, 0.86, 245, 184, 66],
    [38.00, 0.00, 0.84, 0.44, 0.62, 0.00, 245, 184, 61]
  ];

  function sampleKF(kfs, t) {
    if (t <= kfs[0][0]) return kfs[0];
    for (let i = 0; i < kfs.length - 1; i++) {
      if (t >= kfs[i][0] && t <= kfs[i + 1][0]) {
        const u = easeInOutCubic((t - kfs[i][0]) / Math.max(1e-6, kfs[i + 1][0] - kfs[i][0]));
        const out = [t];
        for (let j = 1; j < kfs[i].length; j++) out.push(lerp(kfs[i][j], kfs[i + 1][j], u));
        return out;
      }
    }
    return kfs[kfs.length - 1];
  }

  // =========================================================================
  // 3. KHỞI TẠO ĐẦY ĐỦ CÁC LỚP HẠT TỪ blackhole.py
  // =========================================================================
  const R_EYE = 1.78;

  // A) Bụi trôi mở đầu (DRIFT_DUST)
  const N_DRIFT = 220;
  const drX = new Float32Array(N_DRIFT), drY = new Float32Array(N_DRIFT), drVx = new Float32Array(N_DRIFT), drVy = new Float32Array(N_DRIFT), drCol = new Uint8Array(N_DRIFT);
  const DRIFT_PAL = [[250,245,235],[26,224,250],[255,224,138],[240,56,184],[138,61,255],[163,230,255]];
  for (let i = 0; i < N_DRIFT; i++) {
    drX[i] = Math.random(); drY[i] = Math.random();
    drVx[i] = (Math.random() - 0.5) * 0.04; drVy[i] = (Math.random() - 0.5) * 0.04;
    drCol[i] = i % 6;
  }

  // B) Vành đai trong 4 tầng (C, B, Cassini, A, F)
  const N_DISK = 2800;
  const dR = new Float32Array(N_DISK), dAng = new Float32Array(N_DISK), dY = new Float32Array(N_DISK), dTier = new Uint8Array(N_DISK), dNorm = new Float32Array(N_DISK);
  for (let i = 0; i < N_DISK; i++) {
    const p = Math.random(), u = Math.random();
    const tier = p < 0.18 ? 0 : (p < 0.74 ? 1 : (p < 0.92 ? 2 : 3));
    const r = tier === 0 ? 4.45 + u * 0.75 : (tier === 1 ? 5.68 + Math.pow(u, 0.92) * 3.17 : (tier === 2 ? 9.55 + u * 1.90 : 11.75 + u * 0.40));
    dTier[i] = tier; dR[i] = r; dNorm[i] = clamp((r - 4.45) / (12.15 - 4.45));
    dAng[i] = Math.random() * Math.PI * 2;
    dY[i] = (Math.random() - 0.5) * (tier === 3 ? 0.06 : 0.14);
  }

  // C) 24 tia Bézier 3D chui từ quanh đồng tử cắm vào vành đai
  const N_TEND = 960;
  const tRay = new Uint8Array(N_TEND), tU = new Float32Array(N_TEND), tRend = new Float32Array(N_TEND), tSwirl = new Float32Array(N_TEND), tPhase = new Float32Array(N_TEND);
  for (let i = 0; i < N_TEND; i++) {
    tRay[i] = i % 24;
    tU[i] = Math.pow(Math.random(), 0.72);
    tRend[i] = 4.6 + Math.pow(Math.random(), 0.85) * 4.2;
    tSwirl[i] = 0.72 + (Math.random() - 0.25) * 0.42;
    tPhase[i] = Math.random() * Math.PI * 2;
  }

  // D) Vòm thấu kính mỏng trên/dưới (LENS)
  const N_LENS = 420;
  const leSide = new Int8Array(N_LENS), leTh = new Float32Array(N_LENS), leRad = new Float32Array(N_LENS);
  for (let i = 0; i < N_LENS; i++) {
    leSide[i] = i % 2 === 0 ? 1 : -1;
    leTh[i] = 0.08 + Math.random() * (Math.PI - 0.16);
    leRad[i] = Math.pow(Math.random(), 0.9);
  }

  // E) 78 tảng thiên thạch rời rạc + đổ bóng 3D + đuôi bụi
  const N_ROCKS = 78;
  const rockAng0 = new Float32Array(N_ROCKS), rockR = new Float32Array(N_ROCKS), rockY = new Float32Array(N_ROCKS), rockOmega = new Float32Array(N_ROCKS), rockSize = new Float32Array(N_ROCKS), rockHue = new Float32Array(N_ROCKS), rockTumble = new Float32Array(N_ROCKS);
  for (let i = 0; i < N_ROCKS; i++) {
    rockAng0[i] = (i / N_ROCKS) * Math.PI * 2 + (Math.random() - 0.5) * 0.12;
    rockR[i] = 14.0 + Math.random() * 3.5;
    rockY[i] = (Math.random() - 0.5) * 1.1;
    rockOmega[i] = 0.048 + Math.random() * 0.032;
    rockSize[i] = Math.random() < 0.2 ? 0.62 + Math.random() * 0.22 : 0.26 + Math.random() * 0.26;
    rockHue[i] = Math.random();
    rockTumble[i] = 0.24 + Math.random() * 0.44;
  }
  const N_MET = 960;
  const mRid = new Uint8Array(N_MET), mOx = new Float32Array(N_MET), mOy = new Float32Array(N_MET), mOz = new Float32Array(N_MET), mWake = new Uint8Array(N_MET), mLag = new Float32Array(N_MET);
  for (let i = 0; i < N_MET; i++) {
    const rid = i % N_ROCKS;
    mRid[i] = rid;
    const isW = i > N_MET * 0.72 ? 1 : 0;
    mWake[i] = isW;
    mLag[i] = 0.015 + Math.random() * 0.12;
    const s = rockSize[rid];
    mOx[i] = (Math.random() - 0.5) * s * 1.8;
    mOy[i] = (Math.random() - 0.5) * s * 1.4;
    mOz[i] = (Math.random() - 0.5) * s * 1.8;
  }

  // F) 4 nhánh thiên hà code (cảnh 2)
  const N_GAL = 3400;
  const gArm = new Uint8Array(N_GAL), gU = new Float32Array(N_GAL), gSub = new Float32Array(N_GAL), gSpr = new Float32Array(N_GAL), gZ = new Float32Array(N_GAL);
  for (let i = 0; i < N_GAL; i++) {
    gArm[i] = i % 4;
    gU[i] = Math.pow(Math.random(), 0.62);
    gSub[i] = (Math.floor(Math.random() * 5) - 2) * 0.5;
    gSpr[i] = (Math.random() - 0.5) * 2.0;
    gZ[i] = (Math.random() - 0.5) * (0.1 + 0.4 * gU[i]);
  }

  // G) Vân hốc mắt (Sclera), Mống mắt (Iris), Mí mắt (Lid), Ánh phản chiếu (Glint)
  const N_SC = 340;
  const scSide = new Int8Array(N_SC), scU = new Float32Array(N_SC), scV = new Float32Array(N_SC);
  for (let i = 0; i < N_SC; i++) { scSide[i] = i % 2 === 0 ? 1 : -1; scU[i] = Math.pow(Math.random(), 0.82); scV[i] = Math.random() * 2 - 1; }

  const N_IRIS = 1600;
  const iTh = new Float32Array(N_IRIS), iU = new Float32Array(N_IRIS);
  for (let i = 0; i < N_IRIS; i++) { iTh[i] = Math.random() * Math.PI * 2; iU[i] = Math.pow(Math.random(), 0.82); }

  const N_LID = 520;
  const lSide = new Int8Array(N_LID), lU = new Float32Array(N_LID);
  for (let i = 0; i < N_LID; i++) { lSide[i] = i % 2 === 0 ? 1 : -1; lU[i] = (Math.random() * 2 - 1) * 1.42; }

  const N_GLINT = 90;
  const glMain = new Uint8Array(N_GLINT), glT = new Float32Array(N_GLINT);
  for (let i = 0; i < N_GLINT; i++) { glMain[i] = i < N_GLINT * 0.72 ? 1 : 0; glT[i] = Math.random() * 2 - 1; }

  // H) Sao nền thưa mảnh
  const N_AMB = 220;
  const ambX = new Float32Array(N_AMB), ambY = new Float32Array(N_AMB), ambPh = new Float32Array(N_AMB), ambCh = new Array(N_AMB);
  for (let i = 0; i < N_AMB; i++) {
    ambX[i] = Math.random(); ambY[i] = Math.random(); ambPh[i] = Math.random() * Math.PI * 2;
    ambCh[i] = STAR_CHARS[Math.floor(Math.random() * STAR_CHARS.length)];
  }

  // =========================================================================
  // 4. UI & CONTROLS
  // =========================================================================
  let showVisual = true, showCode = true, visualRatio = 0.62;
  let paused = false, autoCam = true, simTime = 0.0;
  let camYaw = 0, camPitch = 0, camDist = 20.6;

  const vPanel = document.getElementById('visual-panel');
  const cPanel = document.getElementById('code-panel');
  const divider = document.getElementById('divider');
  const btnV = document.getElementById('btn-visual');
  const btnC = document.getElementById('btn-code');
  const btnPlay = document.getElementById('btn-play');
  const btnGear = document.getElementById('btn-gear');
  const advPanel = document.getElementById('adv-panel');
  const sliderT = document.getElementById('slider-t');
  const statFps = document.getElementById('stat-fps');
  const statTime = document.getElementById('stat-time');
  const statPhase = document.getElementById('stat-phase');
  const cornerInfo = document.getElementById('corner-info');
  const btnCam = document.getElementById('btn-cam');
  const btnReset = document.getElementById('btn-reset');
  const codeScroll = document.getElementById('code-scroll');

  const canvas = document.getElementById('c');
  const ctx = canvas.getContext('2d', { alpha: false });
  let cw = 1, ch = 1;

  function resize() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const r = vPanel.getBoundingClientRect();
    cw = Math.max(1, r.width | 0); ch = Math.max(1, r.height | 0);
    canvas.width = cw * dpr; canvas.height = ch * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }
  function applyLayout() {
    if (showVisual && showCode) {
      vPanel.classList.remove('panel-hidden'); cPanel.classList.remove('panel-hidden'); divider.classList.remove('panel-hidden');
      const p = Math.round(visualRatio * 100);
      vPanel.style.height = p + '%'; cPanel.style.height = `calc(${100 - p}% - 6px)`;
    } else if (showVisual) {
      vPanel.classList.remove('panel-hidden'); cPanel.classList.add('panel-hidden'); divider.classList.add('panel-hidden');
      vPanel.style.height = '100%';
    } else {
      vPanel.classList.add('panel-hidden'); cPanel.classList.remove('panel-hidden'); divider.classList.add('panel-hidden');
      cPanel.style.height = '100%';
    }
    btnV.className = showVisual ? 'flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-amber-500/25 text-amber-200 border border-amber-400/40' : 'flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-white/5 text-slate-400 border border-white/10';
    btnC.className = showCode ? 'flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-sky-500/20 text-sky-200 border border-sky-400/40' : 'flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium bg-white/5 text-slate-400 border border-white/10';
    resize();
  }

  btnV.onclick = () => { showVisual = !showVisual; if (!showVisual && !showCode) showCode = true; applyLayout(); };
  btnC.onclick = () => { showCode = !showCode; if (!showCode && !showVisual) showVisual = true; applyLayout(); };
  btnPlay.onclick = () => { paused = !paused; btnPlay.textContent = paused ? 'Phát' : 'Tạm dừng'; };
  btnGear.onclick = () => { advPanel.classList.toggle('hidden'); advPanel.classList.toggle('flex'); };
  sliderT.oninput = e => { simTime = (Number(e.target.value) / 1000) * T_CYCLE; };
  document.querySelectorAll('.jump-btn').forEach(b => b.onclick = () => { simTime = Number(b.dataset.t); });
  btnCam.onclick = () => { autoCam = !autoCam; btnCam.textContent = autoCam ? '3D Auto: BẬT' : '3D Auto: TẮT'; };
  btnReset.onclick = () => { simTime = 0; autoCam = true; paused = false; btnCam.textContent = '3D Auto: BẬT'; btnPlay.textContent = 'Tạm dừng'; };

  let dragDiv = false;
  divider.onmousedown = e => { dragDiv = true; divider.classList.add('dragging'); e.preventDefault(); };
  window.addEventListener('mousemove', e => { if (dragDiv) { visualRatio = clamp(e.clientY / window.innerHeight, 0.2, 0.85); applyLayout(); } });
  window.addEventListener('mouseup', () => { dragDiv = false; divider.classList.remove('dragging'); });

  let dragCam = false, lx = 0, ly = 0;
  canvas.onmousedown = e => { dragCam = true; lx = e.clientX; ly = e.clientY; autoCam = false; btnCam.textContent = '3D Auto: TẮT'; };
  window.addEventListener('mousemove', e => {
    if (!dragCam) return;
    camYaw += (e.clientX - lx) * 0.007; camPitch = clamp(camPitch + (e.clientY - ly) * 0.007, -1.3, 1.3);
    lx = e.clientX; ly = e.clientY;
  });
  window.addEventListener('mouseup', () => { dragCam = false; });
  canvas.addEventListener('wheel', e => { e.preventDefault(); camDist = clamp(camDist + e.deltaY * 0.015, 9, 44); }, { passive: false });
  window.addEventListener('keydown', e => { if (e.code === 'Space') { e.preventDefault(); btnPlay.click(); } });
  window.addEventListener('resize', resize);

  // =========================================================================
  // 5. VÒNG LẶP RENDER 60 FPS
  // =========================================================================
  let lastNow = performance.now(), fpsAcc = 0, fpsCnt = 0, curFps = 60;
  const ringTilt = -0.20, ctR = Math.cos(ringTilt), stR = Math.sin(ringTilt);

  function frame(now) {
    requestAnimationFrame(frame);
    const dt = Math.min(0.05, (now - lastNow) / 1000); lastNow = now;
    fpsAcc += dt; fpsCnt++;
    if (fpsAcc >= 0.35) { curFps = Math.round(fpsCnt / fpsAcc); statFps.textContent = curFps; fpsAcc = 0; fpsCnt = 0; }
    if (!paused) simTime = (simTime + dt) % T_CYCLE;

    const ph = findPhase(simTime);
    statTime.textContent = simTime.toFixed(1) + 's';
    statPhase.textContent = ph.name;
    sliderT.value = String((simTime / T_CYCLE * 1000) | 0);
    cornerInfo.textContent = `${ph.name} · t=${simTime.toFixed(1)}s · ${curFps} FPS`;

    if (showCode) {
      const maxS = Math.max(0, codeScroll.scrollHeight - codeScroll.clientHeight);
      codeScroll.scrollTop += (maxS * (simTime / T_CYCLE) - codeScroll.scrollTop) * 0.06;
    }
    if (!showVisual) return;

    const ck = sampleKF(CAM_KF, simTime);
    if (autoCam) { camYaw = ck[1]; camPitch = ck[2]; camDist = ck[4]; }
    const ek = sampleKF(EYE_KF, simTime);
    const eyeOpen = ek[1], irisR = R_EYE * ek[2], pupilR = irisR * ek[3], slitX = ek[4], eyeGain = ek[5];
    const er = ek[6] | 0, eg = ek[7] | 0, eb = ek[8] | 0;

    const cy = Math.cos(camYaw), sy = Math.sin(camYaw), cp = Math.cos(camPitch), sp = Math.sin(camPitch);
    const cx = cw * 0.5, cyS = ch * 0.5, fov = Math.min(cw, ch) * 1.15;

    function proj(x, y, z) {
      const x1 = x * cy + z * sy, z1 = -x * sy + z * cy;
      const y2 = y * cp - z1 * sp, z2 = y * sp + z1 * cp;
      const d = z2 + camDist;
      if (d < 0.8) return null;
      const s = fov / d;
      return [cx + x1 * s, cyS - y2 * s];
    }

    ctx.fillStyle = '#03050d';
    ctx.fillRect(0, 0, cw, ch);
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';

    // 1) Sao nền thưa mảnh
    ctx.font = '400 7px "IBM Plex Mono", monospace';
    for (let i = 0; i < N_AMB; i++) {
      const tw = 0.25 + 0.75 * (0.5 + 0.5 * Math.sin(simTime * 2.2 + ambPh[i]));
      ctx.fillStyle = `rgba(210,225,255,${(tw * 0.6).toFixed(2)})`;
      ctx.fillText(ambCh[i], ambX[i] * cw, ambY[i] * ch);
    }

    // 2) DRIFT_DUST (0.0s -> 2.4s)
    if (simTime < 2.4) {
      const gain = simTime < 1.2 ? smoothstep(0.0, 0.35, simTime) : 0.32;
      for (let i = 0; i < N_DRIFT; i++) {
        const px = ((drX[i] + drVx[i] * simTime + 10) % 1) * cw;
        const py = ((drY[i] + drVy[i] * simTime + 10) % 1) * ch;
        const c = DRIFT_PAL[drCol[i]];
        ctx.fillStyle = `rgba(${c[0]},${c[1]},${c[2]},${(gain * 0.85).toFixed(2)})`;
        ctx.fillText('*', px, py);
      }
    }

    // 3) CODE_TEAR (1.2s -> 2.4s)
    if (simTime >= 1.2 && simTime < 2.4) {
      const pCw = (simTime - 1.2) / 1.2;
      const mix = Math.sin(Math.min(1, pCw * 1.15) * Math.PI * 0.85);
      const slitOpen = easeOutExpo(Math.max(0, (pCw - 0.45) / 0.55));
      const slitW = cw * 0.22 * slitOpen, slitH = ch * 0.14 * slitOpen;
      ctx.font = '600 8px "IBM Plex Mono", monospace';
      for (let row = 0; row < ch; row += 14) {
        const dy = (row - cyS) / Math.max(1, slitH);
        for (let col = 0; col < cw; col += 12) {
          const dx = (col - cx) / Math.max(1, slitW);
          if (slitOpen > 0.05 && dx * dx + dy * dy < 1.0) continue;
          const wave = 0.5 + 0.5 * Math.sin((dx * dx + dy * dy) * 3 - simTime * 14);
          ctx.fillStyle = `rgba(110,190,255,${(mix * (0.28 + 0.45 * wave)).toFixed(2)})`;
          ctx.fillText(CODE_HI[(row + col) % CODE_HI.length], col, row);
        }
      }
    }

    ctx.font = '500 6.5px "IBM Plex Mono", monospace';

    // 4) CẢNH 1: VÀNH ĐAI 4 TẦNG + 24 TIA BÉZIER + THẤU KÍNH + 78 THIÊN THẠCH (5.6s -> 19.8s)
    if (simTime >= 5.6 && simTime < 19.8) {
      const acc = clamp((simTime - 5.6) / 7.4);
      const colP = simTime >= 16.8 ? clamp((simTime - 16.8) / 3.0) : 0;
      const pull = 1 - 0.78 * Math.pow(colP, 1.42);
      const spinB = 1 + 4.2 * colP;

      // Vành đai trong 4 tầng
      for (let i = 0; i < N_DISK; i++) {
        const r = Math.max(irisR * 1.15, dR[i] * pull);
        const a = dAng[i] + simTime * (2.8 / Math.pow(dR[i], 0.72)) * 0.42 * spinB;
        const lx = r * Math.cos(a), ly = dY[i], lz = r * Math.sin(a);
        const p = proj(lx * ctR - ly * stR, lx * stR + ly * ctR, lz);
        if (!p) continue;
        const n = dNorm[i];
        let R = 255, G = Math.round(lerp(224, 70, n)), B = Math.round(lerp(138, 185, n));
        if (dTier[i] === 3) { R = 40; G = 215; B = 255; }
        const ch = n < 0.35 ? CODE_HI[i % CODE_HI.length] : (n < 0.7 ? CODE_MID[i % CODE_MID.length] : CODE_LOW[i % CODE_LOW.length]);
        ctx.fillStyle = `rgba(${R},${G},${B},${(acc * (1 - colP * 0.65) * 0.85).toFixed(2)})`;
        ctx.fillText(ch, p[0], p[1]);
      }

      // 24 tia Bézier 3D chui từ quanh đồng tử cắm vào vành đai
      const rayReach = smoothstep(0.0, 0.52, acc);
      if (rayReach > 0.02) {
        for (let i = 0; i < N_TEND; i++) {
          const u = tU[i];
          if (u > rayReach) continue;
          const a0 = (tRay[i] / 24) * Math.PI * 2 + simTime * 0.34 * spinB;
          const rStart = pupilR * 1.15;
          const p0x = Math.cos(a0) * rStart, p0y = Math.sin(a0) * rStart, p0z = -0.22;
          const aEnd = a0 + tSwirl[i] * (1 - 0.35 * colP);
          const rEnd = Math.max(irisR * 1.12, tRend[i] * pull);
          const p2lx = rEnd * Math.cos(aEnd), p2lz = rEnd * Math.sin(aEnd);
          const p2x = p2lx * ctR, p2y = p2lx * stR, p2z = p2lz;
          const aMid = a0 + 0.36 * tSwirl[i];
          const rMid = 3.25 * pull;
          const p1lx = rMid * Math.cos(aMid), p1lz = rMid * Math.sin(aMid);
          const p1x = p1lx * ctR, p1y = p1lx * stR, p1z = p1lz;
          const om = 1 - u;
          const wx = om * om * p0x + 2 * om * u * p1x + u * u * p2x;
          const wy = om * om * p0y + 2 * om * u * p1y + u * u * p2y;
          const wz = om * om * p0z + 2 * om * u * p1z + u * u * p2z;
          const p = proj(wx, wy, wz);
          if (!p) continue;
          const R = 255, G = Math.round(lerp(228, 76, u)), B = Math.round(lerp(138, 130, u));
          ctx.fillStyle = `rgba(${R},${G},${B},${((1 - 0.7 * colP) * 0.78).toFixed(2)})`;
          ctx.fillText(CODE_MID[i % CODE_MID.length], p[0], p[1]);
        }
      }

      // Cung thấu kính mỏng trên/dưới (LENS)
      const lensVis = smoothstep(0.30, 0.88, acc) * (1 - smoothstep(0.0, 0.65, colP));
      if (lensVis > 0.02) {
        const rx = irisR * 2.52, ry = irisR * 1.18 * eyeOpen;
        for (let i = 0; i < N_LENS; i++) {
          const ax = Math.cos(leTh[i]) * rx * (1.06 + leRad[i] * 0.74);
          const ay = leSide[i] * (ry * Math.pow(Math.sin(leTh[i]), 0.78) * 1.12 + leRad[i] * irisR * 1.38);
          const p = proj(ax, ay, 0.42);
          if (!p) continue;
          const R = Math.round(lerp(255, 145, leRad[i])), G = Math.round(lerp(215, 70, leRad[i])), B = Math.round(lerp(140, 250, leRad[i]));
          ctx.fillStyle = `rgba(${R},${G},${B},${(lensVis * 0.52).toFixed(2)})`;
          ctx.fillText(CODE_LOW[i % CODE_LOW.length], p[0], p[1]);
        }
      }

      // 78 tảng thiên thạch rời rạc + đổ bóng 3D + đuôi bụi
      const beltVis = smoothstep(0.42, 0.96, acc) * (1 - smoothstep(0.65, 1.0, colP));
      if (beltVis > 0.02) {
        ctx.font = '700 7px "IBM Plex Mono", monospace';
        for (let i = 0; i < N_MET; i++) {
          const rid = mRid[i];
          const rm = rockR[rid] * (1 - 0.65 * Math.pow(colP, 1.48));
          let ma = rockAng0[rid] + simTime * rockOmega[rid] * (1 + 3.0 * colP);
          if (mWake[i]) ma -= mLag[i];
          const tb = simTime * rockTumble[rid];
          const ctb = Math.cos(tb), stb = Math.sin(tb);
          const ox = mOx[i] * ctb + mOz[i] * stb, oz = -mOx[i] * stb + mOz[i] * ctb, oy = mOy[i];
          const rcx = rm * Math.cos(ma), rcz = rm * Math.sin(ma);
          const wx = rcx + ox, wy = rockY[rid] + oy, wz = rcz + oz;
          const p = proj(wx * ctR - wy * stR, wx * stR + wy * ctR, wz);
          if (!p) continue;
          // Đổ bóng 3D: mặt hướng về con mắt sáng vàng/hổ phách, mặt ngoài tối lạnh xanh/tím
          const dot = -(ox * rcx + oz * rcz) / Math.max(0.01, Math.hypot(ox, oz) * rm);
          const lit = clamp((dot + 0.35) / 1.15);
          const R = Math.round(lerp(42, 250, lit)), G = Math.round(lerp(96, lerp(180, 95, rockHue[rid]), lit)), B = Math.round(lerp(225, 110, lit));
          ctx.fillStyle = `rgba(${R},${G},${B},${(beltVis * (mWake[i] ? 0.36 : 0.92)).toFixed(2)})`;
          ctx.fillText(mWake[i] ? CODE_LOW[i % CODE_LOW.length] : METEOR_CHARS[i % METEOR_CHARS.length], p[0], p[1]);
        }
      }
    }

    // 5) CẢNH 2: BIG BANG + 4 NHÁNH THIÊN HÀ CODE (21.1s -> 36.2s)
    if (simTime >= 21.1 && simTime < 36.2) {
      const v = simTime - 21.1;
      const reach = smoothstep(0.8, 6.2, v);
      const fade = 1 - smoothstep(11.8, 14.9, v);
      const swirl = v * 0.52;
      ctx.font = '500 6.5px "IBM Plex Mono", monospace';
      for (let i = 0; i < N_GAL; i++) {
        const u = gU[i];
        if (u > reach) continue;
        const arm = gArm[i];
        const r = irisR * 1.04 + u * 18.5;
        const twist = lerp(1.74, 2.28, reach) * Math.pow(u, 0.86);
        const ang = arm * (Math.PI * 0.5) + swirl - twist + gSub[i] * (0.06 + 0.14 * u) + gSpr[i] * (0.05 + 0.16 * u);
        const p = proj(r * Math.cos(ang), r * Math.sin(ang), gZ[i]);
        if (!p) continue;
        const c1 = ARM_COLORS[arm], c2 = ARM_OUTER[arm];
        const R = Math.round(lerp(c1[0], c2[0], u * 0.72));
        const G = Math.round(lerp(c1[1], c2[1], u * 0.72));
        const B = Math.round(lerp(c1[2], c2[2], u * 0.72));
        const ch = u < 0.35 ? CODE_HI[i % CODE_HI.length] : CODE_MID[i % CODE_MID.length];
        ctx.fillStyle = `rgba(${R},${G},${B},${(fade * (0.9 - u * 0.35)).toFixed(2)})`;
        ctx.fillText(ch, p[0], p[1]);
      }
      // Sóng nổ Big Bang + tia sáng ngang (Flare)
      if (v < 2.0) {
        const fa = Math.exp(-v * 2.8) * 0.88;
        const gr = ctx.createRadialGradient(cx, cyS, 2, cx, cyS, Math.max(cw, ch) * (0.15 + v * 0.45));
        gr.addColorStop(0, `rgba(255,248,215,${fa.toFixed(2)})`);
        gr.addColorStop(0.35, `rgba(40,215,255,${(fa * 0.45).toFixed(2)})`);
        gr.addColorStop(1, 'rgba(0,0,0,0)');
        ctx.fillStyle = gr; ctx.fillRect(0, 0, cw, ch);

        const fl = Math.exp(-v * 2.2) * 0.55;
        ctx.fillStyle = `rgba(210,238,255,${fl.toFixed(2)})`;
        ctx.fillRect(0, cyS - 2, cw, 4);
      }
    }

    // 6) CON MẮT VŨ TRỤ (Sclera + Iris + Lid + Glint)
    if (eyeGain > 0.02 && eyeOpen > 0.03) {
      const rx = irisR * 2.52, ry = irisR * 1.18 * eyeOpen;

      // Sclera (vân năng lượng hốc mắt trái/phải)
      ctx.font = '400 5.5px "IBM Plex Mono", monospace';
      for (let i = 0; i < N_SC; i++) {
        const sx = scSide[i] * (irisR * 0.90 + scU[i] * (rx * 1.04 - irisR * 0.90));
        const uc = clamp(sx / rx, -1, 1);
        const mh = ry * Math.pow(Math.max(0, 1 - uc * uc), 0.76);
        const sy = scV[i] * mh * 0.88;
        const p = proj(sx, sy, -0.10);
        if (!p) continue;
        ctx.fillStyle = `rgba(${er},${eg},${eb},${(eyeGain * (1 - scU[i] * 0.5) * 0.45).toFixed(2)})`;
        ctx.fillText(CODE_LOW[i % CODE_LOW.length], p[0], p[1]);
      }

      // Iris (mống mắt)
      ctx.font = '600 6px "IBM Plex Mono", monospace';
      for (let i = 0; i < N_IRIS; i++) {
        const th = iTh[i], u = iU[i];
        const ct = Math.cos(th), st = Math.sin(th);
        const ap = pupilR * slitX, bp = pupilR;
        const re = (ap * bp) / Math.sqrt(Math.max(1e-4, bp * bp * ct * ct + ap * ap * st * st));
        const ri = re + u * (irisR - re);
        const ix = ct * ri, iy = st * ri;
        if (Math.abs(iy) > ry * Math.pow(Math.max(0, 1 - (ix / rx) ** 2), 0.78)) continue;
        const p = proj(ix, iy, -0.14);
        if (!p) continue;
        const bright = u < 0.14 ? 1.0 : 0.65 + 0.35 * Math.sin(th * 24);
        ctx.fillStyle = `rgba(${Math.min(255, er * bright + (u < 0.14 ? 60 : 0)) | 0},${Math.min(255, eg * bright + (u < 0.14 ? 60 : 0)) | 0},${Math.min(255, eb * bright + (u < 0.14 ? 50 : 0)) | 0},${(eyeGain * 0.88).toFixed(2)})`;
        ctx.fillText(EYE_RAMP[Math.min(EYE_RAMP.length - 1, Math.floor((1 - u * 0.4) * EYE_RAMP.length))], p[0], p[1]);
      }

      // Mí mắt
      for (let i = 0; i < N_LID; i++) {
        const lu = lU[i], uc = clamp(lu, -1, 1);
        const ex = lu * rx, ey = lSide[i] * ry * Math.pow(Math.max(0, 1 - uc * uc), 0.78);
        const p = proj(ex, ey, -0.2);
        if (!p) continue;
        ctx.fillStyle = `rgba(255,232,168,${(eyeGain * 0.92).toFixed(2)})`;
        ctx.fillText('=', p[0], p[1]);
      }

      // Ánh phản chiếu giác mạc (Glint)
      if (eyeOpen > 0.35) {
        for (let i = 0; i < N_GLINT; i++) {
          const ang = glMain[i] ? 2.38 + glT[i] * 0.42 : -0.68 + glT[i] * 0.24;
          const r = irisR * (glMain[i] ? 0.68 : 0.72);
          const p = proj(Math.cos(ang) * r, Math.sin(ang) * r, -0.25);
          if (!p) continue;
          ctx.fillStyle = glMain[i] ? `rgba(180,235,255,${(eyeGain * 0.9).toFixed(2)})` : `rgba(255,230,150,${(eyeGain * 0.55).toFixed(2)})`;
          ctx.fillText(glMain[i] ? '@' : '+', p[0], p[1]);
        }
      }
    }
  }

  applyLayout();
  requestAnimationFrame(frame);
})();
</script>
</body>
</html>
