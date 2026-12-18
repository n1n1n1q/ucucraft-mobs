package net.ucucraft.mobs.pirate;

import org.joml.Matrix4f;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.Reader;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * A ship drawn as stretched blocks, read from {@code ships/<name>.txt}. The header of sloop.txt explains the format.
 * Nothing here touches the server, so a drawing can be checked by a unit test.
 */
final class Blueprint {
    /** One display. The matrix maps a unit cube centred on the origin to the ship's frame. */
    record Part(String block, String item, Matrix4f place, boolean glow) {}
    /** Centre x and z, bottom y. */
    record Solid(double x, double y, double z, double size) {}
    record Point(double x, double y, double z) {}

    final List<Part> parts = new ArrayList<>();
    final List<Solid> solids = new ArrayList<>();
    final List<Point> guns = new ArrayList<>();
    final Map<String, List<Point>> posts = new HashMap<>();
    Point coffer;
    /** Half the beam, half the length and the height of the main deck. */
    double beam, length, deck;

    static Blueprint read(Reader source) throws IOException {
        var plan = new Blueprint();
        try (var lines = new BufferedReader(source)) {
            int number = 0;
            for (String line; (line = lines.readLine()) != null;) {
                number++;
                line = line.strip();
                if (line.isEmpty() || line.startsWith("#")) continue;
                try {
                    plan.add(line.split("\\s+"));
                } catch (RuntimeException bad) {
                    throw new IOException("line " + number + ": " + line + " (" + bad.getMessage() + ")", bad);
                }
            }
        }
        if (!(plan.length > 0 && plan.beam > 0) || plan.coffer == null || plan.guns.isEmpty() || plan.post("helm").isEmpty())
            throw new IOException("a ship needs hull, coffer, gun and post helm lines");
        return plan;
    }

    int displays() { return parts.size() + solids.size() + 2; }

    List<Point> post(String role) { return posts.getOrDefault(role, List.of()); }

    private void add(String[] t) {
        boolean mirrored = t[0].startsWith("m");
        String kind = mirrored ? t[0].substring(1) : t[0];
        for (int side = 1; side >= (mirrored ? -1 : 1); side -= 2) {
            switch (kind) {
                case "hull" -> {
                    beam = n(t, 1);
                    length = n(t, 2);
                    deck = n(t, 3);
                }
                case "box" -> block(t, 7, side, new Matrix4f()
                        .translate(f(t, 1) * side, f(t, 2) + f(t, 5) / 2, f(t, 3)).scale(f(t, 4), f(t, 5), f(t, 6)));
                case "board" -> {
                    float dx = (f(t, 4) - f(t, 1)) * side, dy = f(t, 5) - f(t, 2), dz = f(t, 6) - f(t, 3);
                    float long_ = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
                    block(t, 9, side, new Matrix4f()
                            .translate((f(t, 1) + f(t, 4)) / 2 * side, (f(t, 2) + f(t, 5)) / 2, (f(t, 3) + f(t, 6)) / 2)
                            .rotateY((float) Math.atan2(dx, dz)).rotateX((float) -Math.asin(dy / long_))
                            .scale(f(t, 7), f(t, 8), long_));
                }
                case "tile" -> floor(t);
                case "item" -> parts.add(new Part(null, t[6], new Matrix4f().translate(f(t, 1), f(t, 2), f(t, 3))
                        .rotateY((float) Math.toRadians(n(t, 5))).scale(f(t, 4)), t.length > 7));
                case "solid" -> solids.add(new Solid(n(t, 1) * side, n(t, 2), n(t, 3), n(t, 4)));
                case "gun" -> {
                    // Every gun line arms both sides.
                    guns.add(new Point(n(t, 1), n(t, 2), n(t, 3)));
                    guns.add(new Point(-n(t, 1), n(t, 2), n(t, 3)));
                }
                case "post" -> posts.computeIfAbsent(t[1], k -> new ArrayList<>()).add(new Point(n(t, 2), n(t, 3), n(t, 4)));
                case "coffer" -> coffer = new Point(n(t, 1), n(t, 2), n(t, 3));
                default -> throw new IllegalArgumentException("unknown part " + kind);
            }
        }
    }

    private void floor(String[] t) {
        double x0 = n(t, 1), z0 = n(t, 2), x1 = n(t, 3), z1 = n(t, 4);
        int wide = (int) Math.round((x1 - x0) / n(t, 7)), far = (int) Math.round((z1 - z0) / n(t, 8));
        double w = (x1 - x0) / wide, l = (z1 - z0) / far;
        for (int i = 0; i < wide; i++) for (int j = 0; j < far; j++) {
            String block = t.length > 10 && (i + j) % 2 == 1 ? t[10] : t[9];
            parts.add(new Part(block, null, new Matrix4f().translate((float) (x0 + (i + .5) * w), f(t, 5) + f(t, 6) / 2,
                    (float) (z0 + (j + .5) * l)).scale((float) w, f(t, 6), (float) l), false));
        }
    }

    private void block(String[] t, int at, int side, Matrix4f place) {
        String block = t[at];
        if (side < 0) block = block.replace("=east", "=#").replace("=west", "=east").replace("=#", "=west");
        parts.add(new Part(block, null, place, t.length > at + 1 && t[at + 1].equals("glow")));
    }

    private static double n(String[] t, int i) { return Double.parseDouble(t[i]); }
    private static float f(String[] t, int i) { return Float.parseFloat(t[i]); }
}
