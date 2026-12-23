import { icons as existing } from "../utils/atlas";
import { ru } from "./roadmap-data.js";

// Maintain the same 32-unit engraving grid as the journal and the project map.
const icons = {
  ...existing,
  "district-sync": "M3 16C3 8 9 5 16 16S29 24 29 16 23 5 16 16 3 24 3 16ZM11 3h10M11 29h10",
  migration: "M3 23h21V10H3ZM24 15h4l2 8h-6M6 24a3 3 0 1 0 6 0m7 0a3 3 0 1 0 6 0M10 5h12m-4-3 4 3-4 3",
  "journey-restore": "M28 15A12 12 0 1 0 24 25M28 7v8h-8M16 8v9l5 4",
  materialize: "M3 28h26M7 28V12a9 9 0 0 1 18 0v16M15 11v11m-5-5 5 5 5-5",
  "campaign-save": "M5 9h22v18H5ZM10 27V16h12v11M8 3l4 4 4-5 4 5 4-4M14 20h4",
  "campaign-load": "M3 19a13 13 0 0 1 26 0M16 19l7-9M9 24h14M5 15h3m8-9v3m8 6h3",
  "speech-pl": "M4 3v26M5 5q6-4 11 0t11 0v15q-6 4-11 0T5 20ZM5 12q6-4 11 0t11 0",
  "parkour-packs": "M3 27h7v-7h6v-6h13M7 7h15m-4-4 4 4-4 4M23 20l5 5m0-5-5 5",
  "shared-memory": existing.identity,
  "route-links": existing["routes-npc"],
  "speech-in": existing.audio,
  "speech-out": existing.audio,
  helmets: "M5 17C5 1 27 1 27 17v8l-8 4V18l8-3M5 15l8 3v11l-8-4ZM16 4v8",
  gestures: "M6 16v-6q1-3 4 0v5V5q2-3 4 0v9V4q2-3 4 0v10V7q2-3 4 0v12l5-4q5 0 0 6l-7 8h-9L6 19Z",
  blades: existing.weapons,
  bows: "M7 3q28 13 0 26ZM2 16h27m-5-5 5 5-5 5",
  shields: "M4 8 16 3l12 5Q28 21 16 29 4 21 4 8ZM16 4v23M6 13h20",
  ammo: "M4 27 27 4m-9 3 10-4-4 10M6 20l6 6M3 24l5 5",
  rig: "M12 6a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM16 10v11L8 30m8-9 8 9M3 14h26",
  "combat-motion": existing.mechanics,
  movement: existing.controller,

  water: "M16 2C13 8 7 12 7 18a9 9 0 0 0 18 0c0-6-6-10-9-16ZM11 18q0 5 5 5M3 29h26",
  terrain: "M2 25 12 7l5 8 4-5 9 15ZM7 16l5 2 3-5m1 12 4-8 5 1M9 29h14",
  routes: "M4 27h18a5 5 0 0 0 0-10H10a5 5 0 0 1 0-10h8M23 3a5 5 0 1 1 0 10 5 5 0 0 1 0-10ZM4 24v6m4-6v6",
  weather:
    "M9 23a6 6 0 0 1 0-12 8 8 0 0 1 15 3 4.5 4.5 0 0 1 0 9H9ZM8 10a6 6 0 0 1 10-5M4 2l2 3M1 8l3 1M12 25l-2 4m9-4-2 4m9-4-2 4",
};
const issuePath = "M16 3a13 13 0 1 0 0 26 13 13 0 0 0 0-26ZM16 13a3 3 0 1 0 0 6 3 3 0 1 0 0-6Z";
export function glyph(n) {
  const d = n.kind === "issue" ? issuePath : icons[n.key] || icons[n.parent] || icons[n.topic];
  return `<svg viewBox="0 0 32 32" aria-hidden="true"><path d="${d}"/></svg>`;
}
const bounded = (n, min, max) => Math.min(max, Math.max(min, n));
export function decorate({ view, net, nodes, under, parents, go, find, hover, deps, unlocks }) {
  const host = document.getElementById("pins"),
    map = document.getElementById("map");
  const events = new AbortController();
  const { signal } = events;
  host.replaceChildren();
  const measure = document.createElement("canvas").getContext("2d");
  const list = nodes.map((n) => {
    const button = document.createElement("button");
    button.className = "pin";
    button.style.setProperty("--color", n.tint);
    const open = under(n);
    const badges = open.length ? `<b>${open.length}</b>` : "";
    button.innerHTML = `<span class="seal">${glyph(n)}${badges}</span><span class="caption"></span>`;
    button.lastElementChild.textContent = n.Name;
    button.setAttribute(
      "aria-label",
      n.Name + (open.length ? (ru ? " · открытых задач " : " · open issues ") + open.length : ""),
    );
    button.onclick = () => go(n);
    host.appendChild(button);
    return {
      n,
      before: deps(n),
      after: unlocks(n),
      button,
      caption: button.lastElementChild,
      depth: parents(n).length + 1,
      open,
      issue: n.kind === "issue",
      key: n.key,
    };
  });
  let coords,
    hitboxes = [],
    over = null,
    press = null,
    previousTier = 1;
  const getPositions = () => {
    net.getNodeAttributeInfo("_helios_visuals_position");
    net.withBufferAccess(() => {
      coords = net.getNodeAttributeBuffer("_helios_visuals_position").view.slice();
    });
  };
  const fields = new Map();
  function width(text, font, size) {
    const key = font + " " + size + " " + text;
    if (!fields.has(key)) {
      measure.font = font + " " + size + "px Spectral, Georgia, serif";
      fields.set(key, Math.ceil(measure.measureText(text).width) + 10);
    }
    return fields.get(key);
  }
  const bounds = (x, y, w, h) => ({ l: x - w / 2, t: y - h / 2, r: x + w / 2, b: y + h / 2 });
  const overlaps = (a, b) => a.l < b.r && a.r > b.l && a.t < b.b && a.b > b.t;
  const arrows = [];
  function redraw({ current, mode, isolated, tier, base, layer, update = false }) {
    if (update || !coords) getPositions();
    const cam = view.renderer.camera,
      mat = cam.viewProjectionMatrix;
    const w = map.clientWidth,
      h = map.clientHeight,
      small = w < 720 || h < 380,
      zoom = cam.zoom;
    const focused = current && current.key;
    const candidates = [],
      boxes = [],
      hits = [];
    const compact = w < 445 || h < 340;
    const rootSize = isolated
      ? 42
      : bounded(Math.min(w, h) * (mode === "3d" ? 0.073 : small ? 0.075 : 0.094), compact ? 31 : 40, 64);
    const active = current || over;
    for (const a of list) {
      const { n, depth, issue } = a;
      const center = n === current,
        child = !!focused && n.parent === focused,
        up = current && n.key === current.parent;
      const selected = !!isolated?.has(n);
      const neighbor = !!current && (child || up);
      const important = center || neighbor || selected,
        root = depth === 1 && !issue;
      const show = isolated
        ? selected
        : important ||
          n.parent === "trilogy" ||
          (!issue && depth <= tier) ||
          (issue && tier >= Math.max(2, Math.min(3, depth - 1)));
      a.shown = false;
      a.x = a.y = NaN;
      const offset = 3 * n.i,
        X = coords[offset],
        Y = coords[offset + 1],
        Z = coords[offset + 2];
      let x, y;
      if (mode === "2d") {
        x = w / 2 + X * zoom + cam.pan2D[0];
        y = h / 2 - Y * zoom - cam.pan2D[1];
      } else {
        const at = (i) => mat[i] * X + mat[4 + i] * Y + mat[8 + i] * Z + mat[12 + i];
        const scale = at(3);
        if (scale < 0.001) continue;
        x = (w / 2) * (1 + at(0) / scale);
        y = (h / 2) * (1 - at(1) / scale);
      }
      a.x = x;
      a.y = y;
      if (!show || x < 0 || x > w || y < 0 || y > h) continue;
      const r = isolated
        ? center
          ? rootSize + 6
          : compact
            ? 22
            : 34
        : center
          ? rootSize + 4
          : root
            ? rootSize
            : issue
              ? 24
              : child
                ? compact
                  ? 27
                  : depth > 2
                    ? 33
                    : 39
                : depth === 2
                  ? small
                    ? 26
                    : 34
                  : depth === 3
                    ? 24
                    : 19;
      const fontSize = compact
        ? root || center
          ? 15
          : 13
        : center
          ? 21
          : isolated
            ? 16
            : root
              ? small
                ? 17
                : 20
              : child
                ? 17
                : issue
                  ? 14
                  : depth === 2
                    ? 16
                    : 14;
      const weight = root || important || issue ? 600 : 400;
      const priority = center ? 0 : isolated ? 1 : child ? 1 : up ? 2 : root ? 3 : issue ? 4 : depth + 4;
      Object.assign(a, { x, y, r, fontSize, weight, priority, center, selected, child, root, important });
      candidates.push(a);
    }
    candidates.sort((a, b) => a.priority - b.priority || a.n.i - b.n.i);
    // Reserve room for the visible symbols before placing the text.
    for (const a of candidates) {
      const { x, y, r, root, important } = a;
      const diameter = r + 2;
      const box = bounds(x, y, diameter, diameter);
      if (!important && boxes.some((b) => overlaps(box, b))) continue;
      a.shown = true;
      boxes.push(box);
      const grouped = a.open.some(
        (t) =>
          tier < Math.max(2, Math.min(3, list[t.i].depth - 1)) ||
          list[t.i].x < 0 ||
          list[t.i].x > w ||
          list[t.i].y < 0 ||
          list[t.i].y > h,
      );
      const level = a.n.parent === "trilogy" ? Math.max(2, tier) : tier;
      const badge =
        grouped && !isolated && !a.center && (a.child || (!current && a.depth === level && a.n.key !== "trilogy"));
      a.badge = badge;
      if (badge) {
        const area = bounds(x + r * 0.36, y - r * 0.36, 22, 22);
        boxes.push(area);
        hits.push({ ...area, n: a.n, badge: true });
      }
      hits.push({ ...bounds(x, y, Math.max(28, r + 5), Math.max(28, r + 5)), n: a.n });
    }
    for (const a of candidates) {
      if (!a.shown) continue;
      const { n, x, y, r, fontSize, weight, root, child, important, issue, center, button, caption } = a;
      const large = root || important;
      const labelW = width(n.Name, weight, fontSize),
        labelH = fontSize * 1.23 + 4;
      const dy = Math.round(r * 0.5 + labelH * 0.5 + (large ? 3 : 1)),
        dx = Math.round(r * 0.5 + labelW * 0.5 + 3);
      const choices = [
        [0, dy],
        [0, -dy],
        [dx, 0],
        [-dx, 0],
      ];
      if (a.last !== undefined && tier === previousTier && a.last > 0) choices.unshift(...choices.splice(a.last, 1));
      let match = null;
      for (const [ox, oy] of choices) {
        const tx = bounded(x + ox, labelW / 2 + 4, w - labelW / 2 - 4),
          ty = y + oy;
        const rect = bounds(tx, ty, labelW, labelH);
        if (rect.t < 1 || rect.b > h - 1 || boxes.some((b) => overlaps(rect, b))) continue;
        match = { rect, dx: tx - x, dy: ty - y };
        a.last = oy > 0 ? 0 : oy < 0 ? 1 : ox > 0 ? 2 : 3;
        break;
      }
      if (!match && !large && !issue) {
        a.shown = false;
        continue;
      }
      const c =
        "pin" +
        (root ? " root" : "") +
        (center ? " chosen" : "") +
        (a.badge ? " counted" : "") +
        (issue ? " issue" : "") +
        (r < 29 ? " minor" : "") +
        (current && !important && !isolated ? " distant" : "") +
        (over === n ? " hot" : "");
      if (button.className !== c) button.className = c;
      button.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
      if (a.r0 !== r) {
        button.style.setProperty("--d", r + "px");
        a.r0 = r;
      }
      button.style.zIndex = String(15 - a.priority);
      caption.hidden = !match;
      if (match) {
        boxes.push(match.rect);
        hits.push({ ...match.rect, n });
        caption.style.fontSize = fontSize + "px";
        caption.style.fontWeight = weight;
        caption.style.transform = `translate(-50%,-50%) translate(${match.dx.toFixed(1)}px,${match.dy}px)`;
      }
    }
    for (const a of list) if (a.button.hidden === a.shown) a.button.hidden = !a.shown;
    // Keep direction legible beyond the radius of the screen-space icons.
    let used = 0;
    function direction(from, to, color) {
      const vx = to.x - from.x,
        vy = to.y - from.y,
        len = Math.hypot(vx, vy);
      const lo = from.shown ? from.r / 2 + 9 : 6,
        hi = len - (to.shown ? to.r / 2 + 10 : 8);
      if (!Number.isFinite(len) || lo >= hi) return;
      for (const ratio of [0.72, 0.47, 0.86, 0.27, 0.12]) {
        const pct = (lo + (hi - lo) * ratio) / len;
        const x = from.x + pct * vx,
          y = from.y + pct * vy;
        if (x < 5 || x > w - 5 || y < 5 || y > h - 5 || boxes.some((b) => overlaps(b, bounds(x, y, 10, 10)))) continue;
        if (!arrows[used]) {
          const arrow = document.createElement("i");
          arrow.className = "direction";
          host.appendChild(arrow);
          arrows.push(arrow);
        }
        const arrow = arrows[used++];
        arrow.hidden = false;
        arrow.style.color = color;
        arrow.style.transform = `translate(${x}px,${y}px) rotate(${Math.atan2(vy, vx)}rad)`;
        boxes.push(bounds(x, y, 15, 12));
        break;
      }
    }
    if (active && layer !== "tree") {
      const point = list[active.i];
      point.before.forEach((n) => direction(list[n.i], point, "#6bf1d8"));
      point.after.forEach((n) => direction(point, list[n.i], "#ffbc70"));
    }
    for (let i = used; i < arrows.length; i++) arrows[i].hidden = true;

    hitboxes = hits;
    previousTier = tier;
    const percent = document.getElementById("percent");
    const shown = Math.round(100 * (mode === "2d" ? zoom / base : base / cam.distance)) + "%";
    if (percent.textContent !== shown) percent.textContent = shown;
    const guides = document.getElementById("guides");
    guides.hidden = !isolated || mode !== "2d" || h < 390;
    if (isolated) {
      guides.firstElementChild.style.visibility = list[current.i].before.length ? "visible" : "hidden";
      guides.lastElementChild.style.visibility = list[current.i].after.length ? "visible" : "hidden";
    }
  }
  function hit(e) {
    const { x, y } = host.getBoundingClientRect(),
      px = e.clientX - x,
      py = e.clientY - y;
    return hitboxes.find((b) => px > b.l && px < b.r && py > b.t && py < b.b && list[b.n.i].shown);
  }
  const leave = () => {
    if (over) {
      list[over.i].button.classList.remove("hot");
      over = null;
      hover(null);
    }
    map.classList.remove("onPin");
  };
  map.addEventListener(
    "pointermove",
    (e) => {
      if (e.buttons || e.pointerType === "touch") {
        leave();
        return;
      }
      const h = hit(e);
      if (!h) {
        leave();
        return;
      }
      if (h.n !== over) {
        leave();
        over = h.n;
        list[over.i].button.classList.add("hot");
        hover(over);
        map.classList.add("onPin");
      }
    },
    { signal },
  );
  map.addEventListener("pointerleave", leave, { signal });
  map.addEventListener(
    "pointerdown",
    (e) => {
      press = [e.clientX, e.clientY];
    },
    { capture: true, signal },
  );
  map.addEventListener(
    "click",
    (e) => {
      if (!press || !e.detail || Math.hypot(e.clientX - press[0], e.clientY - press[1]) > 5) return;
      const h = hit(e);
      if (h) {
        e.stopPropagation();
        leave();
        if (h.badge) find(true, h.n);
        else go(h.n);
      }
    },
    { capture: true, signal },
  );
  const paint = () => {
    fields.clear();
    background(document.getElementById("contours"));
  };
  paint();
  let resize;
  window.addEventListener(
    "resize",
    () => {
      clearTimeout(resize);
      resize = setTimeout(paint, 140);
    },
    { signal },
  );
  return {
    redraw,
    hovering: () => over,
    leave,
    dispose() {
      events.abort();
      clearTimeout(resize);
    },
  };
}

const tau = 2 * Math.PI;
function background(canvas) {
  const w = innerWidth,
    h = innerHeight,
    r = Math.min(devicePixelRatio, 1.5);
  canvas.width = w * r;
  canvas.height = h * r;
  const g = canvas.getContext("2d");
  g.scale(r, r);
  let seed = 76;
  function rand() {
    seed = (seed * 16807) % 2147483647;
    return seed / 2147483647;
  }
  function glow(x, y, r, color) {
    let f = g.createRadialGradient(x, y, 0, x, y, r);
    f.addColorStop(0, color);
    f.addColorStop(1, color.slice(0, 7) + "00");
    g.fillStyle = f;
    g.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  g.fillStyle = "#080e15";
  g.fillRect(0, 0, w, h);
  glow(w * 0.2, h * 0.54, w * 0.47, "#10434677");
  glow(w * 0.83, h * 0.6, w * 0.34, "#724d272f");
  glow(w * 0.5, h * 0.25, w * 0.42, "#2846683a");
  for (let i = 0; i < 37; i++) {
    const x = rand(),
      row = rand();
    glow(x * w, row * h, rand() * 300 + 100, x < 0.45 ? "#2f818216" : "#53636f12");
  }
  // Nested elevation contours, distorted at several spatial frequencies.
  for (let k = 0; k < 6; k++) {
    let x = [-0.06, 0.04, 0.86, 0.98, 0.44, 0.77][k] * w,
      y = [0.66, 0.08, 0.08, 0.78, 0.99, 0.96][k] * h;
    g.save();
    g.translate(x, y);
    g.rotate(k * 1.25);
    for (let j = 0; j < 68; j++) {
      g.beginPath();
      for (let i = 0; i <= 320; i++) {
        let a = (tau * i) / 320,
          u = Math.cos(a),
          v = Math.sin(a);
        const rad =
          (j * 7 + 4) *
          (1 +
            0.12 * Math.sin(a * 3 + 1 + k) +
            0.12 * Math.cos(a * 4 - k) +
            0.045 * Math.sin(a * 9 - j / 9) +
            0.023 * Math.cos(a * 17 + j / 8));
        const X = rad * u,
          Y = rad * v * 0.73;
        const px = X + 12 * Math.sin(Y / 31) + 6 * Math.sin(X / 25 + Y / 14) + 2 * Math.cos(X / 7);
        const py = Y + 18 * Math.cos(X / 49) + 5 * Math.sin(X / 11 + Y / 17) + 1.4 * Math.cos(Y / 6);
        i ? g.lineTo(px, py) : g.moveTo(px, py);
      }
      g.lineWidth = j % 5 === 0 ? 1 : 0.6;
      g.strokeStyle = k < 2 ? "#92dfcc" : "#ccb589";
      g.globalAlpha = (1 - j / 68) * (j % 5 === 0 ? 0.19 : 0.115);
      g.closePath();
      g.stroke();
    }
    g.restore();
  }
  for (let i = 0; i < (w * h) / 1100; i++) {
    const x = rand() * w,
      y = rand() * h;
    g.fillStyle = "rgba(236,212,168," + rand() * 0.45 + ")";
    g.fillRect(x, y, 1, 1);
  }
}
