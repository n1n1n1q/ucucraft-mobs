package net.ucucraft.mobs.variant;

import java.util.Locale;

/** How each creature moves, how large it is drawn and what it leaves behind. Distances are in blocks. */
enum SeaLife {
    MOON_JELLY(Mood.DRIFT, .9f, 3, .05, 2.5, 8, 5, 3, 6, "entity.squid.ambient", "SLIME_BALL", .5),
    STORMCAP_JELLY(Mood.DRIFT, 1.2f, 4, .06, 2, 9, 6, 2, 3, "entity.squid.ambient", "SLIME_BALL", .8),
    SAILWING_MANTA(Mood.CRUISE, 1.4f, 2.2, .24, 3, 13, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .5),
    SUNSCALE_FLYINGFISH(Mood.CRUISE, .5f, 1.2, .38, .8, 9, 3, 4, 7, "entity.fish.swim", "COD", 1),
    LANTERN_WHALE(Mood.CRUISE, 2.3f, 4.2, .2, 4.5, 24, 14, 1, 1, "entity.dolphin.ambient_water", "KELP", .5),
    FLOEBACK_WHALE(Mood.CRUISE, 2.3f, 4.2, .18, 4.5, 24, 14, 1, 1, "entity.dolphin.ambient_water", "KELP", .5),
    ISLEBACK_TURTLE(Mood.CRUISE, 2f, 2.6, .12, .9, 16, 5, 1, 1, "entity.turtle.swim", "SEAGRASS", 1),
    WRECKMAW_SHARK(Mood.HUNT, 1.15f, 1.8, .34, .9, 11, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .9),
    FROSTFIN_SHARK(Mood.HUNT, 1.15f, 1.8, .34, .9, 11, 5, 1, 2, "entity.dolphin.swim", "PRISMARINE_SHARD", .9),
    GULPER_ANGLER(Mood.HUNT, 1.3f, 2, .24, 7, 12, 12, 1, 1, "entity.guardian.ambient", "GLOW_INK_SAC", 1),
    TIDECOIL_SERPENT(Mood.STALK, 1.35f, 2.6, .34, .8, 10, 8, 1, 1, "entity.elder_guardian.ambient", "PRISMARINE_CRYSTALS", 1),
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

    boolean whale() { return this == LANTERN_WHALE || this == FLOEBACK_WHALE; }

    double speed(double scale) { return speed * Math.sqrt(scale); }

    /** Keep the spine submerged. The serpent's centre is five model units above its feet. */
    double draft(double scale) {
        return this == TIDECOIL_SERPENT ? size * scale * 9.5 / 16 : Math.max(.32, hitbox * scale * .32);
    }

    /** A breach is the only exception, and only over a clear landing in loaded water. */
    boolean safe(double belowSurface, int depth, double scale, boolean breach, boolean blocked) {
        if (mood.flies()) return true;
        if (blocked || depth < 2 || belowSurface > depth - .35) return false;
        return breach && leaps() ? belowSurface >= -7 : belowSurface >= draft(scale) - .01;
    }

    int drops(double scale, boolean rare, double roll, int base) {
        double expected = scale * lootChance;
        return (roll < expected ? base : 0) + (roll < expected - 1 ? 1 : 0) + (rare ? 1 : 0);
    }

    boolean leaps() { return this == SAILWING_MANTA || this == SUNSCALE_FLYINGFISH || whale(); }

    static SeaLife of(String slug) { return valueOf(slug.toUpperCase(Locale.ROOT)); }
}
