package com.pokedaisy.app.companion.data

/**
 * NO HMS NEEDED on the DS (melonDS: pk_nds_call.cpp's pk_nds_call_hm_free, stub/pk_nds_hm.c): the game's two party move
 * checks - the field move scripts' "which Pokémon knows this move" command and the field's own check (the A press on
 * water, a waterfall) - jump into a helper of ours that answers as they did, and with nobody knowing one of the HMs, the
 * first Pokémon that isn't an egg. One that knows the move still goes first; the badges stay. Platinum / HeartGold /
 * SoulSilver from pret's xMAPs; Black / White / Black 2 / White 2 found on the carts' own code (Ghidra).
 *
 * Checked headless on each cart: the field check and (Gen 4) the script command answering slot 0 for the HMs with nobody
 * knowing them and the game's own answer for other moves, back as it was when off; Black 2 surfing from the field with
 * nobody knowing Surf. US / English carts only, and the hacks on a retail header whose own file proves this code is the
 * retail cart's ([DsRetailCode]: Renegade Platinum, Sacred Gold / Storm Silver; not the Redux pair or Heartfelt Gold; Origin
 * HeartGold has its own engine); DSperate: N/A.
 */
object DsHmFree {
    /** The carts it was checked on: code to revision. */
    val CARTS = setOf("CPUE" to 1, "IPKE" to 0, "IPGE" to 0, "IRBO" to 0, "IRAO" to 0, "IREO" to 0, "IRDO" to 0)

    fun proved(code: String, revision: Int?): Boolean = (code to revision) in CARTS

    /**
     * Black / White and their sequels have no badge check before a field move: knowing the move was the only gate, so with
     * nobody needing it the player could Surf from the start (Discord, 2026-12-05, Black 2). There a move is stood in for
     * only once the bag holds its HM: HM01 to HM06 (items 420 to 425, in pk_nds_call.cpp's GEN5_HMS order: CUT, FLY, SURF,
     * STRENGTH, WATERFALL, DIVE). Bit i of the mask = the i-th of those; Gen 4 keeps its badges, so every one ([ALL]).
     */
    const val ALL = -1
    private const val GEN5_HM01 = 420
    private const val GEN5_HM_COUNT = 6

    fun ownedMask(gen5: Boolean, itemIds: Iterable<Int>): Int {
        if (!gen5) return ALL
        var mask = 0
        for (id in itemIds) if (id in GEN5_HM01 until GEN5_HM01 + GEN5_HM_COUNT) mask = mask or (1 shl (id - GEN5_HM01))
        return mask
    }

    /** Whether [move] may be stood in for under [mask] ([ownedMask]): FLY from the companion asks too. */
    fun owns(mask: Int, move: Int): Boolean {
        val i = GEN5_MOVES.indexOf(move)
        return i < 0 || mask and (1 shl i) != 0
    }

    private val GEN5_MOVES = intArrayOf(15, 19, 57, 70, 127, 291)
}
