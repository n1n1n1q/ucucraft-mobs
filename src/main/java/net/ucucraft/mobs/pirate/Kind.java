package net.ucucraft.mobs.pirate;

import net.ucucraft.mobs.lang.Msg;

import java.util.List;
import java.util.Locale;

import static net.ucucraft.mobs.pirate.Hand.Role.*;

/** Shipwright's figures per tick, then the temper of her crew: how eager they are to board, and the share of her hull below which they think of leaving. */
enum Kind {
    CUTTER(55, .66, .017, 4.1, 16, 88, .95, .32, Msg.PIRATES_CUTTER, BOATSWAIN, RAT, DECKHAND, DECKHAND),
    SLOOP(90, .50, .008, 2.2, 24, 110, .45, .25, Msg.PIRATES_SLOOP, BOATSWAIN, DECKHAND, RAT, DECKHAND, MONKEY, DECKHAND),
    LUGGER(80, .45, .012, 3.2, 38, 125, .05, .45, Msg.PIRATES_LUGGER, BOATSWAIN, RAT, MONKEY, DECKHAND, RAT),
    KETCH(110, .34, .006, 1.8, 43, 165, 0, .3, Msg.PIRATES_KETCH, BOATSWAIN, MONKEY, MONKEY, DECKHAND, RAT),
    BRIG(170, .43, .007, 1.9, 28, 120, .45, .2, Msg.PIRATES_BRIG, CAPTAIN, DECKHAND, DECKHAND, BOATSWAIN, DECKHAND, MONKEY, RAT, RAT, DECKHAND),
    XEBEC(140, .59, .013, 3.1, 23, 95, .4, .25, Msg.PIRATES_XEBEC, BOATSWAIN, DECKHAND, BOATSWAIN, RAT, MONKEY, DECKHAND, DECKHAND),
    WRAITH(125, .46, .009, 2.6, 20, 125, .8, 0, Msg.PIRATES_WRAITH, PILOT, KEELHAULED, DIVER, KEEPER, KEELHAULED, DIVER, KEELHAULED),
    GALLEON(260, .31, .004, 1.35, 34, 165, .35, .14, Msg.PIRATES_GALLEON, CAPTAIN, BOATSWAIN, DECKHAND, DECKHAND, MONKEY, RAT, BOATSWAIN, DECKHAND, MONKEY, RAT, DECKHAND, DECKHAND, BOATSWAIN);

    final int hull, range, reload;
    final double speed, acceleration, turn, daring, fear;
    final Msg name;
    final Hand.Role leader;
    final List<Hand.Role> deck;

    Kind(int hull, double speed, double acceleration, double turn, int range, int reload, double daring,
         double fear, Msg name, Hand.Role leader, Hand.Role... deck) {
        this.hull = hull;
        this.speed = speed;
        this.acceleration = acceleration;
        this.turn = turn;
        this.range = range;
        this.reload = reload;
        this.daring = daring;
        this.fear = fear;
        this.name = name;
        this.leader = leader;
        this.deck = List.of(deck);
    }

    String id() { return name().toLowerCase(Locale.ROOT); }
}
