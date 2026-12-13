package net.ucucraft.mobs.variant;

import org.junit.jupiter.api.Test;

import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class SeaLifeTest {
    private final Roster roster = new Roster(getClass().getResourceAsStream("/roster.tsv"));

    @Test void onlyPlannedBreachesCanLeaveWater() {
        for (var life : SeaLife.values()) {
            if (life.mood.flies()) {
                assertTrue(life.safe(-9, 0, 1, false, false));
                continue;
            }
            for (double scale : new double[]{.52, 1, 1.48}) {
                double draft = life.draft(scale);
                assertTrue(life.safe(draft, 8, scale, false, false), life.name());
                assertFalse(life.safe(draft - .1, 8, scale, false, false));
                assertFalse(life.safe(-2, 8, scale, false, false));
                assertFalse(life.safe(3, 3, scale, false, false));
                assertFalse(life.safe(draft, 1, scale, false, false));
                assertFalse(life.safe(-1, 0, scale, true, false));
                assertFalse(life.safe(-1, 10, scale, true, true));
                assertFalse(life.safe(-8, 10, scale, true, false));
                assertEquals(life.leaps(), life.safe(-1, 10, scale, true, false));
            }
        }
        assertFalse(SeaLife.TIDECOIL_SERPENT.leaps());
        assertEquals(9.5, SeaLife.TIDECOIL_SERPENT.draft(1) * 16 / 1.35, .001);
    }

    @Test void shotsCannotFinishShips() {
        assertEquals(5, ShipAttacks.damage(100, 100, .05, 3, .35, 1));
        assertEquals(3, ShipAttacks.damage(20, 20, .05, 3, .35, 1));
        assertEquals(6, ShipAttacks.damage(100, 100, .05, 3, .35, 1.2));
        assertEquals(0, ShipAttacks.damage(34, 100, .05, 3, .35, 1));
        assertEquals(1, ShipAttacks.damage(36, 100, .05, 3, .35, 1));
        assertEquals(0, ShipAttacks.damage(1, 100, 1, 100, 0, 1));
        assertEquals(0, ShipAttacks.damage(100, 100, Double.NaN, 3, .35, 1));
        double hp = 100;
        for (int i = 0; i < 200; i++) hp -= ShipAttacks.damage(hp, 100, .07, 5, .35, 1.36);
        assertEquals(35, hp, .001);
    }

    @Test void anotherAttackerMustWaitToo() {
        for (int i = 0; i < 26; i++) assertFalse(ShipAttacks.ready(i, 120, 0, 1));
        assertFalse(ShipAttacks.ready(26, 0, 0, 1));
        assertFalse(ShipAttacks.ready(26, 79, 0, 1));
        assertTrue(ShipAttacks.ready(26, 80, 1, 1));
        assertFalse(ShipAttacks.ready(26, 80, 1.1, 1));
    }

    @Test void coatsKeepOneIdAndFavourLocalWater() {
        var index = new ShowcaseIndex(getClass().getResourceAsStream("/roster.tsv"), getClass().getResourceAsStream("/head-profiles.tsv"));
        var random = new Random(6);
        for (var v : roster.byId.values()) {
            assertEquals(v.models(), index.assets.get(v.id()));
            if (!v.sea()) continue;
            var names = v.models();
            assertEquals(4, names.size());
            int rare = 0, warm = 0, cold = 0;
            for (int i = 0; i < 4096; i++) {
                var id = new UUID(random.nextLong(), random.nextLong());
                String a = v.morph(id, List.of("warm")), b = v.morph(id, List.of("cold"));
                assertTrue(names.contains(a) && names.contains(b));
                assertEquals(a, v.morph(id, List.of("warm")));
                assertEquals(b, v.morph(id, List.of("warm", "storm")));
                assertEquals(b, v.morph(id, List.of("deep")));
                if (a.equals(names.getLast())) rare++;
                if (a.equals(names.get(1))) warm++;
                if (b.equals(names.get(2))) cold++;
            }
            assertEquals(64, rare, 32);
            assertTrue(warm > 2048 && cold > 2048);
        }
    }

    @Test void rareCoatAddsOneAndJuvenilesLeaveLess() {
        for (var life : SeaLife.values()) {
            assertTrue(life.speed(.6) < life.speed(1.4));
            int small = 0, giant = 0;
            for (int i = 0; i < 100; i++) {
                double roll = i / 100.;
                small += life.drops(.6, false, roll, 1);
                giant += life.drops(1.4, false, roll, 1);
                assertEquals(life.drops(1, false, roll, 1) + 1, life.drops(1, true, roll, 1));
            }
            assertTrue(giant > small);
        }
    }
}
