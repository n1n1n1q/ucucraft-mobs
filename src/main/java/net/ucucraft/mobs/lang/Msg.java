package net.ucucraft.mobs.lang;

public enum Msg {

    PREFIX("prefix"),

    RELOAD_SUCCESS("command.reload.success"),
    RELOAD_FAILED("command.reload.failed"),
    NO_PERMISSION("command.no-permission"),
    UNKNOWN_COMMAND("command.unknown"),

    INFO_HEADER("command.info.header"),
    INFO_DIFFICULTY("command.info.difficulty"),
    INFO_TIER("command.info.tier"),
    INFO_METRIC("command.info.metric"),

    SWARM_FORCED("command.swarm.forced"),
    SWARM_NO_CLUSTER("command.swarm.no-cluster"),

    SWARM_NEARBY("event.swarm.nearby"),
    SWARM_SPAWNED("event.swarm.spawned"),
    SWARM_CLEARED("event.swarm.cleared");

    private final String path;

    Msg(String path) {
        this.path = path;
    }

    public String path() {
        return path;
    }
}
