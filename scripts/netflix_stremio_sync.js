#!/usr/bin/env node

// Netflix Top 10 → Stremio Library Sync
// Usage: node netflix_stremio_sync.js '<json>'
// JSON format: { "movies": ["Title1", ...], "shows": ["Title1", ...] }
//
// Environment: STREMIO_EMAIL, STREMIO_PASSWORD

const path = require("path");
const fs = require("fs");

const CINEMETA_BASE = "https://v3-cinemeta.strem.io";
const STREMIO_API = "https://api.strem.io/api";
const STATE_FILE = path.join(__dirname, ".netflix_top10_ids.json");

async function resolveCinemeta(title, type) {
  const url = `${CINEMETA_BASE}/catalog/${type}/top/search=${encodeURIComponent(title)}.json`;
  const res = await fetch(url);
  if (!res.ok) {
    console.error(`  Cinemeta lookup failed for "${title}" (${type}): ${res.status}`);
    return null;
  }
  const data = await res.json();
  const metas = data?.metas;
  if (!metas || metas.length === 0) {
    console.error(`  No Cinemeta results for "${title}" (${type})`);
    return null;
  }
  const best = metas[0];
  return {
    id: best.id,
    name: best.name,
    type: best.type,
    poster: best.poster || null,
  };
}

async function stremioLogin(email, password) {
  const res = await fetch(`${STREMIO_API}/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) throw new Error(`Stremio login HTTP ${res.status}`);
  const data = await res.json();
  if (!data.result?.authKey) {
    throw new Error(`Stremio login failed: ${JSON.stringify(data)}`);
  }
  return data.result.authKey;
}

async function datastorePut(authKey, collection, changes) {
  const res = await fetch(`${STREMIO_API}/datastorePut`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ authKey, collection, changes }),
  });
  if (!res.ok) throw new Error(`datastorePut HTTP ${res.status}`);
  return res.json();
}

function makeLibraryItem(meta, removed = false) {
  const now = new Date().toISOString();
  return {
    _id: meta.id,
    name: meta.name,
    type: meta.type,
    poster: meta.poster,
    posterShape: "poster",
    background: "",
    logo: "",
    year: "",
    removed,
    temp: false,
    _ctime: now,
    _mtime: now,
    state: {
      lastWatched: null,
      timeWatched: 0,
      timeOffset: 0,
      overallTimeWatched: 0,
      timesWatched: 0,
      flaggedWatched: 0,
      duration: 0,
      video_id: null,
      watched: null,
      noNotif: true,
      season: 0,
      episode: 0,
    },
  };
}

async function main() {
  const email = process.env.STREMIO_EMAIL;
  const password = process.env.STREMIO_PASSWORD;
  if (!email || !password) {
    console.error("Error: STREMIO_EMAIL and STREMIO_PASSWORD must be set");
    process.exit(1);
  }

  const input = process.argv[2];
  if (!input) {
    console.error('Usage: node netflix_stremio_sync.js \'{"movies":["..."],"shows":["..."]}\'');
    process.exit(1);
  }

  let titles;
  try {
    titles = JSON.parse(input);
  } catch (e) {
    console.error(`Invalid JSON input: ${e.message}`);
    process.exit(1);
  }

  const movies = titles.movies || [];
  const shows = titles.shows || [];

  // 1. Resolve all titles via Cinemeta
  console.log("Resolving titles via Cinemeta...");
  const resolved = [];

  for (const title of movies) {
    console.log(`  Movie: "${title}"`);
    const meta = await resolveCinemeta(title, "movie");
    if (meta) {
      console.log(`    → ${meta.id} (${meta.name})`);
      resolved.push(meta);
    }
  }

  for (const title of shows) {
    console.log(`  Show: "${title}"`);
    const meta = await resolveCinemeta(title, "series");
    if (meta) {
      console.log(`    → ${meta.id} (${meta.name})`);
      resolved.push(meta);
    }
  }

  if (resolved.length === 0) {
    console.error("No titles could be resolved. Aborting.");
    process.exit(1);
  }

  console.log(`\nResolved ${resolved.length}/${movies.length + shows.length} titles.`);

  // 2. Authenticate to Stremio
  console.log("\nLogging into Stremio...");
  const authKey = await stremioLogin(email, password);
  console.log("  Authenticated.");

  // 3. Load previous netflix-top10 IDs from local state file
  let previousIds = [];
  try {
    previousIds = JSON.parse(fs.readFileSync(STATE_FILE, "utf8"));
  } catch {
    // No previous state
  }
  console.log(`\nPrevious sync had ${previousIds.length} items.`);

  // 4. Build changes: remove old items, add new ones
  const changes = [];
  const newIds = new Set(resolved.map((m) => m.id));

  // Remove old items that are not in the new list
  for (const oldId of previousIds) {
    if (!newIds.has(oldId)) {
      console.log(`  Removing: ${oldId}`);
      changes.push({ _id: oldId, removed: true, _mtime: new Date().toISOString() });
    }
  }

  const previousIdSet = new Set(previousIds);

  // Add/update new items
  for (const meta of resolved) {
    if (previousIdSet.has(meta.id)) {
      console.log(`  Keeping: ${meta.name} (${meta.id})`);
    } else {
      console.log(`  Adding: ${meta.name} (${meta.id})`);
    }
    changes.push(makeLibraryItem(meta, false));
  }

  // 5. Push changes to Stremio
  if (changes.length > 0) {
    console.log(`\nPushing ${changes.length} changes to Stremio...`);
    await datastorePut(authKey, "libraryItem", changes);
    console.log("  Done.");
  } else {
    console.log("\nNo changes needed.");
  }

  // 6. Save current IDs to state file
  fs.writeFileSync(STATE_FILE, JSON.stringify(resolved.map((m) => m.id), null, 2));
  console.log(`  State saved to ${STATE_FILE}`);

  // 7. Summary
  const added = resolved.filter((m) => !previousIdSet.has(m.id)).length;
  const removed = previousIds.filter((id) => !newIds.has(id)).length;
  const kept = resolved.length - added;

  console.log(`\nSummary: ${added} added, ${removed} removed, ${kept} unchanged.`);
  console.log("Titles in Stremio:");
  for (const meta of resolved) {
    console.log(`  ${meta.type === "movie" ? "🎬" : "📺"} ${meta.name} (${meta.id})`);
  }
}

main().catch((err) => {
  console.error(`Fatal error: ${err.message}`);
  process.exit(1);
});
