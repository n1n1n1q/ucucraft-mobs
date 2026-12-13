package net.ucucraft.mobs.variant;

import org.bukkit.event.entity.CreatureSpawnEvent.SpawnReason;
import org.junit.jupiter.api.Test;

import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class FaunaTest {
    private final Roster roster = new Roster(getClass().getResourceAsStream("/roster.tsv"));

    @Test void separateRollWithTheSameAliasesAndFallback() {
        roster.biome("plains", "heartland");
        roster.biome("mushroom_fields", "mooshroom");
        assertEquals("bristle_boar", roster.fauna("mirewood", "minecraft:plains", "PIG").getFirst().slug());
        assertEquals("orchard_saddleback", roster.fauna("skerry", "minecraft:plains", "PIG").getFirst().slug());
        assertEquals("inkcap_hen", roster.fauna(null, "minecraft:mushroom_fields", "CHICKEN").getFirst().slug());
        assertTrue(roster.fauna("sunscar", "minecraft:plains", "HUSK").isEmpty());
        assertEquals(36, roster.byId.values().stream().filter(Roster.Variant::fauna).count());
        for (var v : roster.byId.values()) if (v.fauna()) {
            assertTrue(roster.animal(v.species()));
            assertFalse(roster.eligible(v.species()));
            assertTrue(roster.everyday(v.species()).isEmpty());
            assertTrue(roster.regional("westwood", "minecraft:plains", v.species()).isEmpty());
            assertEquals(1, v.small());
            assertEquals(1, v.large());
        }
    }

    @Test void onlyFreshNaturalSpawns() {
        for (var r : SpawnReason.values())
            assertEquals(Set.of("NATURAL", "CHUNK_GEN").contains(r.name()), Fauna.natural(r), r.name());
    }

    @Test void oneParentOfTheSameKind() {
        var boar = roster.byId.get("sea_bristle_boar");
        var hog = roster.byId.get("sea_woolly_hog");
        assertSame(boar, Fauna.inherit(boar, hog, "PIG", true));
        assertSame(hog, Fauna.inherit(boar, hog, "PIG", false));
        assertSame(boar, Fauna.inherit(boar, null, "PIG", false));
        assertSame(boar, Fauna.inherit(null, boar, "PIG", true));
        assertNull(Fauna.inherit(boar, hog, "COW", true));
        assertNull(Fauna.inherit(null, null, "PIG", false));
        assertNull(Fauna.inherit(roster.byId.get("sea_spotted_puffcap"), null, "MOOSHROOM", true));
    }

    @Test void sharedViewersDoNotDoubleTheBudget() {
        var counts = new HashMap<UUID, Integer>();
        var a = UUID.randomUUID();
        var b = UUID.randomUUID();
        assertFalse(Fauna.room(List.of(), counts, 16));
        assertFalse(Fauna.room(List.of(a), counts, 0));
        for (int i = 0; i < 30; i++) assertEquals(i < 16, Fauna.room(List.of(a), counts, 16));
        assertFalse(Fauna.room(List.of(b, a), counts, 16));
        assertTrue(Fauna.room(List.of(b), counts, 16));
        assertEquals(Map.of(a, 16, b, 1), counts);
    }
}
