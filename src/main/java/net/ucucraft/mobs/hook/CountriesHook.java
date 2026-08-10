package net.ucucraft.mobs.hook;

import java.util.UUID;

import com.ucucraft.countries.api.CountriesAPI;
import com.ucucraft.countries.api.CountriesProvider;
import com.ucucraft.countries.api.CountryView;
import org.bukkit.Bukkit;

/**
 * The only class allowed to name {@code com.ucucraft.countries.api.*}. Every entry point is guarded
 * by a plugin-presence check and wrapped in {@code catch (Throwable)}: when the Countries jar is
 * absent, merely touching one of its types throws {@link NoClassDefFoundError} (an {@link Error}).
 */
public final class CountriesHook {

    public boolean available() {
        try {
            return Bukkit.getPluginManager().getPlugin("Countries") != null && CountriesProvider.get() != null;
        } catch (Throwable t) {
            return false;
        }
    }

    /** Era index of the player's country, or {@code -1} when unknown (no country / plugin absent). */
    public int eraIndex(UUID playerId) {
        try {
            CountriesAPI api = CountriesProvider.get();
            if (api == null) {
                return -1;
            }
            return api.getCountryOf(playerId).map(CountryView::eraIndex).orElse(-1);
        } catch (Throwable t) {
            return -1;
        }
    }
}
