package net.ucucraft.mobs.variant;

import java.util.List;
import java.util.SplittableRandom;

import net.ucucraft.mobs.variant.Warbands.Role;
import org.bukkit.Difficulty;
import org.bukkit.configuration.MemoryConfiguration;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class WarbandsTest {
    private final Roster roster = new Roster(getClass().getResourceAsStream("/roster.tsv"));
    private static final List<String> LANDS = List.of("heartland", "westwood", "silverbirch", "stormcrown", "blackmere",
            "glacier", "snowpine", "shiverfjord", "dunesea", "aurum", "verdhollow", "wreckers", "palehollow", "geodehaven");

    private Role role(String slug) {
        return Warbands.role(roster.byId.get("sea_" + slug));
    }

    @Test void rolesFollowWhatAMobDoes() {
        assertEquals(Role.LEADER, role("harvest_reeve"));
        assertEquals(Role.MENDER, role("hedge_witch"));
        assertEquals(Role.BRUTE, role("harvest_warden"));
        assertEquals(Role.BRUTE, role("boulder_golem"));
        assertEquals(Role.SAPPER, role("thistle_creeper"));
        assertEquals(Role.ARCHER, role("apiary_lookout"));
        assertEquals(Role.ARCHER, role("gale_sprite"));
        assertEquals(Role.FLANKER, role("orchard_skitter"));
        assertEquals(Role.FLANKER, role("amber_wasp"));
        assertEquals(Role.VANGUARD, role("peat_cutter"));
        assertNull(role("hungry_chest"), "mimics wait for players, they do not march");
        assertNull(role("snapjaw_vine"), "snappers are rooted");
    }

    @Test void everyLandHasALeader() {
        for (String land : LANDS) {
            assertTrue(roster.members(land).stream().anyMatch(v -> Warbands.role(v) == Role.LEADER), land);
            assertTrue(roster.members(land).stream().filter(v -> Warbands.role(v) != null).count() >= 6, land);
        }
        for (String land : List.of("westwood", "blackmere", "snowpine", "dunesea", "verdhollow", "palehollow"))
            assertTrue(roster.members(land).stream().anyMatch(v -> Warbands.role(v) == Role.MENDER), land);
    }

    @Test void sizeGrowsWithPlayersDifficultyAndTheWorld() {
        var c = new MemoryConfiguration();
        double solo = Warbands.size(c, 1, 0, Difficulty.NORMAL);
        assertEquals(3 * .7, solo, 1e-9);
        assertTrue(Warbands.size(c, 4, 0, Difficulty.NORMAL) > solo);
        assertTrue(Warbands.size(c, 1, 80, Difficulty.NORMAL) > solo);
        assertTrue(Warbands.size(c, 1, 0, Difficulty.HARD) > solo);
        assertTrue(Warbands.size(c, 1, 0, Difficulty.EASY) < solo);
        assertEquals(0, Warbands.size(c, 4, 80, Difficulty.PEACEFUL));
        assertEquals(30, Warbands.size(c, 20, 130, Difficulty.HARD));
    }

    @Test void bandsMixKindsAndGainRanksWithDifficulty() {
        var bands = new Warbands(null, null, null, new SplittableRandom(7));
        var land = roster.members("heartland").stream().filter(v -> Warbands.role(v) != null).toList();
        var sources = new Warbands.Sources(land, List.of(), List.of(), false);
        var c = new MemoryConfiguration();
        for (int i = 0; i < 40; i++) {
            var calm = bands.muster(sources, 3, 0, c);
            assertFalse(calm.isEmpty());
            assertTrue(calm.stream().flatMap(m -> m.members().stream()).noneMatch(m -> m.role() == Role.LEADER));

            var hard = bands.muster(sources, 16, 90, c);
            var members = hard.stream().flatMap(m -> m.members().stream()).toList();
            assertTrue(members.size() <= 30);
            assertTrue(members.stream().anyMatch(m -> m.role() == Role.LEADER && m.captain()));
            assertTrue(members.stream().map(Warbands.Member::variant).distinct().count() >= 4, "a band mixes kinds");
            assertTrue(hard.size() >= 2, "a band comes in squads");
            assertTrue(hard.stream().anyMatch(m -> m.delay() >= 25), "reinforcements at the highest difficulty");
        }
    }
}
