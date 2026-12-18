package net.ucucraft.mobs.pirate;

import org.junit.jupiter.api.Test;

import java.io.InputStreamReader;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

class FleetTest {
    @Test void newcomersNeverRollAnArmadaAndDaylightKeepsGhostsAway() {
        var random = new Random(55);
        int weak = Fleet.strength(1, 4, 25, 50, 0);
        int strong = Fleet.strength(5, 14, 310, 310, 90);
        assertEquals(1, weak);
        assertEquals(10, strong);
        var seen = EnumSet.noneOf(Kind.class);
        for (int i = 0; i < 200; i++) {
            assertTrue(Fleet.choose(Fleet.LINES, weak, true, random).strength() <= 2);
            assertFalse(Fleet.choose(Fleet.LINES, i % 10 + 1, false, random).ships().contains(Kind.WRAITH));
            seen.addAll(Fleet.choose(Fleet.LINES, i % 10 + 1, true, random).ships());
        }
        assertEquals(EnumSet.allOf(Kind.class), seen);
        assertTrue(Fleet.strength(2, 14, 300, 300, 65) < 8);
        assertTrue(Fleet.strength(5, 14, 40, 310, 90) < strong);
    }

    @Test void aWholeFleetCannotTakeMoreThanItsShareAtOnce() {
        var fleet = new Fleet(Fleet.LINES.getFirst(), List.of());
        double taken = 0;
        for (int shot = 0; shot < 30; shot++) taken += fleet.toll(8, 100, 1000 + shot);
        assertTrue(taken <= 100 * Fleet.TOLL * 1.16, "took " + taken);
        assertEquals(8, fleet.toll(8, 100, 1400), 1e-9);
    }

    @Test void partialInstallStillOffersTheOldDrawings() {
        var available = Fleet.LINES.stream().filter(l -> EnumSet.of(Kind.SLOOP, Kind.BRIG).containsAll(l.ships())).toList();
        assertEquals("raider", Fleet.choose(available, 2, false, new Random(0)).id());
        assertNull(Fleet.choose(List.of(), 10, true, new Random(0)));
    }

    @Test void prefersRoomThenABeamAndTheRightRange() {
        double good = Sailing.score(3, 25, 0, 0);
        assertTrue(good > Sailing.score(2, 0, 0, 0));
        assertTrue(good > Sailing.score(3, 0, 0, 70));
        assertTrue(good > Sailing.score(3, 0, -12, 0));
    }

    @Test void aCrossingBowCountsEvenWhenTheCentersAreFarApart() {
        var a = new Sailing.Hull(0, 0, 3, 12, 0);
        var b = new Sailing.Hull(10, 10, 2, 11, 90);
        assertTrue(a.overlaps(b));
        assertTrue(b.overlaps(a));
        assertFalse(a.overlaps(new Sailing.Hull(7, 0, 3, 12, 0)));
        assertTrue(a.overlaps(new Sailing.Hull(7, 0, 3, 12, 45)));
    }

    @Test void sinkingBeforeVictoryCostsHalfEvenForSingletons() {
        for (int[] stacks : List.of(new int[]{1, 1, 1, 1}, new int[]{64, 21, 5, 4, 1}, new int[]{3, 6, 2, 24})) {
            int total = 0, kept = 0;
            for (int stack : stacks) {
                kept += Hoard.salvage(total, stack);
                total += stack;
                assertEquals(total / 2, kept);
            }
        }
    }

    @Test void availableDecksHaveAnExposedLidAndCountInvisibleParts() throws Exception {
        for (Kind kind : Kind.values()) {
            try (var in = getClass().getResourceAsStream("/ships/" + kind.id() + ".txt")) {
                if (in == null) continue;
                var plan = Blueprint.read(new InputStreamReader(in));
                assertEquals(plan.parts.size() + plan.solids.size() + 2, plan.displays());
                var p = plan.coffer;
                for (var s : plan.solids) {
                    if (s.y() + s.size() <= p.y() + .1 || s.y() > p.y() + 1.4) continue;
                    assertTrue(Math.max(Math.abs(s.x() - p.x()), Math.abs(s.z() - p.z())) > s.size() / 2, kind + " " + s);
                }
                System.out.println(kind + " displays " + plan.displays() + ", solids " + (plan.solids.size() + 1));
            }
        }
    }
}
