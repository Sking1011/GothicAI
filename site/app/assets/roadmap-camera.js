import { Helios } from "helios-web";
import { decorate } from "./terrain.js";
import { $, ru } from "./roadmap-data.js";

export async function camera(graph, inspector) {
  let { net, nodes, get, stages, types, parents, deps, unlocks } = graph;
  const toggle = () => {
    if (isolated) {
      restore();
      sync();
      focus();
      return;
    }
    isolate();
  };
  let panel = inspector(graph, go, toggle);
  const view = new Helios(net, {
    container: $("#canvas"),
    renderer: new URLSearchParams(location.search).has("webgl") ? "webgl" : "auto",
    mode: "2d",
    layout: { type: "static", options: { bounds: [-760, -410, 760, 410] } },
    quickControls: false,
    ui: false,
    storage: false,
    legends: { enabled: false },
    fileDrop: false,
  });
  await view.ready;
  const backend = view.renderer.device.type;
  $("#dimensions").title = "Helios · " + ({ webgpu: "WebGPU", webgl: "WebGL2", webgl2: "WebGL2" }[backend] || backend);
  $("#dimensions").setAttribute("aria-label", $("#dimensions").title);
  const groups = stages.filter((s) => !s.parent);
  const palette = [...groups.map((s) => s.tint), "#ffd46f"];
  view.background("#060e17");
  const narrow = () => window.innerWidth < window.innerHeight * 0.95;
  let portrait = narrow();
  const plane = () => (portrait ? "portrait" : "plane");
  const layout = () => (mode === "2d" ? plane() : portrait ? "portraitSpace" : "space");
  view.setLayoutPositionsFromNodeAttribute(plane());
  view.nodeMapper.channel("size").from("radius").passthrough().done();
  view.nodeMapper
    .channel("color")
    .from("groupId")
    .categorical(
      palette.map((_, i) => i),
      palette,
    )
    .default("#eed99a")
    .done();
  view.nodeMapper.channel("shape").from("ticket").categorical([0, 1], ["circle", "diamond"]).default("circle").done();
  view.edgeMapper
    .channel("decoration")
    .from("linkType")
    .categorical([0, 1, 2], ["dashed", "arrow", "solid"])
    .default("solid")
    .done();
  view.edgeMapper.channel("color").from("linkType").categorical([0, 1, 2], ["#99c1df", "#ffc57a", "#ffdf8a"]).done();
  view.edgeMapper.channel("width").from("linkType").categorical([0, 1, 2], [1.65, 1.08, 2.1]).done();
  view.edgeFastRendering(false);
  view.edgeArrowScale(1.05);
  view.semanticZoomExponent(0.63);
  view.labels({ mode: "off" });
  let mode = "2d",
    layer = "all",
    current = null,
    highlight = [],
    incoming = [],
    outgoing = [],
    isolated = null,
    baseDistance = 0;
  let tier = 1,
    hot = null;
  const markers = () => decorate({ ...graph, view, go, find: panel.find, hover });
  let pins = markers(),
    swapping = false;
  function hover(n) {
    if (n) $("#tip").hidden = true;
    if (current || isolated) return;
    hot = n;
    sync();
    refreshLabels(false);
  }
  function fitScale() {
    const w = $(".workspace").clientWidth,
      h = $(".workspace").clientHeight;
    return Math.max(0.1, Math.min((w - 52) / (portrait ? 716 : 1420), (h - 58) / (portrait ? 1420 : 716)));
  }
  function refreshLabels(update = true) {
    if (update && mode === "2d") {
      const cam = view.renderer.camera;
      cam.minZoom = isolated
        ? 0.1
        : Math.max(
            0.1,
            Math.min(
              fitScale(),
              ($("#map").clientWidth - 50) / (portrait ? 716 : 1420),
              ($("#map").clientHeight - 56) / (portrait ? 1420 : 716),
            ),
          );
      cam.maxZoom = Math.max(6, fitScale() * 3);
    }
    pins.redraw({ current, mode, isolated, tier, base: mode === "3d" ? baseDistance || 1 : fitScale(), layer, update });
  }
  function updateLevel() {
    if (swapping) return;
    const camera = view.cameraPose();
    const z = mode === "2d" ? camera.zoom : (0.75 * baseDistance) / camera.distance;
    const base = mode === "2d" ? fitScale() : 0.75;
    const next = z < Math.max(0.53, Math.min(1.4, base * 1.29)) ? 1 : z < 1.78 ? 2 : z < 2.82 ? 3 : 4;
    if (tier !== next) {
      tier = next;
      sync();
    }
    refreshLabels(false);
  }
  view.on("camera:move", updateLevel);
  view.enableNodePicking();
  view.behavior.selection.update({ nodeClick: false, edgeClick: false, selectedConnectedEdges: false });
  view.nodeHoverStyle({ sizeMul: 1.26 });
  view.nodeStateStyle("SELECTED", { sizeMul: 1.24, colorAdd: [0.19, 0.19, 0.19, 0] });
  view.edgeStateStyle("HIGHLIGHTED", { widthMul: 1.34, opacityMul: 16 });
  view.edgeStateStyle("SELECTED", {
    widthMul: 1.9,
    forceMaxAlpha: true,
    colorMul: [0, 0, 0, 1],
    colorAdd: [0.38, 0.93, 0.84, 0],
  });
  view.edgeStateStyle(3, { widthMul: 1.9, forceMaxAlpha: true, colorMul: [0, 0, 0, 1], colorAdd: [1, 0.7, 0.34, 0] });
  view.nodeStateStyle("HIGHLIGHTED", { sizeMul: 1.55 });
  function sync() {
    if (incoming.length) view.edgeState(incoming, "SELECTED", { mode: "remove" });
    if (outgoing.length) view.edgeState(outgoing, 8, { mode: "remove" });
    incoming = [];
    outgoing = [];

    if (highlight.length) view.edgeState(highlight, "HIGHLIGHTED", { mode: "remove" });
    const active = current || hot;
    const alphas =
      layer === "all"
        ? [0.56, active ? 0.035 : 0.065, 0.6]
        : layer === "tree"
          ? [0.92, 0, 0.88]
          : [0, active ? 0.12 : 0.49, 0.72];
    view.nodeOpacityScale(isolated ? 1 : tier === 1 ? 0.58 : 0.76);
    view.nodeSizeScale(isolated ? 0.72 : tier === 1 ? 0.66 : 0.81);
    view.edgeArrowScale(active ? 0 : 1.05);
    view.edgeMapper.channel("opacity").from("linkType").categorical([0, 1, 2], alphas).done();
    highlight = [];
    if (active) {
      const before = [...net.getInNeighbors(active.i).edges],
        after = [...net.getOutNeighbors(active.i).edges];
      if (layer !== "tree") {
        incoming = before.filter((i) => types[i] === "unlocks");
        outgoing = after.filter((i) => types[i] === "unlocks");
        if (incoming.length) view.edgeState(incoming, "SELECTED", { mode: "add" });
        if (outgoing.length) view.edgeState(outgoing, 8, { mode: "add" });
      }
      highlight = isolated
        ? []
        : [...before, ...after].filter((i) => types[i] === "issue" || (types[i] === "contains" && layer !== "deps"));
      if (highlight.length) view.edgeState(highlight, "HIGHLIGHTED", { mode: "add" });
    }
    for (const b of document.querySelectorAll("[data-layer]"))
      b.setAttribute("aria-pressed", String(b.dataset.layer === layer));
    $(".hier").hidden = layer === "deps";
    $(".badgeKey").hidden = !!isolated;
    $(".need").hidden = layer === "tree" || !!incoming.length || !!outgoing.length;
    $(".before").hidden = !incoming.length;
    $(".after").hidden = !outgoing.length;
  }
  $("#layers").onclick = (e) => {
    const choice = e.target.closest("button")?.dataset.layer;
    if (choice) {
      if (isolated) {
        restore();
        focus();
      }
      layer = choice;
      sync();
      refreshLabels(false);
    }
  };
  const animate = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  async function overview(motion = animate) {
    view.cameraControls({ targetNodeIndices: [], followTarget: false, autoFit: false });
    if (mode === "3d") {
      await view.transitionCamera({ rotation: [-0.055, 0.095, 0, 0.994] }, { durationMs: motion ? 260 : 0 });
      view.frameNetwork({ coverage: 1, animate: false, paddingPx: 32, resetOrientation: false });
      baseDistance = view.cameraPose().distance;
      updateLevel();
      return;
    }
    const zoom = fitScale();
    const [x, y] = portrait ? [11, 10] : [-10, 11];
    return view
      .transitionCamera({ zoom, pan2D: [-x * zoom, -y * zoom, 0], target: [x, y, 0] }, { durationMs: motion ? 420 : 0 })
      .then(updateLevel);
  }
  const focus = () =>
    requestAnimationFrame(() =>
      requestAnimationFrame(() => {
        refreshLabels();
        if (!current) return overview();
        const depth = parents(current).length;
        const span = current.key === "trilogy" ? 350 : current.key === "models" ? 332 : 224;
        const rootZoom = Math.max(
          0.68,
          Math.min(span > 224 ? 1.68 : 2.06, ($("#map").clientWidth - 60) / span, ($("#map").clientHeight - 64) / span),
        );
        const room = Math.min($("#map").clientWidth - 104, $("#map").clientHeight - 84);
        const branchZoom = Math.min(
          3.05,
          Math.max(1.35, room / (current.topic === "trilogy" ? 153 : current.topic === "models" ? 122 : 101)),
        );
        const leafZoom = Math.min(4.1, Math.max(1.9, room / 78));
        const level = current.kind === "issue" ? Math.min(3.1, leafZoom) : [rootZoom, branchZoom, leafZoom, 4.7][depth];
        const scale = mode === "2d" ? level / view.cameraPose().zoom : 1.55;
        view.cameraTargetNodes([current.i], { animate, durationMs: 480, zoomScale: scale, minFocusDistance: 580 });
      }),
    );
  const zoom = (k) => {
    const p = view.cameraPose();
    if (mode === "2d") {
      const cam = view.renderer.camera;
      const next = Math.max(cam.minZoom, Math.min(cam.maxZoom, p.zoom * k));
      const ratio = next / p.zoom;
      view.transitionCamera({ zoom: next, pan2D: [p.pan2D[0] * ratio, p.pan2D[1] * ratio, 0] }, { durationMs: 220 });
    } else view.transitionCamera({ distance: p.distance / k }, { durationMs: 220 });
  };
  $("#in").onclick = () => zoom(1.5);
  $("#out").onclick = () => zoom(1 / 1.5);
  $("#dimensions").onclick = async (e) => {
    if (!e.target.dataset.mode || mode === e.target.dataset.mode) return;
    restore();
    sync();
    mode = e.target.dataset.mode;
    for (const b of document.querySelectorAll("[data-mode]"))
      b.setAttribute("aria-pressed", String(b.dataset.mode === mode));
    await view.setMode(mode);
    view.setLayoutPositionsFromNodeAttribute(layout());
    await overview(false);
    refreshLabels();
    if (current) focus();
  };
  let previousLayer;
  function restore() {
    if (!isolated) return;
    view.nodeState(
      [...isolated].map((n) => n.i),
      "HIGHLIGHTED",
      { mode: "remove" },
    );
    view.nodeNoStateStyle({ discard: false });
    view.edgeNoStateStyle({ discard: false });
    view.setLayoutPositionsFromNodeAttribute(layout());
    layer = previousLayer;
    isolated = null;
    if ($("#related"))
      $("#related").textContent =
        (ru ? "Показать зависимости · " : "Show dependencies · ") + (deps(current).length + unlocks(current).length);
    refreshLabels();
  }
  function isolate() {
    const left = deps(current),
      right = unlocks(current);
    previousLayer = layer;
    layer = "deps";
    isolated = new Set([current, ...left, ...right]);
    sync();
    $("#related").textContent = ru ? "Вернуться к разделу" : "Back to section";
    view.nodeState(
      [...isolated].map((n) => n.i),
      "HIGHLIGHTED",
      { mode: "add" },
    );
    view.nodeNoStateStyle({ discard: true });
    view.edgeNoStateStyle({ discard: true });
    refreshLabels();
    if (mode === "3d") {
      view.frameNetwork({
        nodeIndices: [...isolated].map((n) => n.i),
        coverage: 1,
        paddingPx: 20,
        animate,
        focusMode: "bbox",
      });
      return;
    }
    const w = $("#map").clientWidth,
      h = $("#map").clientHeight;
    const coords = nodes.map((n) => [0, 0, 0]);
    const dx = Math.max(155, Math.min(w * 0.33, 365));
    const gap = Math.min(100, Math.max(50, (h - 140) / Math.max(left.length - 1, right.length - 1, 1)));
    left.forEach((n, i) => (coords[n.i] = [-dx, gap * ((left.length - 1) / 2 - i), 0]));
    right.forEach((n, i) => (coords[n.i] = [dx, gap * ((right.length - 1) / 2 - i), 0]));
    // Write the complete coordinate buffer before asking Helios to copy it on this frame.
    if (!net.getNodeAttributeInfo("neighbors")) {
      net.nodeAttribute("neighbors", coords, { type: "float", dimension: 3 });
      net.getNodeAttributeInfo("neighbors");
    }
    net.withBufferAccess(() => {
      const buf = net.getNodeAttributeBuffer("neighbors").view;
      for (const n of nodes) buf.set(coords[n.i], n.i * 3);
    });
    view.setLayoutPositionsFromNodeAttribute("neighbors");
    refreshLabels();
    view.cameraControls({ targetNodeIndices: [], followTarget: false, autoFit: false });
    const zoom = Math.min(1, w / (2 * dx + 172), h / (Math.max(0, left.length - 1, right.length - 1) * gap + 58));
    view.transitionCamera({ pan2D: [0, 0, 0], target: [0, 0, 0], zoom }, { durationMs: 0 });
  }
  function select(s) {
    restore();
    if (current) view.nodeState([current.i], "SELECTED", { mode: "remove" });
    pins.leave();
    hot = null;
    current = s;
    refreshLabels();
    $("#tip").hidden = true;
    if (s) {
      panel.card(s);
      view.nodeState([s.i], "SELECTED", { mode: "add" });
    } else $("aside").hidden = true;
    sync();
    focus();
  }
  function go(s) {
    const hash = s ? "#" + s.key : "";
    if (location.hash === hash) select(s);
    else if (!hash) {
      history.pushState(null, "", location.pathname + location.search);
      route();
    } else location.hash = hash;
  }
  function route() {
    $(".lang").hash = location.hash;
    const key = location.hash.slice(1);
    if (["tasks", "help", "unassigned"].includes(key)) {
      panel.find(true, null, key);
      return;
    }
    if ($("#find").open) $("#find").close();
    select(get(key));
  }
  window.addEventListener("hashchange", route);
  document.addEventListener("keydown", (e) => {
    if ($("dialog[open]")) return;
    if (e.key === "/") {
      e.preventDefault();
      panel.find();
    }
    if (e.key === "Escape" && !document.fullscreenElement) go(null);
  });
  $("#close").onclick = $("#fit").onclick = $("#percent").onclick = () => go(null);
  const expand = $("#expand");
  expand.hidden = !document.fullscreenEnabled;
  expand.onclick = () =>
    document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen();
  document.addEventListener("fullscreenchange", () => {
    expand.title = document.fullscreenElement
      ? ru
        ? "Свернуть"
        : "Exit full screen"
      : ru
        ? "На весь экран"
        : "Full screen";
    expand.setAttribute("aria-label", expand.title);
  });
  view.on("node:click", ({ detail }) => go(nodes[detail.index]));
  const tip = $("#tip");
  let x = 0,
    y = 0;
  function move() {
    tip.style.left = Math.max(2, Math.min(x + 15, $("#map").clientWidth - tip.offsetWidth - 5)) + "px";
    tip.style.top = Math.max(2, Math.min(y + 15, $("#map").clientHeight - tip.offsetHeight - 5)) + "px";
  }
  $("#map").onpointermove = (e) => {
    const box = $("#map").getBoundingClientRect();
    x = e.clientX - box.x;
    y = e.clientY - box.y;
    if (!tip.hidden) move();
  };
  view.on("node:hover:in", ({ detail }) => {
    const n = nodes[detail.index];
    if (!n || swapping || pins.hovering()) return;
    tip.innerHTML = panel.info(n);
    tip.style.setProperty("--tint", n.tint);
    tip.hidden = false;
    move();
  });
  $("#map").onpointerleave = () => (tip.hidden = true);
  view.on("node:hover:out", () => (tip.hidden = true));
  sync();
  await Promise.allSettled([
    document.fonts.load("600 20px Spectral", ru ? "Развитие" : "Roadmap"),
    document.fonts.load("400 14px Spectral", ru ? "Механики" : "Gameplay"),
  ]);
  await document.fonts.ready;
  await overview(false);
  refreshLabels();
  window.addEventListener("resize", () => {
    if (isolated) {
      restore();
      sync();
    }
    if (narrow() !== portrait) {
      portrait = narrow();
      view.setLayoutPositionsFromNodeAttribute(layout());
    }
    requestAnimationFrame(() => {
      refreshLabels();
      current ? focus() : overview(false);
    });
  });
  $("#busy").hidden = true;
  if (location.hash) route();

  // Helios preserves the projection and camera. Rebind the panel and marker hitboxes
  // by stable roadmap key because issue indices can change after any publication.
  return async (next) => {
    const key = current?.key;
    const parent = current?.parent;
    const wasIsolated = !!isolated;
    const scroll = $("#content").scrollTop;
    restore();
    pins.leave();
    hot = null;
    swapping = true;
    try {
      await view.replaceNetwork(next.net, { keepCamera: true, keepMappers: true, recreateRenderer: false });
      graph = next;
      ({ net, nodes, get, stages, types, parents, deps, unlocks } = graph);
      highlight = [];
      incoming = [];
      outgoing = [];
      view.setLayoutPositionsFromNodeAttribute(layout());
      pins.dispose();
      panel = inspector(graph, go, toggle);
      pins = markers();
      current = get(key);
      $("#tip").hidden = true;
      if (current) {
        panel.card(current);
        $("#content").scrollTop = scroll;
        if (current.parent !== parent) focus();
        view.nodeState([current.i], "SELECTED", { mode: "add" });
      } else if (key) {
        $("aside").hidden = true;
        history.replaceState(null, "", location.pathname + location.search);
        $(".lang").hash = "";
        focus();
      }
      if (wasIsolated && current) isolate();
      else sync();
      refreshLabels();
    } finally {
      swapping = false;
    }
  };
}
