package net.ucucraft.mobs.config;

import org.bukkit.configuration.ConfigurationSection;
import org.bukkit.configuration.file.FileConfiguration;
import org.bukkit.plugin.java.JavaPlugin;

/** Loads config.yml and exposes the top-level sections each service consumes. */
public final class ConfigManager {

    private final JavaPlugin plugin;
    private FileConfiguration config;

    public ConfigManager(JavaPlugin plugin) {
        this.plugin = plugin;
    }

    public void reload() {
        plugin.saveDefaultConfig();
        plugin.reloadConfig();
        config = plugin.getConfig();
    }

    public FileConfiguration raw() {
        return config;
    }

    public ConfigurationSection section(String path) {
        ConfigurationSection section = config.getConfigurationSection(path);
        return section != null ? section : config.createSection(path);
    }

    public String language() {
        return config.getString("messages.language", "en");
    }

    public boolean prefixEnabled() {
        return config.getBoolean("messages.prefix-enabled", true);
    }
}
