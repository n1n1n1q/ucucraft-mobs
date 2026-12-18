package net.ucucraft.mobs.variant;

import java.util.Locale;

/**
 * Special moves. Every one is announced by a clip and a sound at least eight ticks before it lands, so a player
 * who watches can step aside. `lands` matches the art, see MOVES in tools/build_pack.py.
 */
enum Move {
    SLAM(0, 3, 14, 10, 120, "entity.player.attack.strong", .6f),
    LUNGE(1.4, 4.4, 12, 8, 90, "item.trident.riptide_1", 1.5f),
    CHARGE(4, 16, 18, 34, 170, "entity.ravager.roar", 1.3f),
    ROLL(3, 14, 14, 60, 220, "entity.armadillo.roll", .6f),
    POUNCE(2.4, 7.5, 12, 18, 110, "entity.fox.aggro", .8f),
    DIVE(2, 14, 12, 20, 90, "entity.phantom.swoop", 1.2f),
    SPIN(0, 4.5, 12, 36, 180, "entity.breeze.charge", .8f),
    SPIKES(2, 9, 16, 22, 140, "block.pointed_dripstone.land", .6f),
    QUAKE(0, 5, 18, 14, 160, "entity.iron_golem.attack", .5f),
    HURL(4.5, 16, 18, 8, 110, "block.stone.break", .5f),
    BOMB(4.5, 12, 14, 8, 150, "entity.tnt.primed", 1.2f),
    SPIT(3, 14, 10, 6, 70, "entity.llama.spit", .6f),
    WEB(3, 12, 10, 8, 140, "entity.spider.ambient", 1.6f),
    VOLLEY(3, 16, 18, 8, 120, "item.crossbow.loading_start", .7f),
    BREATH(0, 4.5, 12, 28, 140, "entity.breeze.inhale", .7f),
    HOOK(3.5, 10, 14, 12, 140, "entity.fishing_bobber.throw", .6f),
    ROAR(0, 7, 16, 14, 220, "entity.warden.tendril_clicks", .7f),
    GUARD(0, 6, 8, 50, 200, "item.armor.equip_iron", .8f),
    BURROW(3, 16, 12, 76, 180, "block.rooted_dirt.break", .6f),
    BLINK(3, 14, 10, 12, 140, "entity.enderman.teleport", .6f),
    /** Not used in a fight. See Moves.lurk. */
    HIDE(0, 0, 8, 0, 0, "entity.frog.ambient", .6f),
    RALLY(0, 24, 20, 14, 220, "event.raid.horn", 1.2f),
    MEND(0, 24, 20, 12, 200, "block.amethyst_block.resonate", .8f);

    /** Distance to the target at which it can start, in blocks. */
    final double least, most;
    /** Ticks until it lands, ticks it can last after that, and ticks before the same mob uses it again. */
    final int lands, lasts, rest;
    final String sound;
    final float pitch;

    Move(double least, double most, int lands, int lasts, int rest, String sound, float pitch) {
        this.least = least;
        this.most = most;
        this.lands = lands;
        this.lasts = lasts;
        this.rest = rest;
        this.sound = sound;
        this.pitch = pitch;
    }

    String clip() { return name().toLowerCase(Locale.ROOT); }
}
