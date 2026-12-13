package net.ucucraft.mobs.companion;

import org.bukkit.NamespacedKey;
import org.bukkit.Material;
import org.bukkit.entity.*;
import org.bukkit.inventory.Inventory;
import org.bukkit.inventory.InventoryHolder;
import org.bukkit.inventory.ItemStack;
import org.bukkit.persistence.PersistentDataContainer;
import org.bukkit.persistence.PersistentDataType;
import org.jetbrains.annotations.NotNull;

import java.util.*;

/**
 * One animal, wild or owned. What must outlive a restart is written to the animal itself the moment it changes:
 * it, its saddle and its cargo are saved, moved and lost together, so nothing can be doubled.
 */
final class Mount implements InventoryHolder {
    enum Mode { FOLLOW, STAY }

    /** Names of the fields stored on the animal. */
    record Keys(NamespacedKey steed, NamespacedKey coat, NamespacedKey size, NamespacedKey owner, NamespacedKey saddle,
                NamespacedKey chests, NamespacedKey cargo, NamespacedKey mode, NamespacedKey trust) {
        static Keys of(org.bukkit.plugin.Plugin plugin) {
            return new Keys(key(plugin, "steed"), key(plugin, "steed_coat"), key(plugin, "steed_size"), key(plugin, "steed_owner"), key(plugin, "steed_saddle"),
                    key(plugin, "steed_chests"), key(plugin, "steed_cargo"), key(plugin, "steed_mode"), key(plugin, "steed_trust"));
        }
        private static NamespacedKey key(org.bukkit.plugin.Plugin plugin, String name) { return new NamespacedKey(plugin, name); }
    }

    static final int BUTTONS = 9;

    final LivingEntity animal;
    final Steed steed;
    final String coat;
    final double size;
    final Keys keys;
    /** Vehicles of the extra riders. Seat 0 of a land mount is the animal itself. */
    final ItemDisplay[] seats;
    UUID owner;
    Mode mode;
    ItemStack saddle;
    int chests;
    Inventory menu;
    boolean adult;
    // Under a rider.
    double stamina = 1;
    /** Ticks until the next special, and how long a charge still lasts. */
    int rested, charging;
    boolean galloping, climbing, tired, airborne;
    /** Speed and turn of a raft. */
    double cruise, swing;
    Player driver;
    // Seen from the ground.
    org.bukkit.Location last;
    double speed;
    boolean sitting;

    Mount(LivingEntity animal, Steed steed, Keys keys) {
        this.animal = animal;
        this.steed = steed;
        this.keys = keys;
        seats = new ItemDisplay[steed.seats.size()];
        var data = data();
        coat = data.getOrDefault(keys.coat, PersistentDataType.STRING, "sea_" + steed.slug());
        size = data.getOrDefault(keys.size, PersistentDataType.DOUBLE, 1.);
        String id = data.get(keys.owner, PersistentDataType.STRING);
        owner = id == null ? null : UUID.fromString(id);
        mode = "FOLLOW".equals(data.get(keys.mode, PersistentDataType.STRING)) ? Mode.FOLLOW : Mode.STAY;
        chests = data.getOrDefault(keys.chests, PersistentDataType.INTEGER, 0);
        byte[] worn = data.get(keys.saddle, PersistentDataType.BYTE_ARRAY);
        saddle = worn == null ? null : ItemStack.deserializeBytes(worn);
        adult = !(animal instanceof Ageable age) || age.isAdult();
    }

    PersistentDataContainer data() { return animal.getPersistentDataContainer(); }
    boolean tame() { return owner != null; }
    boolean valid() { return animal.isValid() && !animal.isDead(); }
    boolean owns(Player player) { return player.getUniqueId().equals(owner); }

    void write() {
        var data = data();
        put(data, keys.owner, PersistentDataType.STRING, owner == null ? null : owner.toString());
        put(data, keys.mode, PersistentDataType.STRING, mode.name());
        put(data, keys.chests, PersistentDataType.INTEGER, chests == 0 ? null : chests);
        put(data, keys.saddle, PersistentDataType.BYTE_ARRAY, saddle == null ? null : saddle.serializeAsBytes());
    }

    private static <T> void put(PersistentDataContainer data, NamespacedKey key, PersistentDataType<T, T> type, T value) {
        if (value == null) data.remove(key);
        else data.set(key, type, value);
    }

    /** Cargo from the open menu if there is one, otherwise as it was last saved. */
    List<ItemStack> cargo() {
        var found = new ArrayList<ItemStack>();
        if (menu != null) {
            for (int i = BUTTONS; i < menu.getSize(); i++) found.add(menu.getItem(i));
        } else {
            byte[] packed = data().get(keys.cargo, PersistentDataType.BYTE_ARRAY);
            if (packed != null) found.addAll(Arrays.asList(ItemStack.deserializeItemsFromBytes(packed)));
        }
        return found;
    }

    void stow(List<ItemStack> cargo) {
        boolean empty = cargo.stream().allMatch(Mount::nothing);
        put(data(), keys.cargo, PersistentDataType.BYTE_ARRAY, empty ? null
                : ItemStack.serializeItemsAsBytes(cargo.stream().map(i -> nothing(i) ? ItemStack.empty() : i).toList()));
    }

    /** Forget the menu and hand back everything it carried. After this there is no second copy. */
    List<ItemStack> empty() {
        var load = new ArrayList<>(cargo().stream().filter(i -> !nothing(i)).map(ItemStack::clone).toList());
        if (menu != null) {
            for (int i = BUTTONS; i < menu.getSize(); i++) menu.setItem(i, null);
            for (var viewer : List.copyOf(menu.getViewers())) viewer.closeInventory();
            menu = null;
        }
        stow(List.of());
        if (saddle != null) load.add(saddle);
        if (chests > 0) load.add(new ItemStack(Material.CHEST, chests));
        saddle = null;
        chests = 0;
        write();
        return load;
    }

    static boolean nothing(ItemStack item) { return item == null || item.isEmpty(); }

    /** Seat of a player on this animal, or -1. */
    int seat(Player player) {
        var vehicle = player.getVehicle();
        if (vehicle == null) return -1;
        if (vehicle == animal) return 0;
        for (int i = 0; i < seats.length; i++) if (seats[i] == vehicle) return i;
        return -1;
    }

    List<Player> riders() {
        var found = new ArrayList<Player>();
        for (var passenger : animal.getPassengers()) if (passenger instanceof Player player) found.add(player);
        for (var seat : seats) if (seat != null) for (var passenger : seat.getPassengers()) if (passenger instanceof Player player) found.add(player);
        return found;
    }

    Player driver() {
        var vehicle = steed.swims() ? seats[0] : animal;
        return vehicle != null && vehicle.getPassengers().stream().filter(Player.class::isInstance).findFirst().orElse(null) instanceof Player player ? player : null;
    }

    @Override public @NotNull Inventory getInventory() { return menu; }
}
