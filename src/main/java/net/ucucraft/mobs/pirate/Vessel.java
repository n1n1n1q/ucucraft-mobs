package net.ucucraft.mobs.pirate;

import anon.def9a2a4.corelib.CollisionConfig;
import anon.def9a2a4.corelib.CoreLibPlugin;
import anon.def9a2a4.corelib.Mechanism;
import anon.def9a2a4.corelib.MechanismRegistry;
import anon.def9a2a4.corelib.MechanismRegistry.PartSpec;
import org.bukkit.*;
import org.bukkit.block.banner.Pattern;
import org.bukkit.block.banner.PatternType;
import org.bukkit.block.data.BlockData;
import org.bukkit.entity.*;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.BannerMeta;
import org.bukkit.util.BoundingBox;
import org.bukkit.util.Vector;
import org.joml.Matrix4f;

import java.util.*;

/**
 * A pirate ship. It is built on DefCoreLib, the engine under BlockShips, so it has the same solid decks,
 * but it is not registered as a BlockShips vessel: nobody can pilot it, pack it up or find it after a restart.
 */
final class Vessel extends Platform {
    static final String TYPE = "ucucraftmobs:pirate";
    final Blueprint plan;
    final double maxHealth;
    double health, speed;
    private final ArmorStand root;
    private final Mechanism hull;
    private final List<Shulker> colliders = new ArrayList<>();
    private final Shulker coffer;
    private Interaction lid, helm;
    private List<BoundingBox> boxes = List.of();

    Vessel(Blueprint plan, Location at, float yaw, double health) {
        super(at, yaw);
        this.plan = plan;
        this.health = maxHealth = health;
        float lift = MechanismRegistry.ARMORSTAND_RIDE_OFFSET;
        var parts = new ArrayList<PartSpec>();
        var blocks = new HashMap<String, BlockData>();
        for (Blueprint.Part part : plan.parts) {
            parts.add(part.block() != null
                    ? PartSpec.block(blocks.computeIfAbsent(part.block(), b -> Bukkit.createBlockData("minecraft:" + b)), new Matrix4f(part.place()), CollisionConfig.NONE)
                    : PartSpec.display(item(part.item()), ItemDisplay.ItemDisplayTransform.FIXED, new Matrix4f(part.place()), CollisionConfig.NONE));
        }
        BlockData air = Material.AIR.createBlockData();
        var solids = new ArrayList<>(plan.solids);
        solids.add(new Blueprint.Solid(plan.coffer.x(), plan.coffer.y(), plan.coffer.z(), .9));
        for (Blueprint.Solid s : solids)
            parts.add(PartSpec.block(air, new Matrix4f().translate((float) s.x(), (float) s.y() + .5f, (float) s.z()),
                    new CollisionConfig(true, (float) s.size(), new org.joml.Vector3f())));
        parts.add(PartSpec.display(new ItemStack(Material.CHEST), ItemDisplay.ItemDisplayTransform.NONE,
                new Matrix4f().translate((float) plan.coffer.x(), (float) plan.coffer.y() + .5f, (float) plan.coffer.z()), CollisionConfig.NONE));
        root = world.spawn(new Location(world, x, y, z, 0, 0), ArmorStand.class, stand -> {
            stand.setInvisible(true);
            stand.setGravity(false);
            stand.setSilent(true);
            stand.setInvulnerable(true);
            stand.setPersistent(false);
        });
        try {
            hull = CoreLibPlugin.getInstance().getMechanismRegistry().assembleFromParts(TYPE, parts, root, lift);
        } catch (RuntimeException failed) {
            root.remove();
            throw failed;
        }
        // Nothing here is worth saving. After a crash DefCoreLib also sweeps up parts it has no record of.
        for (int i = 0; i < parts.size(); i++) {
            Display display = hull.primaryDisplay(i);
            if (display != null) {
                display.setPersistent(false);
                if (i < plan.parts.size() && plan.parts.get(i).glow()) display.setBrightness(new Display.Brightness(15, 15));
            }
            Shulker solid = hull.colliderEntity(i);
            if (solid == null) continue;
            solid.setPersistent(false);
            if (solid.getVehicle() != null) solid.getVehicle().setPersistent(false);
            colliders.add(solid);
        }
        root.getPassengers().forEach(p -> p.setPersistent(false));
        coffer = colliders.getLast();
        try {
            settle();
        } catch (RuntimeException failed) {
            destroy();
            throw failed;
        }
    }

    void unlock() {
        Blueprint.Point p = plan.post("helm").getFirst();
        var wheel = new Blueprint.Point(p.x(), p.y(), p.z() + 1.1);
        for (var part : plan.parts) {
            var m = part.place();
            if ("gold_block".equals(part.block()) && Math.abs(m.m30() - p.x()) < .6 && Math.abs(m.m32() - p.z()) < 2
                    && Math.abs(m.m31() - p.y() - 1) < .4) wheel = new Blueprint.Point(m.m30(), p.y(), m.m32());
        }
        helm = target(at(wheel), 1.85f, 1.95f);
    }

    static ItemStack item(String name) {
        if (!name.equals("jolly_roger")) return new ItemStack(Material.valueOf(name.toUpperCase(Locale.ROOT)));
        var flag = new ItemStack(Material.BLACK_BANNER);
        flag.editMeta(BannerMeta.class, meta -> meta.addPattern(new Pattern(DyeColor.WHITE, PatternType.SKULL)));
        return flag;
    }

    UUID id() { return hull.id(); }
    boolean intact() { return root.isValid(); }
    boolean isCoffer(Entity entity) { return entity.equals(lid) || coffer.equals(entity); }
    boolean isHelm(Entity entity) { return entity.equals(helm); }
    boolean owns(Entity entity) { return entity.equals(helm) || entity.equals(lid) || hull.id().equals(Quarry.mechanism(entity)); }
    @Override List<BoundingBox> boxes() { return boxes; }

    void sail(double nx, double ny, double nz, float nyaw) {
        pose(nx, ny, nz, wrap(nyaw));
        if (!moved()) return;
        // Deck standers rise with the hull before it does, so they never sink into it.
        root.teleport(new Location(world, x, y, z, 0, 0));
        settle();
    }

    void still() { pose(x, y, z, yaw); }

    private void settle() {
        hull.repositionDriven(yaw);
        boxes = hull.colliderBoxes();
        Location chest = at(plan.coffer);
        if (lid == null || !lid.isValid()) lid = target(chest, 1.45f, 1.08f);
        else lid.teleport(chest);
    }

    private Interaction target(Location at, float width, float height) {
        return world.spawn(at, Interaction.class, hit -> {
            hit.setInteractionWidth(width);
            hit.setInteractionHeight(height);
            hit.setPersistent(false);
            hit.setResponsive(true);
        });
    }

    /** A hull-shaped look at the water: every sampled column must be sea with open air above it. */
    boolean clear(double cx, double cz, double heading) {
        for (double along = -plan.length; along <= plan.length + 2; along += plan.length / 2.5)
            for (int side = -1; side <= 1; side++) {
                double[] flat = turn(side * plan.beam, along, heading);
                if (!open(world, cx + flat[0], cz + flat[1])) return false;
            }
        return true;
    }

    static boolean open(World world, double px, double pz) {
        int bx = (int) Math.floor(px), bz = (int) Math.floor(pz), sea = world.getSeaLevel();
        if (!world.isChunkLoaded(bx >> 4, bz >> 4)) return false;
        for (int deep = 1; deep <= 2; deep++)
            if (world.getFluidData(bx, sea - deep, bz).getFluidType() != Fluid.WATER) return false;
        return world.getBlockAt(bx, sea, bz).isPassable() && world.getBlockAt(bx, sea + 2, bz).isEmpty();
    }

    Location at(Blueprint.Point p) {
        Vector v = toWorld(p.x(), p.y(), p.z());
        return new Location(world, v.getX(), v.getY(), v.getZ());
    }

    void destroy() {
        if (helm != null) helm.remove();
        if (lid != null) lid.remove();
        if (hull.vehicle() != null) hull.destroy();
        root.remove();
    }
}
