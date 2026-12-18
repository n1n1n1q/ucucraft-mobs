# UCUCraft Mobs agent guide

Start with `src/main/resources/variants.yml` for habitats and drops, and `config.yml` for scaling and swarms. Match reward tags against Skills and gear IDs against Items. Countries supplies the era component of encounter difficulty.

[Regional variants and field guide](REGIONAL_VARIANTS.md) · [Plugin conventions](https://github.com/ucucraft/ucucraft-map/blob/main/CONVENTIONS.md) · [Workspace map](https://github.com/ucucraft/ucucraft-map/blob/main/WORKSPACE_MAP.md)

Build from this checkout with Java 25 and `sh gradlew build`.

Every model drawn in `art/` (mobs, mounts, pirate ships, items, crops) is also on the [UCUCraft wiki](https://ucucraft.github.io). After pushing a model change, publish it with `gh workflow run wiki.yml -R ucucraft/ucucraft.github.io` and check that the run passes. Item facts on the wiki come from the Items, Weather and Farming configs and language files, and `art/wiki.py` reads them, so keep it in step when their keys change.

- Known bugs and what is still to test live in [TESTING.md](TESTING.md), one GitHub issue per entry. Add an entry when you find a bug or leave something untested, then run `scripts/sync_issues.py` from ucucraft/.github to open its issue.
