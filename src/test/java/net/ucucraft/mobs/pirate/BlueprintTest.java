package net.ucucraft.mobs.pirate;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.StringReader;
import java.util.List;

import static org.junit.jupiter.api.Assertions.*;

class BlueprintTest {
    private static Blueprint read(String name) throws IOException {
        return Blueprint.read(new InputStreamReader(BlueprintTest.class.getResourceAsStream("/ships/" + name + ".txt")));
    }

    /** A surface under the point, within the margin a landing sailor is allowed. */
    private static double floor(Blueprint plan, Blueprint.Point p) {
        double best = Double.NaN;
        for (Blueprint.Solid s : plan.solids)
            if (Math.abs(s.x() - p.x()) <= s.size() / 2 && Math.abs(s.z() - p.z()) <= s.size() / 2 && s.y() + s.size() <= p.y() + .3 && !(s.y() + s.size() <= best)) best = s.y() + s.size();
        return best;
    }

    @ParameterizedTest
    @EnumSource(Kind.class)
    void everyStationHasAFloor(Kind kind) throws IOException {
        String name = kind.id();
        Blueprint plan = read(name);
        for (var posts : plan.posts.entrySet()) for (Blueprint.Point p : posts.getValue())
            assertEquals(p.y(), floor(plan, p), .3, name + " " + posts.getKey() + " " + p);
        assertEquals(plan.coffer.y(), floor(plan, plan.coffer), .3);
    }

    @ParameterizedTest
    @EnumSource(Kind.class)
    void staysLightEnoughForAServer(Kind kind) throws IOException {
        String name = kind.id();
        Blueprint plan = read(name);
        int most = switch (kind) {
            case CUTTER -> 130;
            case SLOOP, LUGGER -> 225;
            case KETCH -> 260;
            case BRIG -> 400;
            case XEBEC -> 320;
            case WRAITH -> 340;
            case GALLEON -> 620;
        };
        assertTrue(plan.solids.size() < (kind == Kind.GALLEON ? 280 : 130), name + " colliders " + plan.solids.size());
        assertTrue(plan.parts.size() <= most, name + " displays " + plan.parts.size());
        assertTrue(plan.solids.stream().allMatch(s -> s.size() <= 3), "a shulker cannot grow past 3");
        assertEquals(0, plan.guns.size() % 2);
    }

    /** A sailor is 1.95 tall. Nothing solid may stand in the space above a station. */
    @ParameterizedTest
    @EnumSource(Kind.class)
    void everyStationHasHeadroom(Kind kind) throws IOException {
        Blueprint plan = read(kind.id());
        for (var posts : plan.posts.entrySet()) for (Blueprint.Point p : posts.getValue()) for (Blueprint.Solid s : plan.solids) {
            boolean over = Math.abs(s.x() - p.x()) < s.size() / 2 + .2 && Math.abs(s.z() - p.z()) < s.size() / 2 + .2;
            assertFalse(over && s.y() < p.y() + 1.8 && s.y() + s.size() > p.y() + .35, kind + " " + posts.getKey() + " " + p + " is inside " + s);
        }
    }

    @Test void reportsTheBrokenLine() {
        var bad = assertThrows(IOException.class, () -> Blueprint.read(new StringReader("hull 1 2 3\nbox 1 2\n")));
        assertTrue(bad.getMessage().startsWith("line 2"), bad.getMessage());
    }

    @Test void yawTurnsLikeMinecraft() {
        assertEquals(List.of(-1L, 0L), List.of(Math.round(Platform.turn(0, 1, 90)[0]), Math.round(Platform.turn(0, 1, 90)[1])));
        assertEquals(-170, Platform.wrap(190), 1e-6);
    }

    @Test void cannonballsLandWhereTheyAim() {
        var from = new org.bukkit.util.Vector(0, 66, 0);
        var to = new org.bukkit.util.Vector(24, 64, 7);
        var speed = Gunnery.arc(from, to, 18);
        var at = from.clone();
        for (int i = 0; i < 18; i++) {
            at.add(speed);
            speed.setY(speed.getY() - Gunnery.GRAVITY);
        }
        assertEquals(0, at.distance(to), .01);
    }
}
