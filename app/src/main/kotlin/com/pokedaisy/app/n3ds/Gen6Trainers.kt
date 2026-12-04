package com.pokedaisy.app.n3ds

import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * A 3DS cart's trainers, for GUIDE > NEXT BOSS: Pokemon X / Y so far. The trainer archive holds a 20-byte record each
 * (byte 0: bit 0 = the team lists moves, bit 1 = held items; byte 3: how many Pokémon) and the team archive its Pokémon:
 * 8 bytes (IVs, flags, u16 level, u16 species, u16 form), then a u16 item and four u16 moves where the record says so.
 * Read off the X cart 2026-12-04: trainer 6's team is the first gym's two Pokémon at levels 10 and 12.
 */
object Gen6Trainers {
    class Mon(val species: Int, val form: Int, val level: Int, val item: Int, val moves: List<Int>)

    private const val XY_TRAINERS = "a/0/3/8"
    private const val XY_TEAMS = "a/0/4/0"
    /** The trainers' names (the cart's text file), by trainer number. */
    const val XY_NAMES_FILE = 21

    /** X / Y's gym leaders by badge (the save's badge bits, in order), then the Elite Four and the Champion. Each number
     * checked against the English cart's trainer names. */
    val XY_GYMS = listOf(6, 76, 21, 22, 23, 24, 25, 26)
    val XY_LEAGUE = listOf(187, 269, 270, 271, 276)

    private val cache = HashMap<String, Map<Int, List<Mon>>>()

    /** The teams of [XY_GYMS] and [XY_LEAGUE] from an X / Y [cart]; null when it isn't laid out that way. */
    fun xyBosses(cart: File): Map<Int, List<Mon>>? = synchronized(cache) {
        val key = "${cart.absolutePath}:${cart.length()}"
        cache[key] ?: runCatching {
            RomFs(cart).use { fs ->
                val data = Gen6Text.garcFiles(fs.read(XY_TRAINERS) ?: return@use null)
                val teams = Gen6Text.garcFiles(fs.read(XY_TEAMS) ?: return@use null)
                if (data.size != teams.size) return@use null
                (XY_GYMS + XY_LEAGUE).associateWith { id -> parse(data.getOrNull(id) ?: return@use null, teams.getOrNull(id) ?: return@use null) ?: return@use null }
            }
        }.getOrNull()?.also { cache[key] = it }
    }

    /** A trainer's team from its record and its team file; null when the two don't agree. */
    fun parse(data: ByteArray, team: ByteArray): List<Mon>? {
        if (data.size < 4) return null
        val format = data[0].toInt() and 0xFF
        val count = data[3].toInt() and 0xFF
        if (format > 3 || count !in 1..6) return null
        val items = format and 2 != 0
        val moves = format and 1 != 0
        val size = 8 + (if (items) 2 else 0) + (if (moves) 8 else 0)
        if (team.size < count * size) return null
        val b = ByteBuffer.wrap(team).order(ByteOrder.LITTLE_ENDIAN)
        fun u16(o: Int) = b.getShort(o).toInt() and 0xFFFF
        return (0 until count).map { i ->
            val o = i * size
            val species = u16(o + 4)
            val level = u16(o + 2)
            if (species !in 1..2000 || level !in 1..100) return null
            val at = o + 8 + if (items) 2 else 0
            Mon(species, u16(o + 6), level, if (items) u16(o + 8) else 0, if (moves) (0 until 4).map { u16(at + 2 * it) }.filter { it > 0 } else emptyList())
        }
    }

    /** What's ahead with these badge bits: the first gym not beaten, or the League's five with all eight. */
    fun xyAhead(badges: Int): List<Int> =
        XY_GYMS.withIndex().firstOrNull { badges and (1 shl it.index) == 0 }?.let { listOf(it.value) } ?: XY_LEAGUE
}
