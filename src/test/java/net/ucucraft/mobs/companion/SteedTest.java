package net.ucucraft.mobs.companion;

import org.bukkit.entity.*;
import org.junit.jupiter.api.Test;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

class SteedTest {
    @Test void slugsRoundTrip() {
        for (Steed steed : Steed.values()) assertSame(steed, Steed.of(steed.slug()));
        assertNull(Steed.of("pig"));
        assertNull(Steed.of(""));
    }

    @Test void theArtHasItsSaddleWhereTheHiddenAnimalHoldsARider() {
        // How high these vanilla animals carry a rider, in blocks. The game multiplies it by their scale.
        var high = Map.of(Horse.class, 1.44375, Donkey.class, 1.1125, Nautilus.class, 1.1375);
        for (Steed steed : Steed.values())
            assertEquals(steed.seat * steed.drawn() / 16, high.get(steed.body) * steed.hidden, .12, steed.slug());
    }

    @Test void onlyTheBiggestCarryChests() {
        for (Steed steed : Steed.values()) assertEquals(steed.giant(), ChestedHorse.class.isAssignableFrom(steed.body), steed.slug());
    }
}
