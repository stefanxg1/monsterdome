# Little Monsters

A silly 3D party platformer that runs in the browser. Three knockout races, a last-one-standing final and one crown.

**Play:** https://stefanxg1.github.io/little-monsters/

- **Play** against bots.
- **Host party** to get a 4-character code and an invite link for up to 10 players.
- **Join party** with a code. No account needed.

## Controls

WASD or arrows to run, Space to jump, Shift or click to dive, hold E or right mouse to grab, F to be rude, M for the menu. Touch controls appear on phones.

## How it works

Everything is in `index.html`: Three.js for graphics, Rapier for physics, and sound made in code. Players' browsers connect directly to the host's with PeerJS, so there is no game server. The party ends if the host leaves.
