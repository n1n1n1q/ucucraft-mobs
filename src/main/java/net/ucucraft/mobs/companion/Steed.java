package net.ucucraft.mobs.companion;

import java.util.*;

/**
 * The animals that can be ridden and how each one handles. Art in art/mobs_k.py is drawn around the same seats.
 * Speeds are in blocks per tick where they describe clips, and movement attributes otherwise.
 */
public enum Steed {
    //               hidden  health wild  ridden gallop jump step chests  walk  run   from
    VERDANT_ELEPHANT(2.095, 90, .24, .088, 1.5, 0, 1.6, 2, .085, .2, .2, Special.SWING, "verdhollow", 2,
            seats("0 50 0, 0 54 13, 0 54 25"), List.of("MELON_SLICE", "SUGAR_CANE", "BAMBOO"), "entity.ravager.ambient", 1.35f, "entity.ravager.hurt"),
    WOOLLY_MAMMOTH(2.268, 110, .23, .084, 1.5, 0, 1.6, 2, .085, .2, .2, Special.SWEEP, "glacier", 2,
            seats("0 54 0, 0 52.4 13, 0 47.6 25"), List.of("HAY_BLOCK", "WHEAT", "SWEET_BERRIES"), "entity.ravager.ambient", .75f, "entity.ravager.hurt"),
    BRISTLEBACK_WARBOAR(.97, 44, .3, .16, 1.45, 0, 1.1, 0, .08, .36, .17, Special.CHARGE, "westwood", 3,
            seats("0 24 0"), List.of("BROWN_MUSHROOM", "RED_MUSHROOM", "POTATO"), "entity.hoglin.ambient", .9f, "entity.hoglin.hurt"),
    SANDRUNNER(1.01, 24, .32, .205, 1.5, .75, 1.1, 0, .13, .5, .22, Special.KICK, "dunesea", 3,
            seats("0 25 0"), List.of("CACTUS", "WHEAT_SEEDS", "MELON_SEEDS"), "entity.parrot.imitate.ravager", .8f, "entity.parrot.hurt"),
    CRAGLEAP_RAM(1.05, 34, .28, .165, 1.4, 1.12, 1.6, 0, .08, .34, .18, Special.BUTT, "stormcrown", 3,
            seats("0 25 0"), List.of("WHEAT", "CARROT", "APPLE"), "entity.goat.ambient", .7f, "entity.goat.hurt"),
    GREAT_SALAMANDER(.72, 40, .26, .135, 1.4, .6, 1.1, 0, .065, .2, .15, Special.LASH, "", 2,
            seats("0 17 0"), List.of("COD", "SALMON", "TROPICAL_FISH"), "entity.frog.ambient", .5f, "entity.axolotl.hurt"),
    /** Swims under the plugin's own steering, because no vanilla animal carries people over water like this. */
    ISLEBACK_TURTLE(2.6, 80, 0, .17, 1.35, 0, 1, 1, .12, .3, 9, Special.NONE, "", 1,
            seats("0 18.6 -7, -5 18.6 -2.4, 5 18.6 -2.4"), List.of("SEAGRASS", "KELP", "DRIED_KELP"), "entity.turtle.swim", .6f, "entity.turtle.hurt"),
    /** Goes wherever its rider looks, under the waves and for a moment above them. */
    SAILWING_MANTA(2.2, 40, 0, .4, 1.4, 0, 1, 0, .22, .42, .46, Special.NONE, "", 1,
            seats("0 9.4 1"), List.of("COD", "SALMON", "TROPICAL_FISH", "KELP"), "entity.dolphin.ambient_water", .6f, "entity.dolphin.hurt");

    /** What the special does, the tick at which it lands, its reach, damage, shove and rest. */
    public enum Special {
        NONE(0, 0, 0, 0, 0, false),
        SWING(12, 5.5, 7, 1.5, 50, false), SWEEP(13, 5.5, 9, 1.2, 60, false),
        CHARGE(0, 2.6, 6, 1.3, 70, false), KICK(6, 3.2, 6, 1, 40, false),
        BUTT(11, 3.4, 7, 1.7, 50, false), LASH(10, 4.2, 5, 1.1, 40, true);
        final int lands, rest;
        final double reach, damage, shove;
        final boolean behind;

        Special(int lands, double reach, double damage, double shove, int rest, boolean behind) {
            this.lands = lands;
            this.reach = reach;
            this.damage = damage;
            this.shove = shove;
            this.rest = rest;
            this.behind = behind;
        }
    }

    /** Where the hips of a rider go, in sixteenths of a block. The animal looks toward negative Z. */
    public record Seat(double x, double y, double z) {
        /** Offset in blocks from the feet of an animal that faces the given way. A negative pitch lifts its nose. */
        double[] at(double yaw, double pitch, double scale) {
            double turn = Math.toRadians(yaw), sin = Math.sin(turn), cos = Math.cos(turn), unit = scale / 16, tilt = Math.toRadians(pitch);
            double high = y * Math.cos(tilt) + z * Math.sin(tilt), back = z * Math.cos(tilt) - y * Math.sin(tilt);
            return new double[]{(-cos * x + sin * back) * unit, high * unit, (-sin * x - cos * back) * unit};
        }
    }

    public final double hidden, health, wild, ridden, gallop, jump, step, walkAt, runAt, runFrom;
    final int chests, family;
    final Special special;
    final String home;
    final List<Seat> seats;
    final Set<String> food;
    final String voice, pain;
    final float pitch;

    Steed(double hidden, double health, double wild, double ridden, double gallop, double jump, double step, int chests, double walkAt, double runAt,
          double runFrom, Special special, String home, int family, List<Seat> seats, List<String> food, String voice, float pitch, String pain) {
        this.hidden = hidden;
        this.health = health;
        this.wild = wild;
        this.ridden = ridden;
        this.gallop = gallop;
        this.jump = jump;
        this.step = step;
        this.chests = chests;
        this.walkAt = walkAt;
        this.runAt = runAt;
        this.runFrom = runFrom;
        this.special = special;
        this.home = home;
        this.family = family;
        this.seats = seats;
        this.food = new LinkedHashSet<>(food);
        this.voice = voice;
        this.pitch = pitch;
        this.pain = pain;
    }

    private static List<Seat> seats(String spots) {
        return Arrays.stream(spots.split(", ")).map(spot -> Arrays.stream(spot.split(" ")).mapToDouble(Double::parseDouble).toArray())
                .map(v -> new Seat(v[0], v[1], v[2])).toList();
    }

    public String slug() { return name().toLowerCase(Locale.ROOT); }
    public boolean raft() { return this == ISLEBACK_TURTLE; }
    /** Steered by the server, with every rider on a seat of their own. */
    public boolean swims() { return raft() || this == SAILWING_MANTA; }
    /** Sea creatures are drawn at half size. */
    public double drawn() { return swims() ? 2 : 1; }
    boolean giant() { return this == VERDANT_ELEPHANT || this == WOOLLY_MAMMOTH; }

    public static Steed of(String slug) {
        for (Steed steed : values()) if (steed.slug().equals(slug)) return steed;
        return null;
    }

    /** Slots for cargo under the row of buttons. A second chest fills what is left of a double chest. */
    static int room(int chests) { return chests <= 0 ? 0 : chests == 1 ? 27 : 45; }
}
