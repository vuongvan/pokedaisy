package com.pokedaisy.app.companion

import com.pokedaisy.app.companion.ui.WingsRoom
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNotNull
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** HUD > LAYOUT > WINGS: where the game goes so the wings have room. */
class WingsRoomTest {
    private val wing = WingsRoom.minWingPx(3)

    @Test fun sixteenByNineGivesTheGameFourFifthsOfTheHeight() {
        val r = assertNotNull(WingsRoom.gameRect(1920, 1080, 1.5f, wing))
        assertEquals(864, r.height)
        assertEquals(1296, r.width)
        // Centred: wings of equal width either side, bars of equal height above and below.
        assertEquals(r.left, 1920 - r.right)
        assertEquals(r.top, 1080 - r.bottom)
        assertTrue(r.left >= wing)
    }

    @Test fun aNarrowerScreenShrinksTheGameToKeepTheWings() {
        // 16:10: at 80% of the height the wings would be too narrow, so the game gives way.
        val r = assertNotNull(WingsRoom.gameRect(1280, 800, 1.5f, wing))
        assertTrue(r.left >= wing - 1)
        assertTrue(r.height < 640)
        assertTrue(r.height >= 800 * WingsRoom.MIN_SHARE)
    }

    @Test fun noRoomOnFourByThreeOrUpright() {
        assertNull(WingsRoom.gameRect(640, 480, 1.5f, wing))
        assertNull(WingsRoom.gameRect(1080, 1920, 1.5f, wing))
        assertNull(WingsRoom.gameRect(0, 0, 1.5f, wing))
    }

    @Test fun aGameBoyGameKeepsItsShape() {
        val r = assertNotNull(WingsRoom.gameRect(1920, 1080, 10f / 9f, wing))
        assertEquals(864, r.height)
        assertEquals(960, r.width)
    }
}
