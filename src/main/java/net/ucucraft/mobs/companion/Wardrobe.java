package net.ucucraft.mobs.companion;

import org.bukkit.Location;
import org.bukkit.entity.LivingEntity;

import java.util.List;

/** What the stables need from the rest of the plugin: models, clips and the map of regions. */
public interface Wardrobe {
    /** Put the model over a hidden animal. Calling it again changes the size. */
    boolean harness(LivingEntity animal, Steed steed, String model, double size);
    /** Model names of every coat, the ordinary one first. */
    List<String> coats(Steed steed);
    /** Hold a layer such as tack, or let it go. */
    void layer(LivingEntity animal, String clip, boolean on);
    /** Play a clip that moves the whole body. */
    void act(LivingEntity animal, String clip);
    void pose(LivingEntity animal, boolean swimming, boolean climbing);
    /** Stop everything but the death clip. */
    void fall(LivingEntity animal);
    /** The land whose mobs live here, or null. */
    String land(Location at);
    boolean below(Location at);
    /** Slug of a wild creature of ours, or null. */
    String slug(LivingEntity animal);
    /** Coat and size of a wild creature. */
    String coat(LivingEntity animal);
    double size(LivingEntity animal);
}
