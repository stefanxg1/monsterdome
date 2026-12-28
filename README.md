<p align="center"><img src="images/keyart.webp" alt="MONSTERDOME"></p>

# MONSTERDOME

A silly 3D party platformer for laptops that runs in the browser. Thirty monsters, five races, four survival maps, and one crown. Every show draws three knockout rounds and a last-one-standing final at random.

**Play:** https://stefanxg1.github.io/monsterdome/

Press **Play** and pick one of three:

- **Host Party** to get a 4-character code and an invite link for up to 20 players. Everyone meets on the stage in the lobby, and bots fill the empty places.
- **Join Party** with a code. No account needed.
- **Practice a Level** as often as you like.

The hanger at the top opens the locker, where you pick your monster and your name.

## Battle pass

The crown at the top opens all battle passes, four cards in a row. One pass is active at a time, and only that one earns XP; the others keep their progress. A card opens the rewards of its pass, and the arrow there leads back. The badge with your level and XP in the bottom left of the play page goes straight to the active pass. Season 1 is **Frostfall**: 21 levels with gold, chests of gold and five new monsters: Reindeer at level 4, Icebreaker at 8, Jingle at 12, Santa at 16 and Snowmancer at 21. Reaching the level puts the monster in your locker.

Every show earns XP: 25 for playing a round, 25, 35 and 50 for getting through rounds one to three, 20 for coming first in a race and 150 for the crown. Playing with a friend makes that a quarter more, and the first show of the day adds 100. Practice earns no XP, only best times. Progress is kept in your browser, like your crowns.

Season 2, **Cursed Hollow**, only has its card so far. To open it, replace `soon: true` in `PASSES` with its levels, monsters and chests, and add its logo and backdrop.

The logo, the backdrop and the card of a season are `images/pass/<season>.webp`, `<season>-wide.webp` and `<season>-card.webp`. The stage, the snow around it and the falling flakes are 3D, in `winter` in `index.html`. The backdrop of the play page and the locker is `images/lobby.webp`; the lake of slime in front of it is 3D and ends at the rim painted in the picture, so a new picture may need another shoreline in `lake.goo`. The podium after a show stands in the same lake, in front of the same picture; its drums, stages and confetti are in `FINALE` in `index.html`.

To put a real monster in the pass, add it to `SKINS` with the season as the last word of its line, and write its name in `PASSES` in `index.html`.

## Controls

Every level opens with a short loading screen that shows what to do; press Space to skip it when you play alone.

WASD or arrows to run, Space to jump, move the mouse to look, hold left click to grab, right click to dash, Escape for the menu. While somebody is being held, both players are a little slower and neither can jump. The one being held cannot dash either, but tapping Space loosens the grip. Emotes are on 1 to 4: wave, happy, laugh, be rude. When you are through or out, you watch the others: left click for the next one, right click for the one before.

## How it works

The game is `index.html`: Three.js for graphics, Rapier for physics, and real recorded sounds in `sounds/` (all public domain, see [the credits](sounds/CREDITS.md)). The monsters in `models/` are made in Blender by the scripts in `blender/`, each in full detail for close up and a light version (`models/lite/`) for far away. `posters.sh` makes the pictures on the cards. The five Frostfall monsters (Reindeer, Icebreaker, Jingle, Santa and Snowmancer) share the parts in `winter.py`. `pass.py` makes the gold and the chest of the battle pass (`images/pass/`), and `frost.py` five placeholder monsters for a season that has none yet (`models/pass/`), which `gltfpack` then shrinks with the settings in `pack.sh`. The arena of The Last Drop (`models/arena/`) comes from `blender/arena/`: its tiles, walls, slime-spitting heads, crowd and crown. The pieces of Candy Sprint, Punch Alley, Midnight Mayhem, Turbo Tumble and Sticky Situation (`models/candy/`) come from `blender/candy/`. Players' browsers connect directly to the host's with PeerJS, so there is no game server. Where a strict network blocks that, a relay from Metered passes the messages on (`RELAY` in `index.html`). The party ends if the host leaves.
