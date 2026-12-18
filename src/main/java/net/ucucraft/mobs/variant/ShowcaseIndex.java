package net.ucucraft.mobs.variant;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

final class ShowcaseIndex {
    record Entry(String id, String label, String hash, String model) {
        boolean head() { return hash != null; }
    }
    final List<Entry> models;
    final List<Entry> heads;
    final Map<String, List<String>> assets = new LinkedHashMap<>();

    ShowcaseIndex(InputStream roster, InputStream profiles) {
        var variants = new Roster(roster).byId.values();
        for (var v : variants) assets.put(v.id(), v.models());
        models = variants.stream()
                .map(v -> new Entry(v.id(), v.pool() + " · " + v.species() + " · " + v.trait(), null, v.model())).toList();
        try (var reader = new BufferedReader(new InputStreamReader(profiles, StandardCharsets.UTF_8))) {
            heads = reader.lines().map(line -> {
                String[] fields = line.split("\t");
                if (fields.length != 2 || !fields[1].matches("[a-f0-9]{55,64}"))
                    throw new IllegalArgumentException("Invalid profile " + fields[0]);
                return new Entry(fields[0], "Player head", fields[1], null);
            }).toList();
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        }
    }

    static int select(List<Entry> entries, String token, int current) {
        if ("next".equalsIgnoreCase(token)) return (current + 1) % entries.size();
        if ("prev".equalsIgnoreCase(token)) return Math.floorMod(Math.max(current, 0) - 1, entries.size());
        for (int i = 0; i < entries.size(); i++) {
            String id = entries.get(i).id();
            if (id.equalsIgnoreCase(token) || id.replaceFirst("^sea_", "").equalsIgnoreCase(token)
                    || Integer.toString(i + 1).equals(token)) return i;
        }
        return -1;
    }
}
