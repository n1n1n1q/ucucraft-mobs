package net.ucucraft.mobs.pirate;

import anon.def9a2a4.blockships.BlockShipsPlugin;
import anon.def9a2a4.blockships.CountryShipAccess;
import anon.def9a2a4.blockships.customships.*;
import anon.def9a2a4.blockships.integration.WorldGuardHook;
import anon.def9a2a4.corelib.BuildProbe;
import net.ucucraft.mobs.lang.Msg;
import org.bukkit.*;
import org.bukkit.block.Block;
import org.bukkit.block.BlockFace;
import org.bukkit.block.Chest;
import org.bukkit.block.Skull;
import org.bukkit.block.data.BlockData;
import org.bukkit.block.data.Rotatable;
import org.bukkit.block.structure.StructureRotation;
import org.bukkit.entity.Entity;
import org.bukkit.entity.Item;
import org.bukkit.entity.Player;
import org.bukkit.inventory.ItemStack;
import org.bukkit.inventory.meta.SkullMeta;
import org.bukkit.util.BoundingBox;

import java.util.*;

/** One synchronous handoff. Keep the pirate inventory authoritative until BlockShips accepts the whole hull. */
final class Capture {
    private static final BlockFace[] SIDES = {BlockFace.UP, BlockFace.DOWN, BlockFace.NORTH, BlockFace.SOUTH, BlockFace.EAST, BlockFace.WEST};
    private final Map<Block, BlockData> blocks = new LinkedHashMap<>();
    private final Map<Block, BlockData> original = new LinkedHashMap<>();
    private final Map<Entity, Location> moved = new LinkedHashMap<>();
    private final Raid raid;
    private final Player player;
    private final World world;
    private final int turn, x, y, z;
    private final Block wheel, chest;
    private final BlockFace facing;

    Capture(Raid raid, Player player, BlockPlan plan) {
        this.raid = raid;
        this.player = player;
        Vessel ship = raid.ship;
        world = ship.world;
        x = Location.locToBlock(ship.x);
        y = world.getSeaLevel();
        z = Location.locToBlock(ship.z);
        turn = Math.floorMod(Math.round(ship.yaw / 90), 4);
        var rotation = switch (turn) {
            case 1 -> StructureRotation.CLOCKWISE_90;
            case 2 -> StructureRotation.CLOCKWISE_180;
            case 3 -> StructureRotation.COUNTERCLOCKWISE_90;
            default -> StructureRotation.NONE;
        };
        var palette = new HashMap<String, BlockData>();
        plan.cells().forEach((cell, raw) -> blocks.put(block(cell), palette.computeIfAbsent(raw, key -> {
            BlockData data = Bukkit.createBlockData(key.startsWith("minecraft:") ? key : "minecraft:" + key);
            if (!timber(data.getMaterial())) throw new IllegalArgumentException("unsafe hull material " + key);
            data.rotate(rotation);
            return data;
        })));
        wheel = block(plan.wheel().cell());
        chest = block(plan.chest().cell());
        facing = BlockFace.valueOf(plan.wheel().turn(turn).face().toUpperCase(Locale.ROOT));
        Rotatable head = (Rotatable) Material.PLAYER_HEAD.createBlockData();
        head.setRotation(facing);
        blocks.put(wheel, head);
        blocks.put(chest, Bukkit.createBlockData("minecraft:chest[facing=" + plan.chest().turn(turn).face() + "]"));
    }

    private Block block(BlockPlan.Cell cell) {
        var c = cell.turn(turn);
        return world.getBlockAt(x + c.x(), y + c.y(), z + c.z());
    }

    private static boolean timber(Material m) {
        return m.isAir() || Tag.PLANKS.isTagged(m) || Tag.LOGS.isTagged(m) || Tag.WOOL.isTagged(m)
                || Tag.WOODEN_SLABS.isTagged(m) || Tag.WOODEN_STAIRS.isTagged(m) || Tag.WOODEN_FENCES.isTagged(m)
                || Tag.WOODEN_TRAPDOORS.isTagged(m) || Tag.WOOL_CARPETS.isTagged(m) || Tag.FENCE_GATES.isTagged(m)
                || switch (m) {
                    case BARREL, LANTERN, SOUL_LANTERN, LADDER, GLASS, GLASS_PANE, BLACKSTONE, POLISHED_BLACKSTONE,
                         DEEPSLATE, POLISHED_DEEPSLATE, COBBLESTONE, STONE, BLACK_CONCRETE, BLACK_TERRACOTTA,
                         BROWN_TERRACOTTA, IRON_BARS, HAY_BLOCK, BOOKSHELF, CRAFTING_TABLE -> true;
                    default -> false;
                };
    }

    private boolean replaceable(Block b) {
        return b.getType().isAir() || switch (b.getType()) {
            case WATER, KELP, KELP_PLANT, SEAGRASS, TALL_SEAGRASS -> true;
            default -> false;
        };
    }

    private Msg preflight() {
        var guard = WorldGuardHook.get();
        boolean guarded = guard.mightRestrictFailClosed(world);
        var border = world.getWorldBorder();
        for (Block b : blocks.keySet()) {
            if (b.getY() <= world.getMinHeight() || b.getY() >= world.getMaxHeight() - 2 || !border.isInside(b.getLocation())
                    || !world.isChunkLoaded(b.getX() >> 4, b.getZ() >> 4)) return Msg.PIRATES_BLOCKED;
            if (!replaceable(b)) return Msg.PIRATES_BLOCKED;
            // No neighbour can seed the scanner into a dock, seabed or unrelated build.
            for (BlockFace side : SIDES) {
                Block near = b.getRelative(side);
                if (!world.isChunkLoaded(near.getX() >> 4, near.getZ() >> 4) || !replaceable(near)) return Msg.PIRATES_BLOCKED;
            }
            original.put(b, b.getBlockData());
        }
        var probe = new ItemStack(Material.PLAYER_HEAD);
        for (Block b : blocks.keySet()) {
            if (guarded && guard.isBuildDenied(b.getLocation(), player, true) || !BuildProbe.mayBuild(player, b, probe))
                return Msg.PIRATES_PROTECTED;
        }
        for (var entry : original.entrySet()) {
            Block b = entry.getKey();
            if (!world.isChunkLoaded(b.getX() >> 4, b.getZ() >> 4) || !entry.getValue().equals(b.getBlockData())) return Msg.PIRATES_BLOCKED;
        }
        return null;
    }

    Msg place() {
        if (!(Bukkit.getPluginManager().getPlugin("BlockShips") instanceof BlockShipsPlugin ships)
                || !ships.isEnabled() || !ShipWheelBlockType.isRegistered()) return Msg.PIRATES_FAILED;
        if (!CountryShipAccess.allowed(player, "ship_wheel")) return Msg.PIRATES_WHEEL_LOCKED;
        boolean launch = CountryShipAccess.allowed(player, "custom");
        Msg refusal = preflight();
        if (refusal != null) return refusal;
        var manager = ships.getShipWheelManager();
        var item = ships.getDisplayShip().createShipWheelItem();
        if (!(item.getItemMeta() instanceof SkullMeta meta) || meta.getPlayerProfile() == null) return Msg.PIRATES_FAILED;
        ShipWheelData record = null;
        boolean committed = false;
        try {
            blocks.forEach((b, data) -> b.setBlockData(data, false));
            Skull skull = (Skull) wheel.getState();
            skull.setPlayerProfile(meta.getPlayerProfile());
            if (!skull.update(false, false) || !ShipWheelBlockType.hasDeclaredSkin(wheel)) return Msg.PIRATES_FAILED;
            if (manager.placeWheel(wheel.getLocation(), facing) != ShipWheelManager.PlaceResult.OK) return Msg.PIRATES_FAILED;
            record = manager.getWheelById(ShipWheelBlockType.readWheelId(wheel));
            if (record == null || !chest.getRelative(BlockFace.UP).isEmpty()) return Msg.PIRATES_FAILED;
            var scan = BlockStructureScanner.scanStructure(wheel.getLocation(), facing);
            var expected = new HashSet<>(blocks.keySet());
            expected.removeIf(Block::isEmpty);
            if (scan == null || scan.bannerTiersUnreadable() || !expected.equals(new HashSet<>(scan.orderedBlocks()))
                    || scan.model().blockCount == 0 || scan.model().totalWeight >= scan.model().blockCount *
                    ships.getConfig().getDouble("custom-ships.buoyancy.water-density", 3)) return Msg.PIRATES_STRUCTURE;
            if (!movePassengers()) return Msg.PIRATES_BLOCKED;
            raid.loot.copyTo(((Chest) chest.getState()).getBlockInventory());
            if (launch && !manager.assembleShip(player, record)) return Msg.PIRATES_FAILED;
            committed = true;
            raid.loot.transferred();
            return launch ? Msg.PIRATES_CAPTURED : Msg.PIRATES_MOORED;
        } finally {
            if (!committed) {
                if (chest.getState() instanceof Chest box) box.getBlockInventory().clear();
                if (record != null) manager.removeWheel(record);
                if (ShipWheelBlockType.readWheelId(wheel) != null) ShipWheelBlockType.notifyRemoved(wheel);
                original.forEach((b, data) -> b.setBlockData(data, false));
                moved.forEach(Entity::teleport);
            }
        }
    }

    /** A clear two-block column above a full deck block, even when snapping swings the stern away. */
    private boolean movePassengers() {
        Vessel ship = raid.ship;
        var places = new ArrayList<Location>();
        double reach = Math.hypot(ship.plan.beam, ship.plan.length) + 2;
        BoundingBox area = BoundingBox.of(new Location(world, x, y + 10, z), reach, 16, reach);
        for (Block b : blocks.keySet()) {
            area.union(b.getX(), b.getY(), b.getZ());
            if (b.getY() < y || b.getY() > y + ship.plan.deck + 2 || !b.getType().isOccluding()
                    || !b.getRelative(BlockFace.UP).isEmpty() || !b.getRelative(BlockFace.UP, 2).isEmpty()) continue;
            places.add(b.getLocation().add(.5, 1.05, .5));
        }
        if (places.isEmpty()) return false;
        for (Entity e : world.getNearbyEntities(area)) {
            if (ship.owns(e)) continue;
            boolean touching = blocks.keySet().stream().anyMatch(b -> !b.isEmpty() && e.getBoundingBox().overlaps(b.getBoundingBox()));
            if (!(e instanceof Player || e instanceof Item)) {
                if (touching && Quarry.mechanism(e) != null) return false;
                continue;
            }
            Location old = e.getLocation();
            if (!touching && !ship.holds(old.toVector())) continue;
            if (e.isInsideVehicle() || !e.getPassengers().isEmpty()) return false;
            Location safe = Collections.min(places, Comparator.comparingDouble(old::distanceSquared)).clone();
            safe.setYaw(old.getYaw());
            safe.setPitch(old.getPitch());
            moved.put(e, old);
            if (!e.teleport(safe) || e.getWorld() != world || e.getLocation().distanceSquared(safe) > .1) return false;
            e.setFallDistance(0);
        }
        return true;
    }
}
