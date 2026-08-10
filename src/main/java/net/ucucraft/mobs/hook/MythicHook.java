package net.ucucraft.mobs.hook;

import io.lumine.mythic.bukkit.MythicBukkit;
import io.lumine.mythic.core.mobs.ActiveMob;
import org.bukkit.Location;
import org.bukkit.entity.Entity;

/** Thin wrapper over the MythicMobs API. MythicMobs is a required dependency, so no absence guard. */
public final class MythicHook {

    public boolean isMythicMob(Entity entity) {
        return MythicBukkit.inst().getMobManager().isActiveMob(entity.getUniqueId());
    }

    /** Internal name of the MythicMob backing this entity, or {@code null} when it is not one. */
    public String internalName(Entity entity) {
        ActiveMob mob = MythicBukkit.inst().getMobManager().getActiveMob(entity.getUniqueId()).orElse(null);
        return mob != null ? mob.getMobType() : null;
    }

    /** Spawns a MythicMob and returns its Bukkit entity, or {@code null} when the type is unknown. */
    public Entity spawn(String internalName, Location location, int level) {
        try {
            return MythicBukkit.inst().getAPIHelper().spawnMythicMob(internalName, location, level);
        } catch (Throwable t) {
            return null;
        }
    }
}
