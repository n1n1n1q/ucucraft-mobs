package net.ucucraft.mobs.pirate;

import org.bukkit.Location;
import org.bukkit.World;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;

import java.util.List;

/** Something that floats, turns and can be stood on. Remembers its last pose so riders can be moved with it. */
abstract class Platform {
    final World world;
    double x, y, z;
    float yaw;
    private double oldX, oldY, oldZ;
    private float oldYaw;

    Platform(Location at, float yaw) {
        world = at.getWorld();
        x = oldX = at.getX();
        y = oldY = at.getY();
        z = oldZ = at.getZ();
        this.yaw = oldYaw = yaw;
    }

    /** World boxes of everything solid, refreshed once per tick. */
    abstract List<BoundingBox> boxes();

    final void pose(double nx, double ny, double nz, float nyaw) {
        oldX = x;
        oldY = y;
        oldZ = z;
        oldYaw = yaw;
        x = nx;
        y = ny;
        z = nz;
        yaw = nyaw;
    }

    final boolean moved() { return x != oldX || y != oldY || z != oldZ || yaw != oldYaw; }
    final Vector velocity() { return new Vector(x - oldX, y - oldY, z - oldZ); }

    /** Where a point fixed to the deck has gone since the last tick. */
    final Vector carry(Vector point) {
        double[] flat = turn(point.getX() - oldX, point.getZ() - oldZ, yaw - oldYaw);
        return new Vector(x + flat[0], point.getY() + y - oldY, z + flat[1]);
    }

    final Vector toWorld(double lx, double ly, double lz) {
        double[] flat = turn(lx, lz, yaw);
        return new Vector(x + flat[0], y + ly, z + flat[1]);
    }

    final Vector toLocal(Vector point) {
        double[] flat = turn(point.getX() - x, point.getZ() - z, -yaw);
        return new Vector(flat[0], point.getY() - y, flat[1]);
    }

    /** Unit vector over the bow. */
    final Vector bow() { return heading(yaw); }

    static Vector heading(double yaw) {
        double a = Math.toRadians(yaw);
        return new Vector(-Math.sin(a), 0, Math.cos(a));
    }

    /** Rotation by a Minecraft yaw, where +z turns towards -x. */
    static double[] turn(double px, double pz, double yaw) {
        double a = Math.toRadians(yaw), cos = Math.cos(a), sin = Math.sin(a);
        return new double[]{px * cos - pz * sin, px * sin + pz * cos};
    }

    static float wrap(double degrees) {
        double d = degrees % 360;
        return (float) (d >= 180 ? d - 360 : d < -180 ? d + 360 : d);
    }

    /** Height of the surface under a column at or below the given height, or NaN when there is none. */
    final double top(double px, double pz, double below) {
        double best = Double.NaN;
        for (BoundingBox box : boxes()) {
            if (px < box.getMinX() - .15 || px > box.getMaxX() + .15 || pz < box.getMinZ() - .15 || pz > box.getMaxZ() + .15) continue;
            if (box.getMaxY() <= below && !(box.getMaxY() <= best)) best = box.getMaxY();
        }
        return best;
    }

    /** True when feet at this point rest on, or just above, the platform. */
    final boolean holds(Vector feet) {
        double top = top(feet.getX(), feet.getZ(), feet.getY() + .6);
        return feet.getY() - top < 1.6;
    }
}
