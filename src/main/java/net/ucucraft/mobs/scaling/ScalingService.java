package net.ucucraft.mobs.scaling;

import net.ucucraft.mobs.difficulty.DifficultyTier;
import net.ucucraft.mobs.mob.MobTags;
import org.bukkit.attribute.Attribute;
import org.bukkit.attribute.AttributeInstance;
import org.bukkit.entity.LivingEntity;

/** Applies a difficulty tier's multipliers to a living mob's attributes. */
public final class ScalingService {

    private final MobTags tags;

    public ScalingService(MobTags tags) {
        this.tags = tags;
    }

    public void apply(LivingEntity entity, DifficultyTier tier, double difficulty) {
        tags.setDifficulty(entity, difficulty);
        scale(entity, Attribute.MAX_HEALTH, tier.healthMultiplier());
        scale(entity, Attribute.ATTACK_DAMAGE, tier.damageMultiplier());
        scale(entity, Attribute.MOVEMENT_SPEED, tier.speedMultiplier());

        AttributeInstance health = entity.getAttribute(Attribute.MAX_HEALTH);
        if (health != null) {
            entity.setHealth(health.getValue());
        }
    }

    private void scale(LivingEntity entity, Attribute attribute, double multiplier) {
        if (multiplier == 1.0) {
            return;
        }
        AttributeInstance instance = entity.getAttribute(attribute);
        if (instance != null) {
            instance.setBaseValue(instance.getBaseValue() * multiplier);
        }
    }
}
