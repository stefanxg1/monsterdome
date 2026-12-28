# Modelling Monster Dome characters in Blender

Rules for any AI agent, on any machine. The quality standard is **Snowmancer**: `blender/frostfall/snowmancer.py`, built on `blender/frostfall/studio.py`. Read both before you model anything.

If `blender/frostfall/` is missing, it is not on your branch yet. Ask the user which branch has it. Do not rebuild it from memory.

## Which pipeline

| | `blender/frostfall/` | `blender/kit.py` + `monster.py` |
|---|---|---|
| Use for | all new, high-quality monsters | monsters the game loads today |
| Renderer | Cycles, `studio()` in `studio.py` | Eevee, `stage()` in `kit.py` |
| Monster faces | **-y** | **+y** |
| Origin | ground at z = 0 | middle of the body |
| Result | pictures and a `.blend` | `.glb` in `models/` and `models/lite/` |

- Never copy coordinates from one to the other without turning them round.
- Frostfall models are **not in the game yet**. They need a lighter mesh and baked materials first. Do not start that unless asked.
- The older Frostfall monsters (`winter.py`, `santa.py` and so on, on `claude/frostfall-monsters-design-cd974d`) show the idea of each character, not the quality to aim for.

## How the user wants you to work

1. **One monster at a time.** Order after Snowmancer is the user's choice.
2. **Look at the original artwork first.** The reference sheets are not in the repo. If you do not have them, ask the user to attach them.
3. If the art and the user's words differ, the user's words win.
4. Model, check your own drafts, fix what is wrong, then show screenshots in the chat: front, three-quarter, back and a face close-up.
5. **Stop and wait for a clear yes** before the next monster. Check that Snowmancer itself was approved.
6. **No big final render sets** unless asked. Small drafts are enough for this user.
7. Before a big change of design, copy the script to `out/<name>_v1.py` so the user can go back.

What the user has asked for so far:

- **Snowmancer:** angry, no ice, sticks for brows, arms and legs, red scarf, black hat.
- **Santa:** drunk eyes. **Reindeer:** normal open eyes. **Jingle:** the yeti with antlers. **Icebreaker:** the penguin.
- **Body shape:** chubby, with short arms and legs. "A bit too long" and "a bit more chubby" were real corrections.
- **Head:** it must sit on the body. The user noticed at once when it seemed to float.

## The look

- Rounded, chunky shapes. Soft creases where parts meet, never a hard line.
- Subtle surface texture: `lumps()` in the shape (about `.005` large, `.0015` fine), plus `bump()` in the material.
- Glossy cartoon finish from `Look(...)`: coat, a little light inside (`sss`), sheen on cloth.
- Model the eyes, mouth, tongue and teeth for real. The mouth is cut into the head, dark inside.
- Use the materials (`snow`, `plush`, `bark`, `ice`), lights, camera and backdrop in `studio.py`. **Never copy them into a monster file.**
- A material that several monsters need goes in `studio.py` as a new function. Do not change existing values there: that changes approved monsters.
- Compare colours by sampling pixels in the art and in your draft, not by eye. The light changes a colour, so adjust the material and sample again:

```bash
"$B" -b --factory-startup --python-expr "import bpy,sys; f,*P=sys.argv[sys.argv.index('--')+1:]; im=bpy.data.images.load(f); w,h=im.size; n=im.channels; a=im.pixels[:]; [print('PROBE',p,'#%02x%02x%02x'%tuple(round(v*255) for v in a[((h-1-y)*w+x)*n:][:3])) for p in P for x,y in [map(int,p.split(','))]]" -- picture.png 300,250 220,100
```

## How a monster script is built

Copy the structure of `snowmancer.py`: materials, body, head and face, clothes, limbs, pictures.

- Shapes are distance functions: `ell`, `ball`, `cone`, `tube`. Join with `su`, cut with `ss`, overlap with `si`. The last number is how soft the seam is.
- `sculpt(name, f, lo, hi, vox, mat, at, parent, **marks)` makes the mesh. `lo` and `hi` must leave room round the shape, or it is cut flat.
- `vox` is the detail: `.008` body, `.006` head, `.0035` to `.0055` for small parts.
- Colour areas are marks: pass `mouth=function` to `sculpt`, read it in the material with `mark('mouth')`.
- Hang parts on `joint(...)` (torso, head, each arm, each leg) so the monster can be posed.
- Put parts on a surface with `onto(f, x, z)` (from the front) or `outward(f, o, d)` (any direction). Do not write your own ray.
- `L` and `R` in names are left and right **as you look at the monster**.

## Run it

From the repo root. macOS:

```bash
B="/Applications/Blender.app/Contents/MacOS/Blender"
```

Windows, in Git Bash:

```bash
B="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
```

Draft, the one to use nearly always:

```bash
QUICK=1.6 SAMPLES=24 SIZE=.5 "$B" -b --factory-startup --python-exit-code 3 -P blender/frostfall/snowmancer.py -- blender/frostfall/out hero,left34,face
```

Full-detail `.blend` for the user to open, with one small picture:

```bash
mkdir -p blender/frostfall/out && SAMPLES=24 SIZE=.5 BLEND=blender/frostfall/out/snowmancer.blend "$B" -b --factory-startup --python-exit-code 3 -P blender/frostfall/snowmancer.py -- blender/frostfall/out hero
```

| Setting | Default | Meaning |
|---|---|---|
| `QUICK` | 1 | mesh coarseness, 2 = half the detail. Stay at 2 or below: at 5 small parts vanish and the script crashes |
| `SAMPLES` | 160 | Cycles samples |
| `SIZE` | 1 | picture scale, 1 = 1200 x 1500 for the whole body |
| `BLEND` | none | also save a `.blend` here. The folder must exist |

- Views, separated by commas without spaces: `hero`, `front`, `left34`, `side`, `back34`, `back`, `face`, `scarf`, `hat`, `hands`, `feet`. The default is `hero`. Every monster needs the first seven; the rest are its own close-ups.
- Always give the output folder. Without it, pictures land in `out/` where you stand, which git does not ignore.
- In PowerShell, set `$env:QUICK='1.6'` and so on first, start with `& $B`, and put the views in quotes.
- `blender/run.sh` is for the older pipeline. It passes no folder or views, and stops after 280 seconds.
- Read the log for `Traceback` and `PROBE`.

**Speed.** The draft above takes about a minute on the user's M1 Mac. Expect a few minutes the first time, because Cycles compiles its GPU kernels once. The full-detail `.blend` takes about a minute and a half. Render two or three views, not all eleven.

**Windows graphics card.** `studio.py` only asks for `METAL`, which exists only on a Mac. On Windows that fails safely: the log says `PROBE on the processor`, and Cycles renders on the CPU. The look should be the same, only slower. This comes from reading the code and has not been tried on the PC yet, so check it on your first run. If you see that line, use fewer views and tell the user. Fix it in `studio()` only if they agree, never in a monster file.

## Check before you show it

Look at front, three-quarter, side, back and the face close-up. All of these really happened:

- [ ] Tooth roots or the tongue poke through the lip.
- [ ] The root of the nose shows inside the mouth.
- [ ] The nose hides the mouth or an eye from the `hero` angle.
- [ ] A part sits at the centre of the head. Its ray started where the distance values are noisy; `outward` starts `.15` out for this reason.
- [ ] Limbs look glued on. Push them in and pack material round the joint, as `body()` does in `snowmancer.py`.
- [ ] The head floats, or there is a gap at the neck. Check from behind too.
- [ ] The chin is buried in the scarf. Close the neck, but keep the mouth clear.
- [ ] Arms, legs or claws are too long.
- [ ] Bark is too shiny or blotchy.
- [ ] Purples drift to blue. Sample them.

## Files

- **The scripts are the source of truth.** Commit them, and only when the user asks.
- `.blend` files and pictures go in `blender/frostfall/out/`, which git ignores. They do not travel to another machine: build them again there.
- Add files by name. `__pycache__/`, `.DS_Store` and `blender/out/` are not ignored, so `git add blender` would pick them up.

## The older pipeline, in short

- One script per monster, such as `blender/yeti.py`, starting with `from monster import *` and ending with `finish(...)`. Output goes to `blender/out/`.
- `bash blender/run.sh <full path to script>` builds one. It calls PowerShell, so it is Windows only.
- `bash blender/pack.sh <game folder> <folder with node_modules>` shrinks everything in `blender/out/`, copies it into `models/`, `models/lite/` and `images/monsters/`, updates `models/monsters.json` and runs `stamp.sh`. It needs `meshoptimizer` and `gltfpack` from npm.
- `stamp.sh` gives the art a new version number in `index.html`. Its `sed -i` fails on macOS.
