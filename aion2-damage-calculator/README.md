# Aion 2 damage calculator 3.3

A single-page PvP calculator for Aion 2 (Global). Open `index.html` in a browser, no build step or server needed.

## What it does
- **Calculator:** your stats (Now vs Try) against an opponent: damage you deal and take per 1,000 hits, block / evade / endure / Restoration, crowd-control landing chances, Monte Carlo damage ranges, defense sliders against each counter stat, buff and debuff toggles, Theostones.
- **Rotation:** build your in-game macro line by line, mark hand-pressed skills, weave the light attack, set specialties and levels per skill. Simulates cooldowns, Cooldown Reduction, skill windows (Judgment, Annihilate, Overhead Slam…), block/evade-gated skills, buff windows, Combat Speed breakpoints, and time-to-kill (Monte Carlo + Markov chain).

## Sources
Skill data and mechanics from thegameswiki, MetaBot, Inven (KR) measurements, aion2timers breakpoints and patch notes. Korean-client measurements may differ on Global.

## Hosting
Turn on GitHub Pages (Settings → Pages → Deploy from branch → `main` / root) and the calculator is served at `https://<user>.github.io/<repo>/`.
