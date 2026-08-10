package net.ucucraft.mobs.scaling;

import net.ucucraft.mobs.mob.MobTags.Origin;

/**
 * Carries the intended {@link Origin} into the MythicMobs spawn call. MythicMobs fires its spawn
 * event synchronously from inside {@code spawnMythicMob}, so the listener reads the pending origin
 * reentrantly instead of us having to tag the entity after the fact. Main-thread only.
 */
public final class SpawnGuard {

    private Origin pending;

    public void expect(Origin origin) {
        this.pending = origin;
    }

    public Origin consume() {
        Origin origin = pending;
        pending = null;
        return origin;
    }
}
