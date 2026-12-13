package net.ucucraft.mobs.variant;

import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class RosterTest {
    private final Roster roster = new Roster(getClass().getResourceAsStream("/roster.tsv"));

    @Test void calendar() {
        long third = 24L * 24000;
        assertTrue(Roster.bloodMoon(third + 13000, 3));
        assertTrue(Roster.bloodMoon(third + 22999, 3));
        assertFalse(Roster.bloodMoon(third + 23000, 3));
        assertFalse(Roster.bloodMoon(third + 12999, 3));
        assertFalse(Roster.bloodMoon(8L * 24000 + 17000, 3));
        assertFalse(Roster.bloodMoon(third + 17000, 0));
    }

    @Test void locationAndFallback() {
        roster.biome("plains", "heartland");
        assertEquals("glacier", roster.regional("glacier", "minecraft:plains", "CREEPER").getFirst().pool());
        assertEquals("heartland", roster.regional(null, "minecraft:plains", "CREEPER").getFirst().pool());
        assertTrue(roster.regional(null, "minecraft:plains", "DROWNED").isEmpty());
        assertFalse(roster.eligible("VILLAGER"));
    }

    @Test void concurrentAndGlobalEvents() {
        assertEquals("sandstorm", roster.event(List.of("solar_eclipse","sandstorm"), true, "HUSK").getFirst().pool());
        assertEquals("blood_moon", roster.event(List.of(), true, "DROWNED").getFirst().pool());
        assertEquals("volcanic_eruption", roster.event(List.of("global_volcanic_eruption"), false, "ZOMBIE").getFirst().pool());
        assertTrue(roster.event(List.of(), false, "ZOMBIE").isEmpty());
        for (String type : List.of("ZOMBIE","SKELETON","SPIDER","HUSK","STRAY"))
            assertFalse(roster.options("solar_eclipse",type).isEmpty());
    }

    @Test void completeness() {
        assertEquals(193, roster.byId.size());
        assertEquals(9, roster.byId.values().stream().filter(Roster.Variant::elemental).count());
        assertEquals(14, roster.byId.values().stream().filter(Roster.Variant::sea).count());
        assertEquals(34, roster.byId.values().stream().filter(v -> v.species().equals("CREEPER")).count());
        for (String pool : List.of("blood_moon","sandstorm","solar_eclipse"))
            assertEquals(16, roster.byId.values().stream().filter(v -> v.pool().equals(pool) && !v.elemental()).count());
        for (String key : List.of("SkeletalMinion", "SwarmWraith", "InfernalArcher", "VoidStalker"))
            assertTrue(roster.byId.containsKey(key));
        assertEquals(193, roster.byId.values().stream().map(Roster.Variant::slug).distinct().count());
    }

    @Test void elementalsReplaceLocalSpawns() {
        roster.biome("desert", "dunesea");
        assertTrue(roster.regional(null, "minecraft:desert", "HUSK").stream().anyMatch(v -> v.slug().equals("dune_zephyr")));
        assertTrue(roster.options("sandstorm", "SKELETON").stream().anyMatch(v -> v.slug().equals("simoom")));
        assertFalse(roster.options("dunesea", "CREEPER").stream().anyMatch(Roster.Variant::elemental));
    }

    @Test void weightsDecideRarity() {
        var storm = roster.waters(List.of("storm"));
        var random = new Random(7);
        int serpents = 0;
        for (int i = 0; i < 6000; i++) if (Roster.pick(storm, random).slug().equals("tidecoil_serpent")) serpents++;
        assertEquals(1000, serpents, 120);
    }

    @Test void everySeaCreatureKnowsHowToMove() {
        for (var v : roster.byId.values()) if (v.sea()) assertTrue(SeaLife.of(v.slug()).speed > 0);
        // The macaw only comes with a pirate ship.
        assertEquals(SeaLife.values().length - 1, roster.waters(List.of("open", "warm", "cold", "deep", "storm")).size());
        assertTrue(roster.waters(List.of("open", "cold")).stream().noneMatch(v -> v.slug().equals("isleback_turtle")));
        // Vanilla spawns never turn into sea life.
        assertFalse(roster.eligible("DOLPHIN"));
    }
}
