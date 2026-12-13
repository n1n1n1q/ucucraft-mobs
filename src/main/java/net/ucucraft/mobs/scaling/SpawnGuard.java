package net.ucucraft.mobs.scaling;

import eu.northsoft.bettermob.api.BetterMobAPI;
import net.ucucraft.mobs.mob.MobTags.Origin;
import org.bukkit.Location;
import org.bukkit.entity.LivingEntity;

/** BetterMob fires its spawn event synchronously. Scope the origin to that API call. */
public final class SpawnGuard {
    private Origin pending;
    private String expected;

    public LivingEntity spawn(BetterMobAPI engine, String id, Location where, Origin origin) {
        Origin previous = pending;
        String previousId = expected;
        pending = origin;
        expected = id;
        try {
            return engine.spawn(id, where).filter(LivingEntity::isValid).orElse(null);
        } finally {
            pending = previous;
            expected = previousId;
        }
    }

    public Origin consume(String id) {
        if (!id.equalsIgnoreCase(expected)) return null;
        Origin origin = pending;
        pending = null;
        return origin;
    }
}
