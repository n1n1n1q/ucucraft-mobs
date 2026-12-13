package net.ucucraft.mobs.pirate;

import net.ucucraft.mobs.pirate.BlockPlan.Cell;
import org.junit.jupiter.api.Test;

import java.io.IOException;
import java.io.StringReader;
import java.util.List;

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
}
