package com.pokedaisy.app.companion.data

/*
 * The battle's numbers beyond one move's damage (the Battle Cockpit's first slice): who moves first and which move is
 * the best pick against the foe. Pure: worked out from what the battle has read ([MonView.battleStats], [statStages],
 * [MonView.status], the moves' [DamageRange]s), shown by battle INFO and BATTLE BUTTONS' move list alike.
 */

/** Who acts first in a turn where both pick a move of the same priority. */
enum class TurnOrder { YOU_FIRST, FOE_FIRST, TIE }

/**
 * Whether [you] or [foe] moves first, by Speed: the battle's stat at its stage, a quarter of it while paralysed (Gen 3,
 * 4 and 5's rule). A tie is the game's coin flip. Null when either Speed wasn't read. Moves with a priority of their own
 * (a quick attack) go before this order; items and abilities that change Speed aren't counted.
 */
fun turnOrder(you: MonView, foe: MonView): TurnOrder? {
    val a = battleSpeed(you) ?: return null
    val b = battleSpeed(foe) ?: return null
    return when {
        a > b -> TurnOrder.YOU_FIRST
        a < b -> TurnOrder.FOE_FIRST
        else -> TurnOrder.TIE
    }
}

/** [mon]'s Speed as the battle uses it: battleStats' third (Attack, Defense, Speed, Sp. Atk, Sp. Def) at its stage. */
internal fun battleSpeed(mon: MonView): Long? {
    val speed = mon.battleStats?.getOrNull(2)?.takeIf { it > 0 } ?: return null
    val staged = staged(speed, mon.statStages?.getOrNull(2) ?: 0)
    return if (mon.status == "PAR") staged / 4 else staged
}

/**
 * Which of [attacker]'s moves is the best hit on [defender] (the BEST tag): the one that faints it in the fewest hits at
 * the lowest roll, then at the highest, then the surer one (accuracy, where the game's move data is known), then the
 * bigger lowest roll. Only damaging moves with PP and a [damageRange]; a move that faints its user (EXPLOSION's effect)
 * is never picked. Null unless at least two moves could be: with one, there's no choice to make.
 */
fun bestMoveIndex(attacker: MonView, defender: MonView): Int? {
    val picks = attacker.moves.withIndex().mapNotNull { (i, mv) ->
        if (mv.pp <= 0) return@mapNotNull null
        val stats = moveStats(mv.id)
        if (stats?.effect == "EXPLOSION") return@mapNotNull null
        val d = damageRange(attacker, defender, mv)?.takeIf { it.maxPct > 0 } ?: return@mapNotNull null
        val accuracy = stats?.accuracy?.takeIf { it > 0 } ?: 100
        Pick(i, d, accuracy)
    }
    if (picks.size < 2) return null
    return picks.sortedWith(
        compareBy<Pick> { it.d.hitsMax }.thenBy { it.d.hitsMin }.thenByDescending { it.accuracy }.thenByDescending { it.d.minPct },
    ).first().index
}

private class Pick(val index: Int, val d: DamageRange, val accuracy: Int)
