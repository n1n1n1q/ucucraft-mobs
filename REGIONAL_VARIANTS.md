# Sundered Sea spawn guide

[Full roster and model IDs](BESTIARY.md) · [Build and setup](README.md)

## Ordinary spawns

The 91 regional variants share 15 habitats across 32 map regions. The default chance is 18% per eligible natural Overworld spawn. Natural Resources selects the habitat from the authored region. If the species has no match, the actual biome selects a fallback. Mushroom fields use the two peaceful grazers. Hostile variants use normal distance despawning.

A replacement runs one tick later and needs a matching BetterMob definition and loaded BetterModel asset. A failed lookup leaves the original alone. Replacements receive a new entity ID, carry over active effects and use the new definition's equipment. Named, hurt, mounted, leashed and baby mobs are skipped. Managed encounters, spawners and unrelated custom spawns never enter the natural roll.

## Event spawns

Weather's location API gates the 75 event variants. The first active event with a matching species in roster order wins. Each eligible spawn rolls once at 65%. A failed event roll stays ordinary. Eclipse reinforcements tagged by Weather always use the eclipse pool for that roll, with Weather's buffs preserved. Both local and global eruptions use the volcanic set.

Daylight sandstorms also roll once every 30 seconds per exposed survival or adventure player. A patrol is one husk or skeleton about 26 blocks away in the same storm. The destination must already be loaded, inside the world border and at least 16 blocks from players. Eight nearby monsters within 48 blocks suppress the attempt. Set `sandstorm-patrols` to false to remove these additional attempts.

The blood moon is a spawn schedule. It leaves the sky unchanged. By default it runs from tick 13000 through 22999 on Overworld days 0, 24, 48 and so on. `blood-moon-every` counts eight-day lunar cycles. Zero turns off this fallback. An explicit `blood_moon` from Weather also activates the pool. Existing mobs keep their identity after an event ends.

The 33 specialized creepers keep their normal blast damage. Their burst clears the block damage list and adds a short effect only to visible players within four blocks. Other attack traits trigger on damaging hits, including projectiles. The four remaining models serve difficulty extras and swarms. Swarm drops use their own reward table.

## Elementals

Nine wind, ice, fire and water spirits float, keep their distance and throw their element. They replace some of the zombies and skeletons in their pool at a low weight. The Simoom belongs to sandstorms and the Dune Zephyr to the Dunesea region.

## Open water

Every 20 seconds each survival or adventure player on an ocean has a 35% chance of an encounter. Creatures arrive 26 to 38 blocks away, usually ahead of the ship, in loaded water that is deep enough. Warm, cold, deep and stormy water each add their own kinds. They circle the ship, leave when no player is near and are not saved with the world. Peaceful difficulty removes those that hunt. The gamerule for natural mob spawning also applies.

| Creature | Behavior |
|---|---|
| Harbor Gull, Squall Petrel | Circle overhead. Petrels dive at sailors in storms. |
| Lantern Whale, Floeback Whale, Isleback Turtle | Harmless. Sailors within 24 blocks get Luck. Whales sometimes breach. |
| Sailwing Manta, Sunscale Flyingfish | Leap beside the ship. |
| Moon Jelly, Stormcap Jelly | Drift and sting swimmers who touch them. |
| Wreckmaw Shark, Frostfin Shark, Gulper Angler | Hunt players who are in the water. |
| Tidecoil Serpent | Stalks ships in storms, spits and rams. |

Creatures attack players and never damage blocks or ships. Change `sea-encounters` in `config.yml` to adjust or disable them.

## Regional finds

| Habitat | Supply | Trim | Profession scroll |
|---|---|---|---|
| Heartland | Lapis lazuli | Spire | Blacksmith |
| Westwood | Gold nugget | Wild | Hunter |
| Silverbirch | Lapis lazuli | Sentry | Runesmith |
| Stormcrown | Amethyst shard | Eye | Warrior |
| Blackmere | Lapis lazuli | Wild | Thief |
| Glacier | Raw copper | Spire | Blacksmith |
| Snowpine | Lapis lazuli | Bolt | Hunter |
| Shiverfjord | Lapis lazuli | Coast | Hunter |
| Dunesea | Raw iron | Snout | Blacksmith |
| Aurum | Raw iron | Sentry | Warrior |
| Verdhollow | Amethyst shard | Wild | Hunter |
| Wreckers | Lapis lazuli | Salvager (Looting) | Thief |
| Palehollow | Gold nugget | Ward | Runesmith |
| Geodehaven | Raw iron | Shaper | Runesmith |
