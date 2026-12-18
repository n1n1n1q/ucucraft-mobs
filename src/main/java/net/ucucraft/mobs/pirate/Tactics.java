package net.ucucraft.mobs.pirate;

/** What a captain makes of the fight. The same thinking serves every ship, and her kind only sets the temper. */
final class Tactics {
    enum Plan { DUEL, BOARD, MEND, RUN }

    /**
     * The fight as seen from the quarterdeck. Hulls and hands are shares of what there was at the start.
     *
     * @param boarders hands who can cross, without the leader
     * @param defenders people on the other ship
     * @param outrun the other ship is faster, so running leads nowhere
     * @param patience 0 at the start of the duel, 1 after a minute of it
     * @param spirit this crew's own character, from -1 for the stubborn to 1 for the nervous
     */
    record Sight(double hull, double hands, int boarders, double prey, int defenders, boolean outrun, double volleys, double patience,
                 boolean still, int allies, boolean flagLost, boolean mended, double spirit) {}

    /** Hands a single sailor is worth in a brawl. */
    private static final double SAILOR = 2.2;

    /** The share of her hull below which she would rather live than win. */
    static double limit(double fear, Sight s) {
        // The drowned have nothing to lose, and about one crew in five would rather go down fighting.
        if (fear <= 0 || s.spirit < -.6) return 0;
        double limit = fear + s.spirit * .06 - s.allies * .03;
        if (s.flagLost) limit += .25;
        if (s.hands < .4) limit += .12;
        // Nobody leaves a prize that is about to strike.
        if (s.prey < .35) limit -= .15;
        else if (s.prey < s.hull) limit -= .05;
        return Math.max(0, limit);
    }

    /** 1 and above means over the rail. */
    static double appetite(double daring, Sight s) {
        if (s.boarders == 0) return 0;
        double odds = s.boarders / (Math.max(1, s.defenders) * SAILOR);
        double want = daring + (1 - s.prey) * .6 + Math.clamp(odds - 1, -.6, .6) * .4 + Math.min(6, s.volleys) * .07 + s.patience * .35 + s.allies * .05;
        if (s.still) want += .15;
        // She is losing to the guns, but the deck can still be won.
        if (s.hull < .45 && odds > .8) want += .2;
        return want;
    }

    static Plan decide(Kind kind, Sight s) {
        double limit = limit(kind.fear, s);
        boolean beaten = s.hull < limit;
        if (beaten && !s.outrun) return Plan.RUN;
        // No way out: everybody who can hold a blade goes over.
        if (beaten && s.boarders > 0) return Plan.BOARD;
        if (appetite(kind.daring, s) >= 1) return Plan.BOARD;
        if (!s.mended && !s.outrun && kind.fear > 0 && s.hull < Math.max(.5, limit + .1) && s.prey > .45) return Plan.MEND;
        return Plan.DUEL;
    }

    private Tactics() {}
}
