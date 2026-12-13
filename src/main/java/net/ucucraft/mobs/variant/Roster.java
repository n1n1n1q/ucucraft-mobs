package net.ucucraft.mobs.variant;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.UncheckedIOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.random.RandomGenerator;

/** Index the generated content once. Event order is independent of Weather's iteration order. */
final class Roster {
    /** Role is "-" for mobs that keep their native AI, "elemental" for throwers and "sea" for open-water life. */
    record Variant(String id, String pool, String species, String trait, String slug, String role, int weight) {
        String model() { return "sea_" + slug; }
        boolean elemental() { return role.equals("elemental"); }
        boolean sea() { return role.equals("sea"); }
    }
    private record Key(String pool, String species) {}
    private final Map<Key, List<Variant>> pools = new HashMap<>();
    private final Map<String, String> regions = new HashMap<>();
    private final Map<String, String> biomes = new HashMap<>();
    private final Map<String, List<Variant>> waters = new HashMap<>();
    final Map<String, Variant> byId = new LinkedHashMap<>();
    private final Set<String> species = new HashSet<>();
    private final Set<String> events = new LinkedHashSet<>();

    Roster(InputStream source) {
        try (var reader = new BufferedReader(new InputStreamReader(source, StandardCharsets.UTF_8))) {
            for (String line; (line = reader.readLine()) != null;) {
                String[] row = line.split("\t");
                Variant v = new Variant(row[0], row[1], row[3], row[4], row[5], row[6], Integer.parseInt(row[8]));
                if (byId.put(v.id(), v) != null) throw new IllegalArgumentException(v.id());
                if (row[2].equals("-")) continue;
                if (row[2].startsWith("~")) {
                    waters.computeIfAbsent(row[2].substring(1), k -> new ArrayList<>()).add(v);
                    continue;
                }
                // An elemental has no native counterpart, so it takes the place of the listed spawns.
                for (String replaced : row[7].split(",")) {
                    species.add(replaced);
                    pools.computeIfAbsent(new Key(v.pool(), replaced), k -> new ArrayList<>()).add(v);
                }
                if (row[2].equals("*")) events.add(v.pool());
                else for (String region : row[2].split(",")) regions.put(region, v.pool());
            }
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    void biome(String biome, String pool) {
        biomes.put("minecraft:" + biome, pool);
    }

    boolean eligible(String type) {
        return species.contains(type);
    }

    List<Variant> regional(String region, String biome, String type) {
        var pool = options(regions.get(region), type);
        return pool.isEmpty() ? options(biomes.get(biome), type) : pool;
    }

    List<Variant> options(String pool, String type) {
        return pools.getOrDefault(new Key(pool, type), List.of());
    }

    /** Sea life for any of the given waters, such as open, cold and deep. */
    List<Variant> waters(Collection<String> kinds) {
        var found = new ArrayList<Variant>();
        for (String kind : kinds) found.addAll(waters.getOrDefault(kind, List.of()));
        return found;
    }

    static Variant pick(List<Variant> options, RandomGenerator random) {
        int roll = random.nextInt(options.stream().mapToInt(Variant::weight).sum());
        for (Variant v : options) if ((roll -= v.weight()) < 0) return v;
        throw new IllegalStateException("empty weights");
    }

    List<Variant> event(Collection<String> active, boolean moon, String type) {
        for (String key : events) {
            if (active.contains(key) || (key.equals("blood_moon") && moon)
                    || (key.equals("volcanic_eruption") && active.contains("global_volcanic_eruption"))) {
                var matches = options(key, type);
                if (!matches.isEmpty()) return matches;
            }
        }
        return List.of();
    }

    static boolean bloodMoon(long fullTime, int every) {
        long time = Math.floorMod(fullTime, 24000L);
        long day = Math.floorDiv(fullTime, 24000L);
        return every > 0 && time >= 13000 && time < 23000 && Math.floorMod(day, 8L * every) == 0;
    }
}
