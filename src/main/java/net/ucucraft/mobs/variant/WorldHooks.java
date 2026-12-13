package net.ucucraft.mobs.variant;

import net.ucucraft.naturalresources.api.ClimateMap;
import net.ucucraft.weather.api.WeatherApi;
import org.bukkit.Bukkit;
import org.bukkit.Location;

import java.util.List;

/** Resolve optional plugins lazily and respect their world and radius checks. */
final class WorldHooks {
    static List<String> events(Location at) {
        if (!Bukkit.getPluginManager().isPluginEnabled("UcucraftWeather")) return List.of();
        var weather = Bukkit.getServicesManager().load(WeatherApi.class);
        return weather == null ? List.of() : weather.eventsAt(at);
    }

    static String region(Location at) {
        if (!Bukkit.getPluginManager().isPluginEnabled("UcucraftNaturalResources")) return null;
        var map = Bukkit.getServicesManager().load(ClimateMap.class);
        var column = map == null ? null : map.column(at.getWorld(), at.getBlockX(), at.getBlockZ());
        return column == null ? null : column.region();
    }
}
