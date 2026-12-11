package net.ucucraft.mobs.swarm;

import org.bukkit.entity.LivingEntity;
import io.lumine.mythic.bukkit.events.MythicMobDeathEvent;
import net.ucucraft.mobs.mob.MobTags;
import net.ucucraft.mobs.reward.RewardService;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.Listener;

/** Hands out a swarm mob's reward table to its killer when it dies. */
public final class SwarmDeathListener implements Listener {

    private final MobTags tags;
    private final RewardService rewards;

    public SwarmDeathListener(MobTags tags, RewardService rewards) {
        this.tags = tags;
        this.rewards = rewards;
    }

    @EventHandler
    public void onDeath(MythicMobDeathEvent event) {
        String table = tags.rewardTable(event.getEntity());
        if (table == null) {
            return;
        }
        Player killer = event.getEntity() instanceof LivingEntity mob ? mob.getKiller() : null;
        if (killer != null) rewards.give(table, event.getEntity().getLocation(), killer, tags.difficulty(event.getEntity()));
    }
}
