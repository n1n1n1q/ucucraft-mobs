package net.ucucraft.mobs.variant;

import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.data.BlockData;
import org.bukkit.block.data.Levelled;
import org.bukkit.block.data.Waterlogged;
import org.bukkit.entity.LivingEntity;
import org.bukkit.entity.Player;

import java.util.*;

/**
 * Light carried by glowing mobs. Each viewer is sent an invisible light block where the mob stands, so the lamp
 * lights the cave around it. The world itself never changes: spawning, saving and other plugins see plain air.
 */
final class Lights {
    record Lamp(LivingEntity mob, int level) {}
    record Spot(int x, int y, int z) {
        static Spot of(Block b) { return new Spot(b.getX(), b.getY(), b.getZ()); }
        Location in(World world) { return new Location(world, x, y, z); }
    }
    /** What one player currently sees that is not really there. */
    private static final class View {
        final World world;
        final Map<Spot, BlockData> lit = new HashMap<>();
        View(World world) { this.world = world; }
    }
    private static final double RANGE = 56;
    /** Light updates cost the client, so only the nearest lamps count. */
    private static final int MOST = 16;
    private final Map<UUID, View> views = new HashMap<>();
    private int turn;

    /** Called a few times a second with every glowing mob and the players who can see models. */
    void update(Collection<Lamp> lamps, Collection<? extends Player> viewers) {
        // A server block update or a chunk resend replaces the fake block, so send them all again now and then.
        boolean again = ++turn % 25 == 0;
        var where = new HashMap<Lamp, Block>();
        for (Lamp lamp : lamps) {
            Block block = place(lamp);
            if (block != null) where.put(lamp, block);
        }
        var seen = new HashSet<UUID>();
        for (Player player : viewers) {
            seen.add(player.getUniqueId());
            View view = views.get(player.getUniqueId());
            // A new world arrives with clean chunks, so there is nothing to take back.
            if (view == null || view.world != player.getWorld()) views.put(player.getUniqueId(), view = new View(player.getWorld()));
            Location eye = player.getLocation();
            World world = view.world;
            var near = where.entrySet().stream()
                    .filter(e -> e.getValue().getWorld() == world && e.getValue().getLocation().distanceSquared(eye) < RANGE * RANGE)
                    .sorted(Comparator.comparingDouble(e -> e.getValue().getLocation().distanceSquared(eye))).limit(MOST).toList();
            var next = new HashMap<Spot, BlockData>();
            for (var e : near) next.merge(Spot.of(e.getValue()), glow(e.getValue(), e.getKey().level()), Lights::brighter);
            // New light first. The old spot goes dark in the same frame, so the cave never blinks.
            for (var e : next.entrySet()) if (again || !e.getValue().equals(view.lit.get(e.getKey())))
                player.sendBlockChange(e.getKey().in(world), e.getValue());
            for (Spot old : view.lit.keySet()) if (!next.containsKey(old)) restore(player, world, old);
            view.lit.clear();
            view.lit.putAll(next);
        }
        for (var all = views.entrySet().iterator(); all.hasNext();) {
            var e = all.next();
            if (seen.contains(e.getKey())) continue;
            clear(Bukkit.getPlayer(e.getKey()), e.getValue());
            all.remove();
        }
    }

    void stop() {
        views.forEach((id, view) -> clear(Bukkit.getPlayer(id), view));
        views.clear();
    }

    int count(Player player) {
        View view = views.get(player.getUniqueId());
        return view == null ? 0 : view.lit.size();
    }

    private static void clear(Player player, View view) {
        if (player == null || player.getWorld() != view.world) return;
        for (Spot spot : view.lit.keySet()) restore(player, view.world, spot);
    }

    private static void restore(Player player, World world, Spot spot) {
        if (world.isChunkLoaded(spot.x >> 4, spot.z >> 4))
            player.sendBlockChange(spot.in(world), world.getBlockAt(spot.x, spot.y, spot.z).getBlockData());
    }

    /** The block at chest height, or at the feet or just overhead when that one is taken. */
    private static Block place(Lamp lamp) {
        LivingEntity mob = lamp.mob();
        Location at = mob.getLocation();
        if (!at.isChunkLoaded()) return null;
        double tall = mob.getHeight();
        for (double up : new double[]{tall * .6, .1, tall + .4}) {
            Block block = at.clone().add(0, up, 0).getBlock();
            if (free(block)) return lost(block, lamp.level()) ? null : block;
        }
        return null;
    }

    /** Daylight already outshines the lamp. */
    private static boolean lost(Block block, int level) {
        return block.getLightLevel() > level && block.getLightFromBlocks() < level;
    }

    private static boolean free(Block block) {
        return switch (block.getType()) {
            case AIR, CAVE_AIR -> true;
            case WATER -> block.getBlockData() instanceof Levelled water && water.getLevel() == 0;
            default -> false;
        };
    }

    private static BlockData glow(Block block, int level) {
        var data = (Levelled) Material.LIGHT.createBlockData();
        data.setLevel(Math.clamp(level, 1, 15));
        ((Waterlogged) data).setWaterlogged(block.getType() == Material.WATER);
        return data;
    }

    private static BlockData brighter(BlockData a, BlockData b) {
        return ((Levelled) a).getLevel() >= ((Levelled) b).getLevel() ? a : b;
    }
}
