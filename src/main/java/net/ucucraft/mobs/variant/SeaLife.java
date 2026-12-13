package net.ucucraft.mobs.variant;

import java.util.Locale;

/** How each creature moves, how large it is drawn and what it leaves behind. Distances are in blocks. */
enum SeaLife {
    MOON_JELLY(Mood.DRIFT, .9f, 3, .05, 2.5, 8, 5, 3, 6, "entity.squid.ambient", "SLIME_BALL", .5),
    STORMCAP_JELLY(Mood.DRIFT, 1.2f, 4, .06, 2, 9, 6, 2, 3, "entity.squid.ambient", "SLIME_BALL", .8),
    SAILWING_MANTA(Mood.CRUISE, 1.4f, 2.2, .24, 3, 13, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .5),
    SUNSCALE_FLYINGFISH(Mood.CRUISE, .5f, 1.2, .38, .8, 9, 3, 4, 7, "entity.fish.swim", "COD", 1),
    LANTERN_WHALE(Mood.CRUISE, 2.3f, 4.2, .2, 4.5, 24, 14, 1, 1, "entity.dolphin.ambient_water", null, 0),
    FLOEBACK_WHALE(Mood.CRUISE, 2.3f, 4.2, .18, 4.5, 24, 14, 1, 1, "entity.dolphin.ambient_water", null, 0),
    ISLEBACK_TURTLE(Mood.CRUISE, 2f, 2.6, .12, .9, 16, 5, 1, 1, "entity.turtle.swim", "SEAGRASS", 1),
    WRECKMAW_SHARK(Mood.HUNT, 1.15f, 1.8, .34, .9, 11, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .9),
    FROSTFIN_SHARK(Mood.HUNT, 1.15f, 1.8, .34, .9, 11, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .9),
    GULPER_ANGLER(Mood.HUNT, 1.3f, 2, .24, 7, 12, 12, 1, 1, "entity.guardian.ambient", "GLOW_INK_SAC", 1),
    TIDECOIL_SERPENT(Mood.STALK, 1.35f, 2.6, .34, -.3, 10, 8, 1, 1, "entity.elder_guardian.ambient", "PRISMARINE_CRYSTALS", 1),
    HARBOR_GULL(Mood.SOAR, .55f, .9, .34, -9, 12, 1, 3, 5, "entity.parrot.ambient", "FEATHER", .6),
    SQUALL_PETREL(Mood.SWOOP, .7f, 1.2, .46, -8, 12, 1, 2, 3, "entity.parrot.imitate.phantom", "FEATHER", 1),
    /** Comes with a pirate ship, never alone. */
    PLUNDER_MACAW(Mood.SWOOP, .8f, 1, .42, -7, 10, 1, 1, 1, "entity.parrot.ambient", "GOLD_NUGGET", 1);

    enum Mood {
        /** Barely moves and stings on touch. */ DRIFT,
        /** Keeps company at a distance and sometimes leaps. */ CRUISE,
        /** Circles ships, attacks swimmers. */ HUNT,
        /** Surfaces beside ships and strikes the deck. */ STALK,
        /** Harmless bird. */ SOAR,
        /** Bird that dives at people on deck. */ SWOOP;
        boolean hostile() { return this == HUNT || this == STALK || this == SWOOP; }
        boolean flies() { return this == SOAR || this == SWOOP; }
    }

    final Mood mood;
    final float size;
    final double hitbox, speed, depth, orbit, water, lootChance;
    final int least, most;
    /** A vanilla sound key and a Bukkit material name, kept as text so the table loads without a server. */
    final String sound, loot;

    /** A negative depth is a height above the surface. Water is the minimum depth needed to spawn. */
    SeaLife(Mood mood, float size, double hitbox, double speed, double depth, double orbit, double water,
            int least, int most, String sound, String loot, double lootChance) {
        this.mood = mood;
        this.size = size;
        this.hitbox = hitbox;
        this.speed = speed;
        this.depth = depth;
        this.orbit = orbit;
        this.water = water;
        this.least = least;
        this.most = most;
        this.sound = sound;
        this.loot = loot;
        this.lootChance = lootChance;
    }

    boolean leaps() { return this == SAILWING_MANTA || this == SUNSCALE_FLYINGFISH || this == LANTERN_WHALE || this == FLOEBACK_WHALE; }

    static SeaLife of(String slug) { return valueOf(slug.toUpperCase(Locale.ROOT)); }
}
