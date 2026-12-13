package net.ucucraft.mobs.lang;

public enum Msg {

    PREFIX("prefix"),

    RELOAD_SUCCESS("command.reload.success"),
    RELOAD_FAILED("command.reload.failed"),
    NO_PERMISSION("command.no-permission"),
    TEST_CHECK("command.test-check"),
    UNKNOWN_COMMAND("command.unknown"),

    INFO_HEADER("command.info.header"),
    INFO_DIFFICULTY("command.info.difficulty"),
    INFO_TIER("command.info.tier"),
    INFO_METRIC("command.info.metric"),

    SWARM_FORCED("command.swarm.forced"),
    SWARM_NO_CLUSTER("command.swarm.no-cluster"),

    SWARM_NEARBY("event.swarm.nearby"),
    SWARM_SPAWNED("event.swarm.spawned"),
    SWARM_CLEARED("event.swarm.cleared"),

    PIRATES_SLOOP("event.pirates.sloop"),
    PIRATES_BRIG("event.pirates.brig"),
    PIRATES_COFFER("event.pirates.coffer"),
    PIRATES_BAR("event.pirates.bar"),
    PIRATES_BAR_PLUNDER("event.pirates.bar-plunder"),
    PIRATES_SIGHTED("event.pirates.sighted"),
    PIRATES_BOARDING("event.pirates.boarding"),
    PIRATES_SNAPPED("event.pirates.snapped"),
    PIRATES_TAUNT("event.pirates.taunt"),
    PIRATES_BEATEN("event.pirates.beaten"),
    PIRATES_SUNK("event.pirates.sunk"),
    PIRATES_GONE("event.pirates.gone"),
    PIRATES_LOCKED("event.pirates.locked"),
    PIRATES_NEED_SHIP("event.pirates.need-ship"),
    PIRATES_NO_ROOM("event.pirates.no-room"),
    PIRATES_OFF("event.pirates.off");

    private final String path;

    Msg(String path) {
        this.path = path;
    }

    public String path() {
        return path;
    }
}
