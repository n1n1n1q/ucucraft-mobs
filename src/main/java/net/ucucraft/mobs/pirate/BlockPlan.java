package net.ucucraft.mobs.pirate;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.Reader;
import java.util.*;

/** The drawing looks down from above, bow first. Positive yaw takes the bow from south to west. */
record BlockPlan(Map<Cell, String> cells, Fitting wheel, Fitting chest) {
    record Cell(int x, int y, int z) {
        Cell turn(int quarters) {
            return switch (Math.floorMod(quarters, 4)) {
                case 1 -> new Cell(-z, y, x);
                case 2 -> new Cell(-x, y, -z);
                case 3 -> new Cell(z, y, -x);
                default -> this;
            };
        }
    }

    record Fitting(Cell cell, String face) {
        private static final List<String> FACES = List.of("south", "west", "north", "east");

        Fitting {
            if (!FACES.contains(face)) throw new IllegalArgumentException("expected cardinal facing");
        }

        Fitting turn(int quarters) {
            return new Fitting(cell.turn(quarters), FACES.get(Math.floorMod(FACES.indexOf(face) + quarters, 4)));
        }
    }

    private static final Set<String> STOCK = Set.of("air", "barrel", "lantern", "soul_lantern", "ladder", "glass", "glass_pane", "cauldron",
            "blackstone", "polished_blackstone", "deepslate", "polished_deepslate", "cobblestone", "stone", "black_concrete",
            "black_terracotta", "brown_terracotta", "iron_bars", "hay_block", "bookshelf", "crafting_table");
    private static final List<String> TIMBER = List.of("_planks", "_log", "_wood", "_slab", "_stairs", "_fence", "_fence_gate", "_trapdoor",
            "_wool", "_carpet", "_wall", "_stained_glass", "_stained_glass_pane");

    /** Cheap shipyard goods only, so nobody captures ships for the metal. Names, so that a test can check every drawing. */
    static boolean timber(String block) {
        return STOCK.contains(block) || !block.contains("copper") && TIMBER.stream().anyMatch(block::endsWith);
    }

    private static int number(String s) {
        int value = Integer.parseInt(s);
        if (value < -128 || value > 128) throw new IllegalArgumentException("outside drawing");
        return value;
    }

    static BlockPlan read(Reader input) throws IOException {
        int width = 0, length = 0, line = 0;
        Fitting wheel = null, chest = null;
        Map<Integer, List<String>> layers = new LinkedHashMap<>();
        Map<Character, String> keys = new HashMap<>();
        List<String> rows = null;
        try (var reader = new BufferedReader(input)) {
            for (String raw; (raw = reader.readLine()) != null;) {
                line++;
                String row = raw.strip();
                if (row.isEmpty() || row.startsWith("#")) continue;
                String[] words = row.split("\\s+");
                switch (words[0]) {
                    case "size" -> {
                        if (width != 0 || words.length != 3) throw new IOException("duplicate or bad size");
                        width = number(words[1]);
                        length = number(words[2]);
                        if (width <= 0 || length <= 0 || width % 2 == 0 || length % 2 == 0) throw new IOException("expected odd dimensions");
                    }
                    case "key" -> {
                        char key = words[1].charAt(0);
                        if (words.length != 3 || words[1].length() != 1 || ".~#".indexOf(key) >= 0 || keys.put(key, words[2]) != null)
                            throw new IOException("duplicate or bad key");
                    }
                    case "layer" -> {
                        rows = new ArrayList<>();
                        if (words.length != 2 || layers.put(number(words[1]), rows) != null) throw new IOException("duplicate or bad layer");
                    }
                    case "wheel", "chest" -> {
                        if (words.length != 5) throw new IOException("bad fitting");
                        var fitting = new Fitting(new Cell(number(words[1]), number(words[2]), number(words[3])), words[4]);
                        if (words[0].equals("wheel") && wheel == null) wheel = fitting;
                        else if (words[0].equals("chest") && chest == null) chest = fitting;
                        else throw new IOException("duplicate fitting");
                    }
                    default -> {
                        if (rows == null || rows.size() >= 127) throw new IOException("unexpected row");
                        rows.add(row);
                    }
                }
            }
        } catch (RuntimeException bad) {
            throw new IOException("bad drawing at line " + line, bad);
        }
        if (width == 0 || layers.isEmpty() || wheel == null || chest == null || wheel.cell.equals(chest.cell))
            throw new IOException("expected size, layers and distinct wheel and chest");
        Map<Cell, String> cells = new LinkedHashMap<>();
        for (var layer : layers.entrySet()) {
            if (layer.getValue().size() != length) throw new IOException("wrong row count at " + layer.getKey());
            int z = length / 2;
            for (String row : layer.getValue()) {
                if (row.length() != width) throw new IOException("wrong width at " + layer.getKey());
                for (int i = 0; i < width; i++) {
                    char key = row.charAt(i);
                    if (key == '.') continue;
                    String data = key == '~' ? "air" : keys.get(key);
                    if (data == null) throw new IOException("unknown key " + key);
                    cells.put(new Cell(i - width / 2, layer.getKey(), z), data);
                    if (cells.size() > 8192) throw new IOException("too many cells");
                }
                z--;
            }
        }
        for (var fitting : List.of(wheel, chest)) {
            Cell c = fitting.cell;
            if (Math.abs(c.x) > width / 2 || Math.abs(c.z) > length / 2 || c.y < 0)
                throw new IOException("fitting outside deck");
        }
        return new BlockPlan(Collections.unmodifiableMap(cells), wheel, chest);
    }
}
