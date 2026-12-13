package net.ucucraft.mobs.pirate;

import net.ucucraft.mobs.pirate.BlockPlan.Cell;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;

import java.io.IOException;
import java.io.InputStreamReader;
import java.io.StringReader;
import java.util.ArrayDeque;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

import static org.junit.jupiter.api.Assertions.*;

class BlockPlanTest {
    private static final String HULL = """
            # Bow at the top
            key A dark_oak_planks
            key B dark_oak_stairs[facing=south,half=bottom]
            layer -1
            B..
            A~A
            AAA
            layer 0
            .A.
            AAA
            AAA
            wheel 0 1 0 south
            chest -1 1 -1 north
            size 3 3
            """;

    @Test void distinguishesWaterFromHollowAndKeepsData() throws IOException {
        var plan = BlockPlan.read(new StringReader(HULL));
        assertEquals("air", plan.cells().get(new Cell(0, -1, 0)));
        assertFalse(plan.cells().containsKey(new Cell(1, -1, 1)));
        assertEquals("dark_oak_stairs[facing=south,half=bottom]", plan.cells().get(new Cell(-1, -1, 1)));
        assertEquals(14, plan.cells().size());
    }

    @Test void turnsCellsAndFittingsTogether() throws IOException {
        var plan = BlockPlan.read(new StringReader(HULL));
        var bow = new Cell(0, -1, 2);
        var headings = List.of("south", "west", "north", "east");
        for (int i = 0; i < 4; i++) {
            double[] at = Platform.turn(0, 2, i * 90);
            assertEquals(new Cell((int) Math.round(at[0]), -1, (int) Math.round(at[1])), bow.turn(i));
            assertEquals(headings.get(i), plan.wheel().turn(i).face());
            assertEquals(headings.get((i + 2) % 4), plan.chest().turn(i).face());
            assertEquals(plan.chest(), plan.chest().turn(i).turn(-i));
        }
        assertEquals(new Cell(1, 1, -1), plan.chest().turn(1).cell());
    }

    @Test void rejectsPartialAndAmbiguousDrawings() {
        for (String bad : List.of("size 2 3", "size 3 5", "size 3 3\nlayer 0", "size 3 3\nkey A stone",
                "size 3 3\nwheel 0 1 0 south", "size 3 3\nunknown", "size x y"))
            assertThrows(IOException.class, () -> BlockPlan.read(new StringReader(HULL.replace("size 3 3", bad))), bad);
        for (String bad : List.of(HULL.replace("B..", "X.."), HULL.replace("B..", "B."),
                HULL.replace("north", "up"), HULL.replace("-1 1 -1", "0 1 0"), HULL.replace("0 1 0", "2 1 0")))
            assertThrows(IOException.class, () -> BlockPlan.read(new StringReader(bad)));
    }

    /** Every hull a player can win must be cheap timber in one piece, with the wheel behind the bow. */
    @ParameterizedTest
    @EnumSource(Kind.class)
    void everyPrizeCanBeBuilt(Kind kind) throws IOException {
        BlockPlan plan;
        try (var in = getClass().getResourceAsStream("/ships/" + kind.id() + ".blocks")) {
            plan = BlockPlan.read(new InputStreamReader(in));
        }
        var hull = new HashSet<Cell>();
        plan.cells().forEach((cell, data) -> {
            String block = data.replaceFirst("\\[.*", "");
            assertTrue(BlockPlan.timber(block), kind + " uses " + block);
            if (!block.equals("air")) hull.add(cell);
        });
        hull.add(plan.wheel().cell());
        hull.add(plan.chest().cell());
        assertTrue(hull.size() <= 1000, kind + " has " + hull.size() + " blocks, BlockShips stops at 1000");
        var seen = new HashSet<>(Set.of(plan.wheel().cell()));
        var queue = new ArrayDeque<>(seen);
        while (!queue.isEmpty()) {
            Cell c = queue.poll();
            for (int[] d : new int[][]{{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}}) {
                Cell next = new Cell(c.x() + d[0], c.y() + d[1], c.z() + d[2]);
                if (hull.contains(next) && seen.add(next)) queue.add(next);
            }
        }
        assertEquals(hull, seen, kind + " has loose blocks");
        assertEquals("south", plan.wheel().face());
        assertTrue(plan.wheel().cell().z() < 0);
        Cell wheel = plan.wheel().cell(), chest = plan.chest().cell();
        for (int up = 1; up <= 2; up++) assertFalse(hull.contains(new Cell(wheel.x(), wheel.y() + up, wheel.z())), kind + " wheel is covered");
        assertFalse(hull.contains(new Cell(chest.x(), chest.y() + 1, chest.z())), kind + " chest cannot open");
        int floor = wheel.y() - 1;
        assertTrue(hull.contains(new Cell(wheel.x(), floor, wheel.z() - 1)) || hull.contains(new Cell(wheel.x(), floor, wheel.z())), kind + " has no floor at the wheel");
    }

    @Test void refusesPreciousMetal() {
        for (String bad : List.of("gold_block", "diamond_block", "waxed_copper_trapdoor", "tnt", "command_block")) assertFalse(BlockPlan.timber(bad), bad);
    }
}
