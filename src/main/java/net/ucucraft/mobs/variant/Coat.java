package net.ucucraft.mobs.variant;

import kr.toxicity.model.api.animation.AnimationIterator;
import kr.toxicity.model.api.animation.AnimationModifier;
import kr.toxicity.model.api.tracker.EntityTracker;
import kr.toxicity.model.api.tracker.ModelScaler;
import kr.toxicity.model.api.tracker.TrackerUpdateAction;
import org.bukkit.DyeColor;
import org.bukkit.attribute.Attribute;
import org.bukkit.entity.*;
import org.bukkit.inventory.EquipmentSlot;

/** Read the real animal after interactions so cancelled events and dispensers need no special cases. */
final class Coat {
    private final EntityTracker tracker;
    private float scale;
    private int flags = -1;
    private DyeColor dye;

    Coat(EntityTracker tracker, Animals animal) {
        this.tracker = tracker;
        update(animal);
    }

    void update(Animals animal) {
        var size = animal.getAttribute(Attribute.SCALE);
        float next = (float) ((size == null ? 1 : size.getValue()) * (animal.isAdult() ? 1 : .5));
        if (next != scale) tracker.scaler(ModelScaler.value(scale = next));
        int state = animal.isAdult() ? 0 : 1;
        DyeColor color = null;
        if (animal instanceof Sheep sheep) {
            if (!sheep.isSheared()) state |= 2;
            color = sheep.getColor();
        } else if (animal instanceof Pig pig && pig.hasSaddle()) state |= 2;
        else if (animal instanceof Wolf wolf) {
            if (wolf.isTamed()) state |= 2;
            if (wolf.isSitting()) state |= 4;
            if (!wolf.getEquipment().getItem(EquipmentSlot.BODY).isEmpty()) state |= 8;
            color = wolf.getCollarColor();
        } else if (animal instanceof Goat goat) {
            if (goat.hasLeftHorn()) state |= 2;
            if (goat.hasRightHorn()) state |= 4;
        }
        if (flags == state && color == dye) return;
        layer("baby", state, 1);
        if (animal instanceof Sheep) {
            part("wool", state, 2);
            tint("wool", color);
        } else if (animal instanceof Pig) layer("saddle", state, 2);
        else if (animal instanceof Wolf) {
            layer("collar", state, 2);
            layer("sit", state, 4);
            layer("armour", state, 8);
            tint("collar", color);
        } else if (animal instanceof Goat) {
            part("horn_left", state, 2);
            part("horn_right", state, 4);
        }
        flags = state;
        dye = color;
    }

    private void layer(String name, int state, int bit) {
        if (flags != -1 && ((flags ^ state) & bit) == 0) return;
        tracker.stopAnimation(name);
        if ((state & bit) != 0) tracker.animate(name, AnimationModifier.builder().start(0).end(0)
                .priority(name.equals("sit") ? 16 : 70).override(true).type(AnimationIterator.Type.LOOP).build());
    }

    private void part(String name, int state, int bit) {
        tracker.update(TrackerUpdateAction.togglePart((state & bit) != 0), b -> b.name().name().startsWith(name));
    }

    private void tint(String name, DyeColor color) {
        if (color != null) tracker.update(TrackerUpdateAction.tint(color.getColor().asRGB()), b -> b.name().name().startsWith(name));
    }
}
