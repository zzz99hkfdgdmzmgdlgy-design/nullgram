package org.telegram.messenger;

import android.app.Activity;

/**
 * In-app updates are disabled in this build. The public surface is kept so the existing callers
 * (layout insets, the update capsule and the launch hook) keep compiling without an update bar,
 * without background checks and without any dialogs.
 */
public final class GlassgramUpdates {
    public static final int HIDDEN = 0, AVAILABLE = 1, DOWNLOADING = 2, PAUSING = 3,
            PAUSED = 4, READY = 5, FAILED = 6;
    public static final int BAR_HEIGHT_DP = 0;

    private GlassgramUpdates() {
    }

    public static String getCurrentVersion() {
        return BuildVars.GLASSGRAM_VERSION;
    }

    public static boolean hasUpdate() {
        return false;
    }

    /** No update capsule is ever shown, so it never takes any additional space. */
    public static int getBarInset() {
        return 0;
    }

    public static int getState() {
        return HIDDEN;
    }

    public static long getTotalBytes() {
        return -1;
    }

    public static long getDownloadedBytes() {
        return 0;
    }

    public static int getProgress() {
        return -1;
    }

    /** Update checks are disabled: nothing is requested or restored on app open. */
    public static void checkOnOpen(Activity activity) {
    }

    public static void onBarClick(Activity activity) {
    }
}
