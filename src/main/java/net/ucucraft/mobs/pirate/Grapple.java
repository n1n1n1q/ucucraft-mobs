package net.ucucraft.mobs.pirate;

import org.bukkit.Bukkit;
import org.bukkit.World;
import org.bukkit.entity.BlockDisplay;
import org.bukkit.util.Vector;
import org.joml.Matrix4f;

/** A boarding line between two rails, drawn as one stretched block. */
final class Grapple {
    private final BlockDisplay line;
    private final BlockDisplay hook;

    Grapple(World world, Vector from) {
        line = spawn(world, from, "minecraft:brown_wool");
        hook = spawn(world, from, "minecraft:polished_blackstone");
    }

    private static BlockDisplay spawn(World world, Vector at, String block) {
        return world.spawn(at.toLocation(world), BlockDisplay.class, d -> {
            d.setBlock(Bukkit.createBlockData(block));
            d.setPersistent(false);
            d.setTeleportDuration(2);
            d.setInterpolationDuration(2);
            d.setTransformationMatrix(new Matrix4f().scale(0));
        });
    }

    void span(Vector from, Vector to) {
        Vector way = to.clone().subtract(from);
        float far = (float) Math.max(.1, way.length());
        var turn = new Matrix4f().rotateY((float) Math.atan2(way.getX(), way.getZ())).rotateX((float) -Math.asin(Math.clamp(way.getY() / far, -1, 1)));
        line.teleport(from.toLocation(line.getWorld()));
        line.setInterpolationDelay(0);
        line.setTransformationMatrix(new Matrix4f(turn).translate(-.05f, -.05f, 0).scale(.1f, .1f, far));
        hook.teleport(to.toLocation(line.getWorld()));
        hook.setInterpolationDelay(0);
        hook.setTransformationMatrix(new Matrix4f(turn).translate(-.2f, -.2f, -.2f).scale(.4f));
    }

    void remove() {
        line.remove();
        hook.remove();
    }
}
