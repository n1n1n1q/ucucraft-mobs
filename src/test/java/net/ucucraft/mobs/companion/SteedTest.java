package net.ucucraft.mobs.companion;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class SteedTest {
    @Test void slugsRoundTrip() {
        for (Steed steed : Steed.values()) assertSame(steed, Steed.of(steed.slug()));
        assertNull(Steed.of("pig"));
        assertNull(Steed.of(""));
    }

    @Test void aSeatBehindStaysBehindWhicheverWayTheAnimalLooks() {
        var seat = new Steed.Seat(0, 16, 16);
        // Yaw 0 looks toward positive Z, so the back is at negative Z.
        assertArrayEquals(new double[]{0, 1, -1}, seat.at(0, 0, 1), 1e-9);
        // Yaw 90 looks toward negative X.
        assertArrayEquals(new double[]{1, 1, 0}, seat.at(90, 0, 1), 1e-9);
        assertArrayEquals(new double[]{0, 2, 2}, seat.at(180, 0, 2), 1e-9);
    }

    @Test void theRightHandSideIsOnTheRight() {
        // Looking along positive Z, the right hand points to negative X.
        assertArrayEquals(new double[]{-1, 0, 0}, new Steed.Seat(16, 0, 0).at(0, 0, 1), 1e-9);
    }

    @Test void aRaisedNoseTipsTheRiderBack() {
        double[] at = new Steed.Seat(0, 16, 0).at(0, -30, 1);
        assertTrue(at[2] < -.4 && at[1] > .8, "leans back");
        assertEquals(1, Math.hypot(at[1], at[2]), 1e-9);
    }

    @Test void driverSitsWhereTheHiddenHorseHoldsPlayers() {
        // A horse carries a rider's hips 1.44375 blocks up, times its scale.
        for (Steed steed : Steed.values()) if (!steed.swims())
            assertEquals(steed.seats.getFirst().y() / 16, 1.44375 * steed.hidden, .12, steed.slug());
    }

    @Test void staminaStaysInBoundsAndReturnsFasterThanItGoes() {
        double left = 1;
        int out = 0;
        while (left > 0) { left = Riding.breath(left, true, 9); out++; }
        assertEquals(180, out, 1);
        int back = 0;
        while (left < 1) { left = Riding.breath(left, false, 9); back++; }
        assertTrue(back < out && back > out / 2, out + " out, " + back + " back");
    }

    @Test void turnsTakeTheShortWay() {
        assertEquals(20, Riding.turn(350, 10), 1e-9);
        assertEquals(-20, Riding.turn(10, 350), 1e-9);
        assertEquals(-10, Riding.turn(-175, 175), 1e-9);
    }

    @Test void cargoFitsAnInventoryWithItsButtons() {
        for (Steed steed : Steed.values()) for (int chests = 0; chests <= steed.chests; chests++) {
            int size = Mount.BUTTONS + Steed.room(chests);
            assertTrue(size % 9 == 0 && size <= 54, steed + " " + size);
        }
        assertTrue(Steed.room(1) < Steed.room(2));
    }
}
