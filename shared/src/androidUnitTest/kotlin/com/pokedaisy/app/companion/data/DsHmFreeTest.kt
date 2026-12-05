package com.pokedaisy.app.companion.data

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Which DS carts NO HMS NEEDED's hooks were proved on (DsHmFree.kt); the hooks themselves were checked headless. */
class DsHmFreeTest {
    @Test fun provedCartsOnly() {
        for ((code, rev) in listOf("CPUE" to 1, "IPKE" to 0, "IPGE" to 0, "IRBO" to 0, "IRAO" to 0, "IREO" to 0, "IRDO" to 0))
            assertTrue(code, DsHmFree.proved(code, rev))
        assertFalse(DsHmFree.proved("CPUE", 0))
        assertFalse(DsHmFree.proved("CPUF", 0))
        assertFalse(DsHmFree.proved("IRBF", 0))
        assertFalse(DsHmFree.proved("IREO", 1))
    }

    /** Gen 5 stands in only for the HMs in the bag; Gen 4 for all (its badges still gate them). */
    @Test fun gen5NeedsTheHm() {
        assertEquals(DsHmFree.ALL, DsHmFree.ownedMask(false, emptyList()))
        assertEquals(0, DsHmFree.ownedMask(true, listOf(1, 17, 328)))
        val cutAndSurf = DsHmFree.ownedMask(true, listOf(420, 422, 4))
        assertEquals(0b101, cutAndSurf)
        assertTrue(DsHmFree.owns(cutAndSurf, 57))    // SURF
        assertFalse(DsHmFree.owns(cutAndSurf, 19))   // FLY
        assertTrue(DsHmFree.owns(cutAndSurf, 148))   // not an HM: the game's own answer
        assertEquals(0b111111, DsHmFree.ownedMask(true, (420..425).toList()))
    }
}
