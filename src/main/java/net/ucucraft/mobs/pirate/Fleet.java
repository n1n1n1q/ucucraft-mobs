package net.ucucraft.mobs.pirate;

import org.bukkit.util.Vector;

import java.util.*;
import java.util.random.RandomGenerator;

import static net.ucucraft.mobs.pirate.Kind.*;

/** The flag sails first. Escorts keep a separate approach and take turns boarding. */
final class Fleet {
    record Line(String id, int strength, List<Kind> ships) {
        Line(String id, int strength, Kind... ships) { this(id, strength, List.of(ships)); }
    }

    static final List<Line> LINES = List.of(
            new Line("scout", 1, CUTTER), new Line("raider", 2, SLOOP),
            new Line("smuggler", 2, LUGGER), new Line("ghost", 3, WRAITH),
            new Line("wolfpack", 4, CUTTER, CUTTER, CUTTER), new Line("flag", 4, BRIG),
            new Line("run", 4, LUGGER, CUTTER), new Line("hunters", 6, XEBEC, SLOOP),
            new Line("bombardment", 6, KETCH, BRIG), new Line("drowned", 7, WRAITH, WRAITH),
            new Line("royal", 8, GALLEON), new Line("armada", 10, GALLEON, XEBEC, KETCH));

    static int strength(int aboard, double length, double health, double max, double difficulty) {
        double condition = Math.clamp(health / Math.max(1, max), 0, 1);
        double size = Math.clamp((length - 5) / 6 + (max - 60) / 160, 0, 2);
        int power = (int) Math.round((1 + Math.max(0, aboard - 1) * 1.6 + size + difficulty / 18) * (.45 + .55 * condition));
        return Math.clamp(power, 1, aboard >= 4 || difficulty >= 75 ? 10 : 7);
    }

    static Line choose(List<Line> available, int power, boolean haunted, RandomGenerator random) {
        int limit = Math.min(power >= 8 ? 10 : 7, power + random.nextInt(2));
        List<Line> choices = available.stream().filter(l -> l.strength <= limit && (haunted || !l.ships.contains(WRAITH))).toList();
        int best = choices.stream().mapToInt(Line::strength).max().orElse(0);
        var near = choices.stream().filter(l -> l.strength >= best - 2).toList();
        return near.isEmpty() ? null : near.get(random.nextInt(near.size()));
    }

    final Line line;
    final List<Raid> ships = new ArrayList<>();
    final Set<UUID> party = new HashSet<>();
    final List<Raid> sea;

    Fleet(Line line, List<Raid> sea) {
        this.line = line;
        this.sea = sea;
    }

    private double spent;
    private int charged;

    /** Share of a hull the whole fleet may take in ten seconds. A galleon has eight guns a side. */
    static final double TOLL = .25;

    /** What is left of a hit once the guns of every ship in the fleet share one purse. */
    double toll(double harm, double most, int tick) {
        double purse = most * TOLL;
        spent = Math.max(0, spent - purse * Math.max(0, tick - charged) / 200);
        charged = tick;
        double allowed = Math.clamp(purse - spent, 0, harm);
        spent += allowed;
        return allowed;
    }

    boolean mayBoard(Raid raid) {
        return ships.stream().noneMatch(r -> r != raid && (r.phase() == Raid.Phase.CLOSE || r.phase() == Raid.Phase.BOARD));
    }

    boolean broken() { return !ships.getFirst().fighting(); }

    boolean clearShot(Raid firing, Vector from, Vector to) {
        for (Raid r : ships) {
            if (r.over()) continue;
            if (r != firing && Sailing.crosses(from, to, r.ship)) return false;
            for (Hand h : r.hands) {
                if (h.state == Hand.State.LEAP || h.state == Hand.State.FIGHT && h.ground instanceof Quarry) return false;
            }
        }
        return true;
    }
}
