// Each point corresponds to a landmark on the panorama, in percent.
export const landmarks = [
  ["visual", 43, 21], ["regions", 66, 29], ["engine", 86, 20], ["simulation", 52, 48],
  ["world", 39, 67], ["ai", 61, 75], ["mechanics", 74, 54], ["physics", 88, 75],
] as const;

export const topics: Record<string, string> = {
  "without-daedalus": "story", "blade-hits": "physics", "archery": "mechanics",
  "bow-numbers": "mechanics", "xardas-wrath": "ai", "bodies": "animation", "three-days": "ai",
};

// Small engraved symbols, drawn on a 32-unit grid.
export const icons: Record<string, string> = {
  modkit: "M4 8h8a4.5 4.5 0 1 1 8 0h6v7a4.5 4.5 0 1 1 0 8v6h-8a4.5 4.5 0 1 0-8 0H4v-7a4.5 4.5 0 1 0 0-8Z",
  "mod-tools": "M19 4a8 8 0 0 0-4 10L4 25a2.8 2.8 0 0 0 4 4l11-11a8 8 0 0 0 10-10l-6 6-5-5 5-6Z",
  "mod-data": "M2 9 16 3l14 6-14 6ZM3 16l13 6 13-6M3 23l13 6 13-6",
  "mod-luau": "m10 8-8 8 8 8M22 8l8 8-8 8M19 4l-6 24",
  "mod-games": "M3 9 16 3l13 6v14l-13 6-13-6ZM3 9l13 6 13-6M16 15v14M10 6l13 6v5",
  "mod-store": "M3 13 6 4h20l3 9a4.4 4.4 0 0 1-8.6 0 4.4 4.4 0 0 1-8.8 0 4.4 4.4 0 0 1-8.6 0ZM13 4l-1.4 9M19 4l1.4 9M5 17v11h22V17M12 28v-7h8v7",
  "mod-campaign": "M12 8a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM3 24a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM21 24a4 4 0 1 0 8 0 4 4 0 1 0-8 0ZM9 20l5-8m4 0 5 8M11 24h10",
  "mod-preflight": "M24 13a10 10 0 1 1-20 0 10 10 0 1 1 20 0ZM21 20l8 9M9 13l4 4 6-7",
  "mod-reload": "M5 14a11 11 0 0 1 19-6l3 4m0-8v8h-8M27 18a11 11 0 0 1-19 6l-3-4m0 8v-8h8",
  "mod-upgrades": "M4 23v5h24v-5M16 23V4M7 13l9-9 9 9",
  trilogy: "M3 6h7v21H3ZM12 4h7v23h-7ZM21 7h6l3 19-6 1ZM5 11h3m6-2h3m7 3h2M5 22h3m6 0h3m9 0h1",
  pass: "M2 25 10 6l6 12 6-14 8 21h-9M2 25h8m3 4 3-6 3 6",
  portal: "M5 28V15a11 11 0 0 1 22 0v13H5ZM10 28V15a6 6 0 0 1 12 0v13M16 3V1M3 9 1 7m28 2 2-2",
  media: "M3 5h26v19H3ZM11 28h10M16 24v4M13 9l8 5-8 5Z",
  audio: "M3 13h6l7-7v20l-7-7H3ZM21 11q5 5 0 10M25 7q9 9 0 18",
  interface: "M3 5h26v22H3ZM3 12h26M12 12v15M6 9h1m3 0h1m5 7h9m-9 5h6",
  video: "M2 5h28v22H2ZM7 5v22M25 5v22M2 11h5m-5 5h5m-5 5h5m18-10h5m-5 5h5m-5 5h5M13 11l7 5-7 5Z",
  vegetation: "M16 29V17Q1 19 2 5q14-1 14 12Zm0 4Q16 9 30 9q1 14-14 12ZM9 11l7 6m8-2-8 6M8 29h16",
  trees: "M16 2 7 12h4L4 20h5l-6 5h26l-6-5h5l-7-8h4ZM16 25v5m-4 0h8",
  shrubs: "M6 25a6 6 0 0 1 1-12 9 9 0 0 1 18 0 6 6 0 0 1 1 12ZM16 29V12m-7 5 7 6 7-6",
  grass: "M3 28h26M9 28Q8 19 2 14q9 2 12 14M13 23Q12 11 8 5q10 6 10 23M18 20q2-9 9-15-5 9-5 23M22 24q2-6 8-8-4 6-4 12",
  plants: "M4 28 21 11M9 23Q3 7 28 3q-1 21-19 20ZM16 9v7h7",
  herbs: "M16 30V5m0 9Q6 16 6 6q9 0 10 8Zm0 9Q4 24 3 15q12 1 13 8Zm0-3q10 1 12-10-10 0-12 10Zm0 7q11 0 13-7-9-1-13 7Z",
  flowers: "M16 17q-7 7-8 0-8-5 3-7-3-9 5-5 8-4 5 5 11 2 3 7-1 7-8 0ZM19 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0M16 17v13M6 22q6 0 10 6M25 22q-5 0-9 6",
  fungi: "M3 16a13 12 0 0 1 26 0ZM13 16q0 7-3 12 6 3 12 0-3-5-3-12M10 11h1m5-4h1m4 5h1",
  vines: "M5 3h22M10 3v15q0 10 10 10M21 3v10q0 5 6 5M10 12Q2 12 3 6q7 1 7 6Zm0 5q0-8 6-8 1 7-6 8Zm4 9q2-7 7-6 0 6-7 6Z",
  body: "M12 4q4 5 8 0l8 5-4 7-3-2-1 7 2 7H10l2-7-1-7-3 2-4-7ZM16 9v8m-5-4 5 1 5-1m-9 8h8",
  faces: "M5 10Q16-2 27 10l-2 11-9 9-9-9ZM8 12l5 2m11-2-5 2M16 14l-2 5h3m-4 4h6",
  eyes: "M2 17Q16-1 30 17 16 34 2 17ZM22 17a6 6 0 1 1-12 0 6 6 0 1 1 12 0ZM5 8l7-3m8 0 7 3",
  hair: "M8 28Q4 25 6 15C6-1 26-1 26 15q-1 9 3 12M4 26q6-5 8-14M10 24q7-4 8-17M14 29q7-4 7-15M21 20q-1 5 3 9",
  facial: "M4 5Q15 9 26 5v10q-2 11-11 14Q6 26 4 15ZM8 13q3-4 5 0m4 0q3-4 5 0M11 19q4 7 9 0Z",
  clothing: "M11 4Q16 12 21 4l9 5-4 7-4-2v14H10V14l-4 2-4-7ZM16 9v6m-6 8h12",
  armor: "M10 3 2 8l2 7 4-2 2 12 6 5 6-5 2-12 4 2 2-7-8-5Q16 9 10 3ZM8 13l2-10m14 10-2-10M9 16l7 4 7-4m-7 4V7m-6 15 6 4 6-4",
  weapons: "M4 28l7-7M6 16l10 10m-3-3L26 10l2-7-7 2L8 18ZM3 25l4 4M14 18l9-10",
  creatures: "M10 17q6-8 12 0c13 13 0 12-6 9-6 3-19 4-6-9ZM7 12a2.5 4 0 1 1-5 0 2.5 4 0 0 1 5 0Zm7-5a2.5 4 0 1 1-5 0 2.5 4 0 0 1 5 0Zm9 0a2.5 4 0 1 1-5 0 2.5 4 0 0 1 5 0Zm7 5a2.5 4 0 1 1-5 0 2.5 4 0 0 1 5 0Z",
  items: "M3 14q0-8 7-8h12q7 0 7 8v12H3ZM3 15h10m6 0h10M13 13h6v7h-6ZM8 7v19M24 7v19",
  household: "M5 5h17v18a5 5 0 0 1-5 5h-7a5 5 0 0 1-5-5ZM22 10h4q9 0-4 11M5 10h17M5 23h17M10 13v7m7-7v7",
  materials: "M16 3a13 13 0 1 1 0 26 13 13 0 1 1 0-26ZM16 3v26m2-18 5-5m-5 12 9-9m-9 16 11-11m-6 13 5-5",
  effects: "M13 3l2 10 9 3-9 3-2 10-3-10-8-3 8-3ZM24 2v9m-4-5h9m-5 16v8m-4-4h8",
  "asset-base": "M4 8a12 5 0 1 1 24 0 12 5 0 1 1-24 0ZM4 8v16a12 5 0 0 0 24 0V8M4 16a12 5 0 0 0 24 0",
  "save-system": "M5 4h18l5 5v19H5ZM10 4v9h12V4M18 7v3M10 28V18h13v10",
  bridge: "M10 16H7a6 6 0 0 1 0-12h6a6 6 0 0 1 5 9M22 16h3a6 6 0 0 1 0 12h-6a6 6 0 0 1-5-9M9 10l14 12",
  "frame-budget": "M4 4v23h25M8 20l5-8 5 5 9-12m-7 0h7v7",
  collision: "M12 18a5 5 0 1 1-10 0 5 5 0 1 1 10 0Zm18 0a5 5 0 1 1-10 0 5 5 0 1 1 10 0ZM16 3v8m-7-5 3 5m11-5-3 5M16 23v6",
  ragdoll: "M26 9a4 4 0 1 1-8 0 4 4 0 1 1 8 0Zm-7 3L9 22l-5-4-2 2m7 2 4 6 6-1M15 16l-5-5 2-6m3 11 8 4 6-4",
  projectiles: "M3 25Q13-6 28 17m-8-1 8 1 1-8M3 29h7m14 0h5",
  scheduler: "M29 16a13 13 0 1 1-26 0 13 13 0 1 1 26 0ZM16 8v8l6 4",
  routines: "M4 6h24v22H4ZM4 12h24M10 3v6m12-6v6M9 19l5 4 8-7",
  "routes-npc": "M9 24a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM9 24h9q9 0 4-6L11 12q-6-5 2-5h14m-5-5 5 5-5 5",
  "event-sync": "M4 14A12 12 0 0 1 26 9l1-6m-1 6-6-1M28 18A12 12 0 0 1 6 23l-1 6m1-6 6 1M16 12l4 4-4 4-4-4Z",
  conversation: "M3 5h26v17H16l-8 6v-6H3ZM9 11h14m-14 5h9",
  "branch-memory": "M19 29v-5l7-1v-5h3l-3-6C25-2 4 0 4 14q0 5 5 10v5M14 18a5 5 0 1 1 5-5q0 4-4 3t-1-4",
  decisions: "M16 29V18L6 8M6 15V8h7M16 18 26 8m-7 0h7v7",
  intent: "M28 17a13 13 0 1 1-13-13M22 17a7 7 0 1 1-7-7m0 7L28 4m-6 6V5l6-3-1 4 3 1-3 3Z",
  trade: "M3 11h26l-4-7H7ZM5 11v17h22V11M9 11v3a3 3 0 0 0 6 0v-3m0 3a3 3 0 0 0 6 0v-3M5 21h22",
  progression: "M16 2l4 9 10 1-8 7 2 10-8-5-8 5 2-10-8-7 10-1Z",
  crafting: "M4 27l13-14 3 3L7 30ZM13 9l5-6 11 11-5 6-4-4-3-3Z",
  companions: "M17 11a5 6 0 1 1-10 0 5 6 0 1 1 10 0ZM2 27q1-9 10-9t10 9M21 6c7-2 8 9 1 10m0 2q7 1 8 8",
  streaming: "M3 9l13-6 13 6-13 6ZM3 16l13 6 13-6M3 23l13 6 13-6",
  "physics-stream": "M3 24h26M3 29h26M6 4l9 4-4 9-9-4ZM19 10h10v10H19Z",
  renderer: "M3 5h26v18H3zM10 28h12M16 23v5M7 18l6-8 5 6 3-3 4 5ZM22 9h1",
  geometry: "M16 2l13 8v13l-13 7-13-7V10ZM3 10l13 8 13-8M16 18v12M3 23l13-21 13 21M3 23h26",
  models: "M16 2 3 9v14l13 7 13-7V9ZM3 9l13 7 13-7M16 16v14M9 5l13 8v6",
  objects: "M2 14 16 3l14 11H2Zm4 1v13h20V15M12 28v-8a4 4 0 0 1 8 0v8M4 28h24M16 9v2",
  characters: "M3 28v-4q0-4 9-6M29 28v-4q0-4-9-6M9 11a7 8 0 1 1 14 0c0 11-14 11-14 0ZM10 19l6 9 6-9M9 9q6 0 9-4l4 4",
  animation: "M22 5a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM4 15l6-5 7 1-5 8 8 2 3 8M17 11l4 5 6-3M12 19l-4 7H2",
  lighting: "M23 16a7 7 0 1 1-14 0 7 7 0 1 1 14 0ZM16 1v5m0 20v5M1 16h5m20 0h5M5 5l4 4m14 14 4 4M5 27l4-4M23 9l4-4",
  unassigned: "M4 6h24v20H4ZM4 17h7l2 4h6l2-4h7M12 10h8",
  visual: "M2 16Q16 -3 30 16Q16 35 2 16ZM22 16a6 6 0 1 1-12 0 6 6 0 1 1 12 0M16 13v6m-3-3h6M16 2v3M5 6l2 2m20-2-2 2M16 27v3",
  engine: "M13 3h6l1 4 3 1 4-1 3 5-3 3v3l3 3-3 5-4-1-3 1-1 4h-6l-1-4-3-1-4 1-3-5 3-3v-3l-3-3 3-5 4 1 3-1ZM22 16.5a6 6 0 1 1-12 0 6 6 0 1 1 12 0Z",
  simulation: "M16 3a13 13 0 1 0 13 13M16 3l-3-2m3 2-3 3M16 9v8l5 3M22 8h8m-4-4v8M6 16h1m9 9v1",
  ai: "M3 5h23v16H14l-7 6v-6H3ZM12 13l3-5 2 5 5 1-5 1-2 4-2-4-5-1ZM12 26h9l6 4v-4h3V12",
  world: "M2 26 13 6l11 20H2Zm15-13 4-6 10 19h-7M8 16l4-2 3 3 3-2M23 20l2-3 3 2M25 5a2 2 0 1 0 4 0 2 2 0 1 0-4 0",
  physics: "M4 3h24M16 3v7M9 10h14l6 12H17L9 10Zm0 0L3 22h14M3 22q6 10 14 0m0 0q6 10 12 0M16 6l-2-2m2 2 2-2",
  identity: "M6 29v-5l7-4v-3q-3-2-3-8a6 6 0 1 1 12 0q0 6-3 8v3l7 4v5ZM10 22l6 5 6-5M4 18l3-3-3-3m24 6-3-3 3-3M11 9q6 0 8-4l3 4",
  mechanics: "M5 3l5 2 15 17-3 3L5 9ZM19 27l8-8m-4 5 5 5M19 11l4-6 5-2-1 6-6 5M11 17l-5 6 3 3 5-6M5 20l8 8m-5-4-5 5",
  regions: "M2 26h28M4 25V10H2V5h3v2h3V5h3v5H9v6h14v-6h-2V5h3v2h3V5h3v5h-2v15M9 16v9m14-9v9m-11 0v-2a4 4 0 1 1 8 0v2M12 12l4-5 4 5M6 10h2m17 0h2",
  story: "M16 8Q10 4 2 6v19q8-2 14 2 6-4 14-2V6Q22 4 16 8v19M6 11l6 1m-6 4 6 1m-6 3 6 1m8-9 6-1m-6 6 6-1m-6 5 6-1",
  notr: "M5 6h9M5 26h9M9.5 6v20M18 6h9M18 26h9M22.5 6v20M2 16h1m26 0h1",
  colony: "M10 6h12M16 6v20M10 26h12M5 12l-3 4 3 4m22-8 3 4-3 4",
  mainland: "M2 6h7M2 26h7M5.5 6v20M12 6h8M12 26h8M16 6v20M23 6h7M23 26h7M26.5 6v20",
  barrier: "M2 25h28M3 25a13 17 0 0 1 11-17m5 0a13 17 0 0 1 10 17M20 2l-9 13h6l-4 8 9-12h-6Z",
  clock: "M29 16a13 13 0 1 1-26 0 13 13 0 1 1 26 0ZM3 16h26M16 3C6 10 6 22 16 29c10-7 10-19 0-26ZM6 9h20M6 23h20",
  voyage: "M3 21h26l-5 5H8ZM16 3v18M13 6 6 17h7ZM19 7l7 10h-7ZM2 29q4-3 7 0 4-3 7 0 4-3 7 0 4-3 7 0",
  continuity: "M13 4h15q3 0 2 6h-6m4-6q-4 0-4 6v14q0 4-4 4H5q-4 0-3-7h14q-1 7 4 7M7 21V9q0-5 6-5M11 10h9m-9 4h7m-7 4h4",
  final: "M3 9l8 7 5-12 5 12 8-7-4 14H7ZM7 27h18M16 15l-2 3 2 2 2-2ZM2 6v1m28-1v1M16 1v1",
};

for (const [id, symbol] of Object.entries({
  "mod-ui": "interface", "mod-worlds": "world", "mod-assets": "models", "mod-state": "save-system",
  "mod-story": "story", "mod-rules": "mechanics", "mod-ai": "ai", "mod-events": "clock",
  "mod-standalone": "engine", "mod-travel": "voyage", "mod-rewind": "continuity", "mod-targets": "asset-base",
  irdorath: "voyage", "living-worlds": "clock",
  controller: "animation", "dynamic-props": "household", "npc-tiers": "streaming", districts: "regions",
  perception: "visual", director: "continuity", combat: "weapons", inventory: "items", law: "physics", quests: "story",
})) icons[id] = icons[symbol]!;

for (const game of ["g1", "g2", "g3"]) {
  icons[game + "-sources"] = "M6 5h20v24H6ZM11 3h10v5H11ZM10 14h2m4 0h6m-12 5h2m4 0h6m-12 5h2m4 0h6";
  icons[game + "-converter"] = "M3 10h24l-6-6m6 6-6 6m8 6H5l6-6m-6 6 6 6";
  icons[game + "-base"] = icons.engine!;
  icons[game + "-world"] = icons.world!;
  icons[game + "-story"] = icons.story!;
  icons[game + "-rules"] = icons.mechanics!;
  icons[game + "-remaster"] = "M13 18 23 5q9-6 4 4L15 21Zm2 3q0 9-13 7c5-3 1-11 11-10M18 11l4 4";
}

export function issueStatus(issue: import("../../lib/issues").Issue, lang: Lang) {
  const ru = lang === "ru";
  if (issue.working) return ru ? "В работе" : "In progress";
  if (issue.beginner) return ru ? "Для новичков" : "Good first issue";
  if (issue.help) return ru ? "Нужна помощь" : "Help wanted";
  return ru ? "Открыта" : "Open";
}
