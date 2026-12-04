package com.pokedaisy.app.n3ds

import java.io.File

/**
 * What a species learns and becomes, from the player's own cart (never bundled): the level-up archive (a file per
 * personal record - species, then forms, as [Gen6Personal.index] numbers them - of u16 move / u16 level pairs ended by
 * 0xFFFF) and the evolution archive (a file per record of eight entries: u16 method, u16 argument, u16 species, and in
 * Sun / Moon a form byte and a level byte after them). X / Y `a/2/1/4` and `a/2/1/5`, Omega Ruby / Alpha Sapphire
 * `a/1/9/1` and `a/1/9/2`, Sun / Moon `a/0/1/3` and `a/0/1/4`: the archives right after each game's moves. Kept per cart.
 */
object Gen6Dex {
    class LevelMove(val level: Int, val move: Int)

    /** One way a species evolves: the game's own [method] number and its [argument] (a level, an item, a move...);
     * [form] the target's form (-1 = the same one) and [level] a level it also needs (Sun / Moon; else -1 and 0). */
    class Evolution(val method: Int, val argument: Int, val species: Int, val form: Int = -1, val level: Int = 0)

    private val levelUpCache = HashMap<String, List<List<LevelMove>>>()
    private val evolutionCache = HashMap<String, List<List<Evolution>>>()

    fun levelUp(cart: File, layout: N3dsLayout = N3dsLayout.XY): List<List<LevelMove>>? = synchronized(levelUpCache) {
        val key = "${cart.absolutePath}:${cart.length()}"
        levelUpCache[key] ?: runCatching {
            RomFs(cart).use { fs -> fs.read(layout.levelUpPath)?.let { Gen6Text.garcFiles(it) }?.map(::parseLevelUp) }
        }.getOrNull()?.also { levelUpCache[key] = it }
    }

    fun evolutions(cart: File, layout: N3dsLayout = N3dsLayout.XY): List<List<Evolution>>? = synchronized(evolutionCache) {
        val key = "${cart.absolutePath}:${cart.length()}"
        evolutionCache[key] ?: runCatching {
            RomFs(cart).use { fs ->
                fs.read(layout.evolutionPath)?.let { Gen6Text.garcFiles(it) }?.map { parseEvolutions(it, layout.evolutionRecord) }
            }
        }.getOrNull()?.also { evolutionCache[key] = it }
    }

    private fun u16(f: ByteArray, o: Int) = (f[o].toInt() and 0xFF) or ((f[o + 1].toInt() and 0xFF) shl 8)

    fun parseLevelUp(f: ByteArray): List<LevelMove> {
        val out = ArrayList<LevelMove>()
        var o = 0
        while (o + 4 <= f.size) {
            val move = u16(f, o)
            val level = u16(f, o + 2)
            if (move == 0xFFFF) break
            out += LevelMove(level, move)
            o += 4
        }
        return out
    }

    fun parseEvolutions(f: ByteArray, record: Int): List<Evolution> {
        val out = ArrayList<Evolution>()
        var o = 0
        while (o + record <= f.size) {
            val method = u16(f, o)
            if (method != 0) out += Evolution(
                method, u16(f, o + 2), u16(f, o + 4),
                form = if (record >= 8) f[o + 6].toInt() else -1,
                level = if (record >= 8) f[o + 7].toInt() and 0xFF else 0,
            )
            o += record
        }
        return out
    }
}
