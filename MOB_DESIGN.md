# How to design a mob

A new mob should look like something Mojang forgot to ship. The test is the husk: put it next to a zombie and you know at once that it is related, where it lives and that it is a different animal. This page lists what every mob must have and the steps to add one.

[All current mobs](BESTIARY.md) · [Where they spawn](REGIONAL_VARIANTS.md) · [Build and test commands](README.md)

## Requirements

A mob is finished when every line here is true.

### Idea

- One sentence says what it is, where it lives and what it does to a player. "A powder monkey: a creeper in a gunpowder keg that runs across your deck."
- It belongs to a place or an event. Its materials come from there: peat and lily pads in Blackmere, tarred wood and tarnished gold on a pirate ship.
- The look announces the danger. Something that burns you glows orange. Something that poisons you carries spores.
- No other mob already does this. Check the bestiary first.

### Silhouette

- You can name it from its black outline at 20 blocks. Run the sheet tool small and squint.
- It keeps the proportions of its vanilla body, because the hitbox and the movement stay vanilla.
- One large shape does the work: a hat, a barrel, antlers, a shell. Add two or three small details and stop.
- It reads from the back and the side too. Players see more backs than fronts.

### Colour and texture

- One texture pixel is one model unit, the same as vanilla. No finer detail, no smooth gradients, no noise.
- Every material is a ramp of four to six colours. Shadows shift towards blue or purple and lights towards yellow.
- Three materials at most cover most of the body. One small accent colour sits near the face or the weapon.
- The light comes from above. Undersides and the lower edge of cloth are darker.
- The face is readable: eyes have the strongest contrast on the body.
- Glow is for eyes, flames, lanterns and magic only.
- The body is fully opaque. Alpha is 0 or 255, never between. The vanilla mob underneath is hidden and nothing may rely on it.

### Originality

- All shapes and pixels are drawn by the code in `art/`. Do not copy or trace textures or models from Minecraft, mods or resource packs. Creeper Overhaul is a reference for quality, not a source.

### Model

- The front faces north (-Z), Y is up, 16 units are one block and the feet rest on Y 0. The mob's right hand is +X.
- The head bone is called `hi_head`. The `hi_` prefix makes it follow where the mob looks. Hats and beards hang from that bone.
- Anything that should swing has its own bone with the pivot where it is attached.
- Thin parts do not share a plane with another surface, or they flicker. Leave at least 0.05 units between them.
- Aim for under 60 cubes. A crowd of 35 variants can stand near one player.

### Animation

Every mob needs these four clips. `finish()` creates good defaults for the standard bodies.

| Clip | Rule |
|---|---|
| `idle` | Loops. About 4 seconds of breathing, never a frozen pose. |
| `walk` | Loops. Drawn for 0.1 blocks per tick. The plugin speeds it up or slows it down to match the ground. |
| `hurt` | About 0.3 seconds. |
| `death` | At most 1 second. The server removes a dead mob after 20 ticks. |

These depend on the body.

| Body | Also needs |
|---|---|
| Zombie, drowned | `aggro`, `attack`, `swim` |
| Husk | `aggro`, `attack` |
| Skeleton | `aggro`, `shoot`, `attack` |
| Bogged | `aggro`, `shoot` |
| Stray and elementals | `shoot`, `attack` |
| Creeper | `swell` |
| Spider, silverfish | `attack` |
| Mooshroom | `graze` |
| Pirate that boards | `leap`, looping. Gunners, boatswains and captains also use `shoot`. |

- A looping clip ends in the pose it starts in. The tests fail on a jump of more than 0.2.
- An attack has a wind-up the player can see, a fast hit and a slower return. The hit lands before the middle of the clip.
- Weight moves first. Hips and body turn before the arm.
- Loose parts such as cloth, chains and tails lag behind the body. Give their bone a `sway` and the idle and walk clips move it for you.
- Clips layer by priority: aim 10, swim 15, hurt 20, strike 30, swell and leap 40. **BetterModel plays `death` itself at the lowest priority.** If you add a new clip that can still be running when the mob dies, add its name to the list in `Bodies.death`. Otherwise it hides the death and leaves a statue.

### Behaviour

- One trait, from the table below. One readable effect is better than three.
- Stats stay near the vanilla body. Country and gear scaling come on top.
- No block damage, ever. Creeper bursts clear their block list.
- A mob that needs a special attack gets a warning first: a sound, a pose and at least half a second.

### Hidden vanilla bodies

The client still draws some parts of an invisible mob, so the choice of body matters.

| Body | Catch |
|---|---|
| Spider | Its eyes glow through. The head must be a solid box around them. A test checks this. |
| Silverfish | Has no glowing eyes. Use it for crabs, rats and other low creatures. Scaled to 2.4. |
| Stray | Used for elementals. Its arrows become a thrown item, set in `Throws.java`. |
| Dolphin, cod, turtle, parrot | For sea life. Their AI is off and `Voyages.java` steers them. |
| Any undead | Burns in daylight unless `PreventSunburn` is true in the generated YAML. |

## Steps

### 1. Add it to the roster

Add a line to [roster.txt](roster.txt) under the right pool.

```
[blackmere 504c32 819345 c4f397 blackmere]
zombie hood sturdy Peat Cutter
```

The line is body, headdress, trait, name. Names use letters and spaces only. The slug is the name in lower case with underscores, and the in-game ID is `sea_` plus the slug. The headdress word is a note for the artist.

The pool header holds three colours and the regions. `*` marks an event, `~` open water and `-` mobs that only an encounter spawns. Options go after a bar: `| role=elemental from=zombie,skeleton weight=1`. The default weight is 4.

| Trait | Effect |
|---|---|
| `scout` | Sees players from 36 blocks |
| `swift`, `bulky`, `sturdy` | Faster and lighter, slower and tougher, resists knockback |
| `slow`, `root` | Slowness, or a one-second stop |
| `mark`, `hush`, `dust` | Glowing, darkness, blindness |
| `frost`, `ember`, `spore`, `drain` | Chill, fire, poison, weakness |
| `gust` | Pushes away |
| `gentle`, `calm`, `fortune` | Harmless. Fortune also gives Luck to sailors |

A sea creature also needs a health and damage pair in `SEA` in `tools/build_pack.py`, and a row in `SeaLife.java` for its mood, size, speed, depth and loot.

### 2. Draw it

Add a function to one of the `art/mobs_*.py` files. The name must match the roster. This is the whole Peat Cutter.

```python
@mob('Peat Cutter', arm_r=28)
def _(m):
    zombie(m, M('#7c8a52', accent=PEAT, density=.16), M('#6a5a3a', 'cloth'), M('#453a28', 'cloth'), shoe=PEAT, sleeve=7, glow='#d8f08a', pupil='#f4ffc8')
    hood(m, M('#5a6138', 'cloth'), 8, peak=True); mantle(m, M('#5a6138', 'cloth'), 5)
    boots(m, PEAT, 5)
    for i, (x, y, z) in enumerate(((0, 13, 4.2), (.6, 16, 4.5), (-.4, 19, 4.1))):
        block(m, 'body', (x, y, z), (8, 3, 4), PEAT, name='turf')
        if i == 2:
            tuft(m, 'body', (x, 22, z), REED, 8, 5, 10)
    straps(m, ROPE, cross=True)
    # Slane: the long cutting spade.
    block(m, 'arm_r', (6, 12, -3), (1, 1, 14), OAK, name='shaft', edge=0); block(m, 'arm_r', (6, 11.5, -11.5), (3, 1, 5), DARKIRON, name='blade', edge=0)
```

`kit.py` has the shared materials and `paint.py` the textures they use, such as `cloth`, `bark` or `metal`. `rigs.py` and `creatures.py` have the bodies. `parts.py` has hats, hoods, tools, plants and growths. `block` adds a single cube to a bone. Keywords in `@mob(...)` change the animation. Here `arm_r=28` lowers the arm that carries the spade. Others are `lean`, `cycle`, `blade` and `leap`. They are read in `finish()`.

### 3. Look at it

```sh
cd art
$ART_PYTHON sheet.py out.png peat_cutter --turn
$ART_PYTHON sheet.py out.png peat_cutter --pose idle:0,walk:.25,attack:.2,attack:.35,death:.9
$ART_PYTHON sheet.py out.png mobs_a
```

Check the turnaround, then every clip, then the whole file side by side. A mob that looks fine alone can be a twin of its neighbour. Expect three or four rounds.

### 4. Check it

Update the mob counts in `tools/test_content.py`, `RosterTest.java` and `ShowcaseTest.java`, then run the following commands from the repository root.

```sh
$ART_PYTHON art/build.py
cp build/sea/BESTIARY.md .
sh gradlew build
```

The tests check the required clips, loop ends, clip lengths, opaque textures, texture bounds, distinct textures and spider eyes. Run the strict parser from the README too. BetterModel accepts less than Blockbench does.

### 5. Play with it

Install it on a test server and use the real client. A render does not show timing, size or sound.

- `/ucm test sea_peat_cutter` to walk around it. Then `/ucm test act attack` and each other clip.
- `/ucm test live` to fight it. Watch the feet while it walks, the wind-up before it hits and the fall when it dies.
- Look for parts of the vanilla mob, flickering surfaces and a head that turns the wrong way.
- See it at dawn, at night and in rain, among the mobs it will spawn with.

### 6. Ship it

The plugin, `sea.yml`, the models and the client pack go out together. A model change always means a new pack file name and a new SHA-1, or players keep the old pack and see broken mobs.

## Common mistakes

| Symptom | Cause |
|---|---|
| Two bodies on one mob | `Model` is missing from the YAML. It must be present and empty: `Model: ''`. The generator does this. |
| Statue left after a kill | A clip is missing from the list in `Bodies.death`. |
| Feet slide | The walk was drawn for another speed, or a mob on a ship is not reported through `carried`. |
| Face is one flat colour | The eye and face letters in the face drawing use the same colour. |
| Hook or chain sinks into the ground | The part is longer than the arm's height in the `attack` or `shoot` pose. Check poses, not only idle. |
| Mob looks fine, players see a zombie | The client pack is old or `model-pack.url` is not set. |
