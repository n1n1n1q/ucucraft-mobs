package net.ucucraft.mobs.pirate;

import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Mob;
import org.bukkit.util.Vector;

/** One member of a crew. Vanilla pathfinding cannot see a ship's deck, so the raid moves each of them itself. */
final class Hand {
    enum Role {
        DECKHAND("deckhand", true), BOATSWAIN("chainhook_boatswain", true), GUNNER("sooty_gunner", false),
        MARKSMAN("crowsnest_marksman", false), MONKEY("powder_monkey", true), RAT("bilge_rat", true),
        KEELHAULED("keelhauled", true), HERMIT("broadside_hermit", false), CAPTAIN("captain_blacktide", false),
        PILOT("barnacled_pilot", true), DIVER("siltmask_diver", true), KEEPER("bilge_keeper", true),
        MACAW("plunder_macaw", false);

        final String slug;
        /** Goes over the rail when the ships are lashed together. */
        final boolean boards;

        Role(String slug, boolean boards) {
            this.slug = slug;
            this.boards = boards;
        }
    }

    enum State {
        /** Rides at a fixed place on its own ship. */ POST,
        /** In the air between two decks. */ LEAP,
        /** On its feet, after someone. */ FIGHT,
        /** Swimming, or climbing back up. */ WATER
    }

    final Mob mob;
    final Role role;
    final boolean leader;
    State state = State.POST;
    /** The station on its own ship. */
    Blueprint.Point post;
    /** What it stands on now. Null in the water. */
    Platform ground;
    int cooldown = 20, special = 100, wet, stuck, air, flight;
    Vector from, last;
    /** Landing place in the target platform's frame. */
    Vector landing;
    Platform toward;
    boolean gunner;
    int cover;

    Hand(LivingEntity mob, Role role, Blueprint.Point post, boolean leader) {
        this.mob = (Mob) mob;
        this.role = role;
        this.post = post;
        this.leader = leader;
        last = mob.getLocation().toVector();
    }

    boolean alive() { return mob.isValid() && !mob.isDead(); }
}
