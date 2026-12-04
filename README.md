# Nextbot Arena

Survival-parkour horror in the browser (Three.js). Play solo, or host a room for 2–8 friends over
peer-to-peer WebRTC (PeerJS). Static files only — runs on free GitHub Pages.

## Put it on GitHub Pages (one time)

1. On GitHub (signed in as **MaestroCharles**), create a new **public** repo named `nextbot-arena`.
   Don't add a README/license (this folder already has one).
2. Upload everything in this folder **except** `index.solo-original.html` (that's just the old solo file kept
   for comparison) — i.e. `index.html`, `README.md`, `assets/`, `lib/`, `tools/`.
   Easiest: repo page → **Add file → Upload files** → drag the files/folders in → **Commit changes**.
3. Repo **Settings → Pages** → *Build and deployment* → Source **Deploy from a branch** →
   Branch **main**, folder **/ (root)** → **Save**.
4. Wait a minute, then open **https://maestrocharles.github.io/nextbot-arena/** (HTTPS is required for
   multiplayer, pointer lock and audio — Pages gives you that automatically).

## Playing

- **Solo** — the original offline game.
- **Host Room** — enter a name → **Open Room**. You get a 4-character code (top-left panel, **Copy** button).
  Everyone explores until the host presses **Begin**. **Keep the host tab visible** — browsers freeze
  background tabs, and the host's tab runs the Nextbots for everyone.
- **Join Room** — enter a name and the host's code.
- Caught early? You spectate a living teammate (**Space** or **Next** to switch). The round ends when
  everyone is caught; the host presses **Next Round**.
- Joined mid-round? You spectate until the next round.
- The host can kick a player with the ✕ next to their name (click twice to confirm).
- B (pause bot) and R (respawn bot) are solo-only.

## Adding Nextbot faces and chase music

The first Nextbot each round uses the face you picked, or a random one. Its chase song is the audio
file with the same base name when that file is in the manifest (`nextbot_pig.png` or `.webp` plays
`nextbot_pig.mp3`). If there is no match, the song is `all_of_the_lights_full.mp3`. Later nextbots
keep their own faces; you hear whichever one is closest, on the same proximity volume. In multiplayer
the host picks the first face and sends each face id; every client chooses the song locally from those
faces. If the library is empty, or a file fails to load, it falls back to the built-in procedural face
("The Watcher") and procedural brass music.

1. Drop images into `assets/bots/` (`.png` best; `.jpg`, `.webp`, `.gif` also work).
   Aim for ~512×512 and under ~150 KB. Transparent PNG backgrounds look best.
2. Drop music into `assets/audio/` (`.mp3` best; `.ogg`, `.m4a`, `.wav` also work). Loop-friendly,
   96–128 kbps, under ~1.5 MB each.
3. List them in `assets/manifest.json`. Either:
   - run `python tools/update_manifest.py` from the repo folder (scans both folders and rewrites the file), or
   - edit it by hand (works fine in GitHub's web editor) — plain file names are enough:

   ```json
   {
     "bots": ["creepy_face.png", "grin.png"],
     "audio": ["siren_loop.mp3"]
   }
   ```

   Or with display names: `{ "id": "grin.png", "name": "The Grin", "file": "grin.png" }`.
4. Commit. Pages redeploys in about a minute.

Why a manifest? GitHub Pages is static and can't list a folder's contents, so the game needs the list.
Only files named in the manifest (inside `assets/bots/` or `assets/audio/`) are ever loaded — a host can
only choose *which* listed file, never point guests at an outside URL.

**Rights:** everything in a public repo can be downloaded by anyone. Only add images and music you made
or have permission to share.

Not in yet: players adding their own images/sounds at the end of a round (a later idea). The old
"Load Bot Image" / "Load Chase MP3" upload buttons were removed on purpose.

## How multiplayer works (for whoever maintains this)

- **Star topology, host-authoritative.** The host's browser is PeerJS id `nba-room-XXXX`; guests connect only
  to the host. The host runs the Nextbot AI (each bot hunts the nearest living player), catch checks,
  power-up spawns/claims, blackouts, the +1%/10 s speed creep, and the extra Nextbot every 60 s.
  Each player still moves their own character locally (no input lag).
- **Messages** (one reliable PeerJS data channel, PeerJS's built-in serialization/chunking):
  guest→host `join`, `ps` (20 Hz position), `bye`; host→guests `welcome`, `lobby`, `w` (20 Hz world snapshot:
  players + bots + survival time + blackout), and `ev` events (`countdown`, `active`, `sec`, `blackout`,
  `pu_sync`, `pu_claim`, `caught`, `round_over`, `reset`, `host_away`), plus `kick` / `full`.
- **NAT:** Google public STUN only, no TURN server (a TURN key would be public in this code).
  Most home networks connect fine. Some school/work/hotel Wi-Fi or strict mobile networks block
  peer-to-peer; if a friend can't join, they should try another network or a phone hotspot.
- **Signaling:** the free public PeerJS server (`0.peerjs.com`) only introduces players; game traffic
  is direct between browsers. If it hiccups, existing players stay connected.
- **Remote players** are interpolated HumanRigs with name tags and cheap analytical contact shadows — no
  extra lights, no raycasts, no shadow-casting, to stay within the original performance budget.
- **Libraries are bundled** in `lib/` (PeerJS 1.5.4, Three.js r160, MIT licenses included) so the game
  doesn't depend on unpkg at runtime. Fonts still come from Google Fonts (falls back to system fonts if blocked).
- **Storage:** only `localStorage` key `nba-player-name`. Uploads were removed, so the old IndexedDB store
  is no longer used.
- Console helper for testing: `window.__nbaDebug()` returns a read-only snapshot (mode, phase, players, bots…).
