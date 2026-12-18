package net.ucucraft.mobs.pirate;

import org.bukkit.Location;
import org.bukkit.entity.LivingEntity;

/** What the raid needs from the rest of the plugin: themed bodies and their clips. */
public interface Stage {
    /** Spawn a mob by roster slug with its model, or null. */
    LivingEntity enlist(String slug, Location at);
    void play(LivingEntity mob, String clip);
    /** Keep a clip running until told otherwise. */
    void hold(LivingEntity mob, String clip, boolean on);
    /** Tell the animator that a ship moved this mob, so it does not walk on the spot. */
    void carried(LivingEntity mob, double dx, double dz);
}
