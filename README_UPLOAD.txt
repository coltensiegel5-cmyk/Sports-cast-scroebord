SPORTSCAST STUDIO — 2026 NFL TV SCOREBUGS

Upload app.py, controller.html, overlay.html, and README_UPLOAD.txt to the existing GitHub repository root. Commit and wait for Render to deploy.
NFL selector: NBC / FOX / CBS / Prime Video / ESPN-ABC. Recreated from the ColorWay Sports October 13, 2026 reference images; not official network assets or exact broadcast fonts.
College football designs and Purdue fallback retained from SPORTSCAST_PURDUE_FIX.zip.
Existing controller code, server API and OBS URL remain unchanged. External team logos use existing URLs and show team abbreviations if unavailable.
Local controller and OBS renderer checked with sample data; live network/deployment not verified.

NBC score color update: both score boxes use the selected team primary color, with glossy shading and a dark outline for white scores. Other designs unchanged.

Expanded TV selector: Netflix Gridiron, NFL International World Feed (approximate), NFL Network (shared ESPN layout), YouTube NFL Brazil 2025. Nine selectable presets, eight distinct layouts. All are original web recreations, not network production assets. Previews use temporary logo cutouts from the supplied Dallas–Seattle screenshot; deployed code uses existing team logo URLs. Controller selection and OBS renderer tested locally with sample data.


BROADCAST MOTION UPDATE
All nine NFL presets have individually tuned static spotlights, moving light sweeps, logo edge highlights, score transitions, possession and down changes, play-clock transitions, and flag/review/timeout/field-goal highlights. Existing touchdown controls now have network-inspired styling. Motion respects the browser reduced-motion preference. These are original recreations, not official network files. College Football remains unchanged.

LIVE STATS UPDATE
Upload ALL six files from this ZIP to your existing GitHub repository root (app.py, controller.html, overlay.html, stats_backend.py, stats.html, README_UPLOAD.txt). Do not delete other repository files. The controller code remains unchanged.
Open Live Stats from the scoreboard controller (opens a new tab so your main controller stays running). Select NFL or College Football (FBS), date, and game. Team and player box scores refresh every 15 seconds from ESPN's unofficial game-summary feed; availability and actual data latency depend on ESPN. Choose a player row or team comparison, then Show on OBS. Hide on OBS clears the graphic. Use /obs/stats as a separate 1280 x 480 Browser Source; keep /obs for the original scorebug. Stats selection is server-memory only, so a service restart clears the graphic. No real game stats are embedded in this update; previews use fictional sample values. Local server API, authentication, team/player rendering and independent OBS show/hide passed fixture tests; actual ESPN requests and live Render deployment were not verified.

LIVE GAMES + MANUAL CONTROL
Upload all six files together, replacing their matching files in the repository.
In NFL or College Football, choose a date and Find games. Select a game and press Start Auto / Resume. The controller polls ESPN every 15 seconds and sends its normal scoreboard state to the existing OBS view. The controller must stay open. Manual Control stops automatic changes; editing a game control also pauses them. Resume replaces available manual values with the latest game state. A page reload starts in Manual for safety. Feed delays/errors retain the last scoreboard. The feed is unofficial and may omit fields; missing play clock is hidden while in Auto. Missing timeouts/clock can retain previous or initial values, as noted on the controller; use Manual to correct them. Live Stats remains a separate page/source. The live scoreboard does not stream game video. Local testing used a sample feed, not a real-time ESPN connection.
