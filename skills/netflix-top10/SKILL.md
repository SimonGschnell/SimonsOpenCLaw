---
name: netflix-top10
description: Fetch Netflix Top 10 from FlixPatrol and sync to Stremio watchlist.
homepage: https://flixpatrol.com/top10/netflix/
metadata: {"clawdbot":{"emoji":"🎬","requires":{"bins":["node"],"envs":["STREMIO_EMAIL","STREMIO_PASSWORD"]}}}
---

# Netflix Top 10 → Stremio

Fetches the current Netflix Top 10 movies and TV shows from FlixPatrol and syncs them to your Stremio library.

## Instructions

Follow these steps exactly. Do NOT write temporary files — pass data directly as a CLI argument.

### Step 1: Fetch titles from FlixPatrol

Use `web_search` with these two queries:

```
site:flixpatrol.com top 10 netflix today movies
site:flixpatrol.com top 10 netflix today tv shows
```

From the search results, extract exactly 10 movie titles and 10 TV show titles.

### Step 2: Run the sync script

Pass all titles as a single inline JSON argument. Do NOT save to a file first — pass directly on the command line:

```bash
node scripts/netflix_stremio_sync.js '{"movies":["Title 1","Title 2","Title 3","Title 4","Title 5","Title 6","Title 7","Title 8","Title 9","Title 10"],"shows":["Title 1","Title 2","Title 3","Title 4","Title 5","Title 6","Title 7","Title 8","Title 9","Title 10"]}'
```

The script handles everything automatically:
- Resolves each title to an IMDB ID via Cinemeta
- Logs into Stremio using `STREMIO_EMAIL` and `STREMIO_PASSWORD` from the environment
- Removes previously synced items no longer in the top 10
- Adds new top 10 items to the Stremio library
- Prints a summary of changes

### Step 3: Report results

Share the script's summary output with the user. No further action needed.

## Important

- **Do NOT create temporary files.** The JSON argument goes directly on the command line.
- **Do NOT write to disk.** The script manages its own state file internally.
- Credentials come from the environment (`STREMIO_EMAIL`, `STREMIO_PASSWORD`) — do not hardcode them.

## Example

```bash
node scripts/netflix_stremio_sync.js '{"movies":["The Accountant 2","Back in Action","Interstellar","The Shawshank Redemption","Inception","The Dark Knight","Pulp Fiction","Fight Club","Forrest Gump","The Matrix"],"shows":["Adolescence","Zero Day","Squid Game","Wednesday","Stranger Things","The Witcher","You","Cobra Kai","Outer Banks","Bridgerton"]}'
```

Example output:
```
Resolved 20/20 titles.
Pushing 20 changes to Stremio...
  Done.
Summary: 5 added, 3 removed, 12 unchanged.
```
