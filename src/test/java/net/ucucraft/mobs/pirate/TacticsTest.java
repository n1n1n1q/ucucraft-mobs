package net.ucucraft.mobs.pirate;

import net.ucucraft.mobs.pirate.Tactics.Plan;
import net.ucucraft.mobs.pirate.Tactics.Sight;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class TacticsTest {
    private static Sight sight(double hull, double prey, int boarders, int defenders) {
        return new Sight(hull, 1, boarders, prey, defenders, false, 0, 0, false, 0, false, true, 0);
    }

    private static Plan plan(Kind kind, Sight s) { return Tactics.decide(kind, s); }

    @Test void aFreshDuelStartsWithGuns() {
        for (Kind kind : Kind.values()) if (kind != Kind.CUTTER && kind != Kind.WRAITH) assertEquals(Plan.DUEL, plan(kind, sight(1, 1, 4, 1)), kind.name());
        assertEquals(Plan.BOARD, plan(Kind.CUTTER, sight(1, 1, 3, 1)));
    }

    @Test void aBeatenShipIsBoardedSoonerButNotByTooFew() {
        assertEquals(Plan.BOARD, plan(Kind.SLOOP, sight(1, .3, 5, 1)));
        assertEquals(Plan.DUEL, plan(Kind.SLOOP, sight(1, .3, 1, 5)));
        assertEquals(Plan.DUEL, plan(Kind.SLOOP, sight(1, .05, 0, 1)));
    }

    @Test void onlyALowHullMakesThemLeave() {
        for (Kind kind : Kind.values()) {
            assertNotEquals(Plan.RUN, plan(kind, sight(.6, 1, 3, 4)), kind.name());
            assertEquals(kind == Kind.WRAITH, plan(kind, sight(.05, 1, 3, 4)) != Plan.RUN, kind.name());
        }
        // They stay when the other ship is about to strike first.
        assertEquals(Plan.RUN, plan(Kind.SLOOP, sight(.2, 1, 2, 4)));
        assertNotEquals(Plan.RUN, plan(Kind.SLOOP, sight(.2, .1, 2, 4)));
    }

    @Test void someCrewsFightToTheEndAndNobodyRunsFromAFasterShip() {
        assertNotEquals(Plan.RUN, plan(Kind.BRIG, new Sight(.05, 1, 4, 1, 4, false, 0, 0, false, 0, false, true, -.9)));
        assertEquals(Plan.BOARD, plan(Kind.BRIG, new Sight(.05, 1, 4, 1, 4, true, 0, 0, false, 0, false, true, 0)));
        assertEquals(Plan.DUEL, plan(Kind.BRIG, new Sight(.05, 1, 0, 1, 4, true, 0, 0, false, 0, false, true, 0)));
    }

    @Test void escortsOutliveTheirFlagshipIfTheyAreSound() {
        assertNotEquals(Plan.RUN, plan(Kind.SLOOP, new Sight(.9, 1, 4, 1, 2, false, 0, 0, false, 0, true, true, 0)));
        assertEquals(Plan.RUN, plan(Kind.SLOOP, new Sight(.4, 1, 4, 1, 2, false, 0, 0, false, 0, true, true, 0)));
    }

    @Test void theyMendOnlyOnceAndNotWhileWinning() {
        var hurt = new Sight(.42, 1, 1, 1, 4, false, 0, 0, false, 0, false, false, 0);
        assertEquals(Plan.MEND, plan(Kind.BRIG, hurt));
        assertEquals(Plan.DUEL, plan(Kind.BRIG, new Sight(.42, 1, 1, 1, 4, false, 0, 0, false, 0, false, true, 0)));
        assertNotEquals(Plan.MEND, plan(Kind.BRIG, new Sight(.42, 1, 1, .3, 4, false, 0, 0, false, 0, false, false, 0)));
    }
}
