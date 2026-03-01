---
name: cron_netflix_top10
description: Fetch Netflix Top 10 from FlixPatrol and sync to Stremio watchlist.
homepage: https://flixpatrol.com/top10/netflix/
metadata: {"clawdbot":{"emoji":"🎬","requires":{"bins":["node"],"envs":["STREMIO_EMAIL","STREMIO_PASSWORD"]}}}
---

# Netflix Top 10 → Stremio

Fetches the current Netflix Top 10 movies and TV shows from FlixPatrol and syncs them to your Stremio library.

## Usage

### Step 1: Fetch Titles from FlixPatrol

Use `web_search` with these two queries to get current Netflix top 10:

```
site:flixpatrol.com top 10 netflix today movies
site:flixpatrol.com top 10 netflix today tv shows
```

Extract exactly 10 movie titles and 10 TV show titles from the search results.

### Step 2: Execute the Sync Script

Run `netflix_stremio_sync.js` with all titles as a single JSON argument:

```bash
node ~/.openclaw/workspace/skills/netflix-top10/netflix_stremio_sync.js '{"movies":["Title 1","Title 2",...,"Title 10"],"shows":["Title 1","Title 2",...,"Title 10"]}'
```

**Arguments:**
- Single positional argument: JSON string with format `{"movies":["..."],"shows":["..."]}`
- No flags or options needed

**Environment Variables Required:**
- `STREMIO_EMAIL` — Stremio account email
- `STREMIO_PASSWORD` — Stremio account password

### Script Execution Details

When run, `netflix_stremio_sync.js` automatically:

1. **Resolves titles** to IMDB IDs via Cinemeta API
2. **Authenticates** to Stremio using environment credentials
3. **Compares** current top 10 against previously synced items
4. **Removes** items no longer in top 10 from Stremio library
5. **Adds** new top 10 items to Stremio library
6. **Saves** current item IDs to `.netflix_top10_ids.json` state file
7. **Outputs** summary of changes (added/removed/unchanged counts)

### Step 3: Report Results

Share the script's summary output with the user.

## Output Format

The skill outputs a sync summary showing changes made to your Stremio library:

```
🎬 Netflix Top 10 Sync Complete

✅ Resolved: 20/20 titles
📤 Pushing to Stremio...
  ✓ Done

📊 Sync Summary
  ➕ Added: 5 titles
  ➖ Removed: 3 titles
  ✳️ Unchanged: 12 titles
```

## Important

- **Do NOT create temporary files.** The JSON argument goes directly on the command line.
- **Do NOT write to disk.** The script manages its own state file internally.
- Credentials come from the environment (`STREMIO_EMAIL`, `STREMIO_PASSWORD`) — do not hardcode them.

## Example

```bash
node ~/.openclaw/workspace/skills/netflix-top10/netflix_stremio_sync.js '{"movies":["The Accountant 2","Back in Action","Interstellar","The Shawshank Redemption","Inception","The Dark Knight","Pulp Fiction","Fight Club","Forrest Gump","The Matrix"],"shows":["Adolescence","Zero Day","Squid Game","Wednesday","Stranger Things","The Witcher","You","Cobra Kai","Outer Banks","Bridgerton"]}'
```

Example output:
```
Resolved 20/20 titles.
Pushing 20 changes to Stremio...
  Done.
Summary: 5 added, 3 removed, 12 unchanged.
```
