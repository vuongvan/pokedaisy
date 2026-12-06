package com.pokedaisy.app

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** The Retroid Pocket Nova: a new game view's GL thread ticks while the old one still does. */
class VsyncOwnerTest {
    private fun thread() = Thread {}

    @Test fun theNewestThreadTakesOverAndTheOldOneNeverComesBack() {
        val owner = VsyncOwner()
        val old = thread()
        val new = thread()
        assertEquals(VsyncOwner.COUNTS, owner.tick(old))
        assertEquals(VsyncOwner.COUNTS, owner.tick(old))
        assertEquals(VsyncOwner.TOOK_OVER, owner.tick(new))
        // Interleaved: only the new thread's ticks count from now on.
        repeat(10) {
            assertEquals(VsyncOwner.IGNORED, owner.tick(old))
            assertEquals(VsyncOwner.COUNTS, owner.tick(new))
        }
    }

    /** Two threads' ticks counted as one screen's strike the check (the timer then paced 1x); one thread's don't. */
    @Test fun twoThreadsTickingAsOneWouldStrikeTheCheck() {
        val period = (1e9 / 60.0).toLong()
        fun run(threads: Int): Boolean {
            val check = VsyncCheck()
            val owner = VsyncOwner()
            val ts = List(threads) { thread() }
            var t = 1L
            repeat(60 * 10) {
                ts.forEachIndexed { k, th ->
                    val at = t + k * period / threads
                    if (owner.tick(th) != VsyncOwner.IGNORED) check.tick(at, { 60f })
                }
                t += period
            }
            return check.unreliable
        }
        assertFalse(run(1))
        // Unfiltered, the old way: both threads' ticks.
        val check = VsyncCheck()
        var t = 1L
        repeat(60 * 10) {
            check.tick(t, { 60f }); check.tick(t + period / 2, { 60f })
            t += period
        }
        assertTrue(check.unreliable)
        // Filtered: the second thread took over, the first is left out.
        assertFalse(run(2))
    }
}
