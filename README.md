<p align="center"><img src="images/keyart.webp" alt="MONSTERDOME"></p>

# MONSTERDOME

A silly 3D party platformer for laptops that runs in the browser. Twenty-five monsters, five races, four survival maps, and one crown. Every show draws three knockout rounds and a last-one-standing final at random.

**Play:** https://stefanxg1.github.io/monsterdome/

Press **Play** and pick one of three:

- **Host Party** to get a 4-character code and an invite link for up to 20 players. Everyone meets on the stage in the lobby, and bots fill the empty places.
- **Join Party** with a code. No account needed.
- **Practice a Level** as often as you like.

The hanger at the top opens the locker, where you pick your monster and your name.

## Controls

Every level opens with a short loading screen that shows what to do; press Space to skip it when you play alone.

WASD or arrows to run, Space to jump, move the mouse to look, hold left click to grab, right click to dash, Escape for the menu. While somebody is being held, both players are a little slower and neither can jump. The one being held cannot dash either, but tapping Space loosens the grip. Emotes are on 1 to 4: wave, happy, laugh, be rude. When you are through or out, you watch the others: left click for the next one, right click for the one before.

## How it works

The game is `index.html`: Three.js for graphics, Rapier for physics, and real recorded sounds in `sounds/` (all public domain, see [the credits](sounds/CREDITS.md)). The monsters in `models/` are made in Blender by the scripts in `blender/`, each in full detail for close up and a light version (`models/lite/`) for far away. `posters.sh` makes the pictures on the cards. The five Frostfall monsters (Reindeer, Icebreaker, Jingle, Santa and Snowmancer, with their shared parts in `winter.py`) are battle pass rewards: the last word of their line in `SKINS` keeps them out of the locker and off the bots. The arena of The Last Drop (`models/arena/`) comes from `blender/arena/`: its tiles, walls, slime-spitting heads, crowd and crown. The pieces of Candy Sprint, Punch Alley, Midnight Mayhem, Turbo Tumble, Sticky Situation and the podium (`models/candy/`) come from `blender/candy/`. Players' browsers connect directly to the host's with PeerJS, so there is no game server. The party ends if the host leaves.
