#!/usr/bin/env python3
"""Add a service-owned sleep-timer fade-out that composes with loudness normalization."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()
base = root / "app/src/main/java/com/simplemusic/app"

# Keep the fade multiplier inside AudioFx so normalization and the sleep fade compose.
fx_path = base / "AudioFx.kt"
fx = fx_path.read_text(encoding="utf-8")
imports = "import android.media.audiofx.LoudnessEnhancer\n"
imports_new = imports + "import android.os.Handler\nimport android.os.Looper\nimport android.os.SystemClock\n"
if "import android.os.Handler" not in fx:
    if imports not in fx:
        raise SystemExit("AudioFx import anchor not found")
    fx = fx.replace(imports, imports_new, 1)

field_anchor = "    private var session = 0\n"
field_new = field_anchor + "    private var fadeMultiplier = 1f\n    private val fadeHandler = Handler(Looper.getMainLooper())\n    private var fadeRunnable: Runnable? = null\n"
if "private var fadeMultiplier = 1f" not in fx:
    if field_anchor not in fx:
        raise SystemExit("AudioFx state anchor not found")
    fx = fx.replace(field_anchor, field_new, 1)

method_anchor = "    /** Samakan volume antar lagu memakai nilai loudness dari YouTube. */\n"
fade_methods = """    /** Fade the normalized player output down without bypassing AudioFx volume handling. */
    fun fadeOut(durationMs: Long) {
        fadeRunnable?.let(fadeHandler::removeCallbacks)
        fadeRunnable = null
        fadeMultiplier = 1f
        val duration = durationMs.coerceAtLeast(1L)
        val startedAt = SystemClock.elapsedRealtime()
        val task = object : Runnable {
            override fun run() {
                val elapsed = (SystemClock.elapsedRealtime() - startedAt).coerceAtLeast(0L)
                val progress = (elapsed.toFloat() / duration.toFloat()).coerceIn(0f, 1f)
                fadeMultiplier = 1f - progress
                applyLoudness(player.currentMediaItem?.mediaId)
                if (progress < 1f) {
                    fadeHandler.postDelayed(this, 50L)
                } else {
                    fadeRunnable = null
                }
            }
        }
        fadeRunnable = task
        fadeHandler.post(task)
    }

    fun cancelFade() {
        fadeRunnable?.let(fadeHandler::removeCallbacks)
        fadeRunnable = null
        fadeMultiplier = 1f
        applyLoudness(player.currentMediaItem?.mediaId)
    }

"""
if "fun fadeOut(durationMs: Long)" not in fx:
    if method_anchor not in fx:
        raise SystemExit("AudioFx loudness method anchor not found")
    fx = fx.replace(method_anchor, fade_methods + method_anchor, 1)

old_volume = "            player.volume = volume.coerceIn(0f, 1f)\n"
new_volume = "            player.volume = (volume.coerceIn(0f, 1f) * fadeMultiplier).coerceIn(0f, 1f)\n"
if old_volume in fx:
    fx = fx.replace(old_volume, new_volume, 1)
elif new_volume not in fx:
    raise SystemExit("AudioFx player volume anchor not found")

release_anchor = """    fun release() {
        try {
            eq?.release()"""
release_new = """    fun release() {
        fadeRunnable?.let(fadeHandler::removeCallbacks)
        fadeRunnable = null
        fadeMultiplier = 1f
        try {
            eq?.release()"""
if release_anchor in fx:
    fx = fx.replace(release_anchor, release_new, 1)
elif release_new not in fx:
    raise SystemExit("AudioFx release anchor not found")

if "object PlaybackFade {" not in fx:
    fx += """

/** Main-process bridge from the sleep timer to the service-owned audio effects. */
object PlaybackFade {
    private var target: AudioFx? = null

    fun attach(audioFx: AudioFx) {
        target = audioFx
    }

    fun fadeOut(durationMs: Long) {
        target?.fadeOut(durationMs)
    }

    fun cancel() {
        target?.cancelFade()
    }

    fun detach(audioFx: AudioFx) {
        if (target === audioFx) {
            audioFx.cancelFade()
            target = null
        }
    }
}
"""
fx_path.write_text(fx, encoding="utf-8")

# Register the service-owned AudioFx instance for the view-model sleep timer.
service_path = base / "PlayerService.kt"
service = service_path.read_text(encoding="utf-8")
old_create = "        val audioFx = AudioFx(player)\n        fx = audioFx\n"
new_create = old_create + "        PlaybackFade.attach(audioFx)\n"
if old_create in service:
    service = service.replace(old_create, new_create, 1)
elif new_create not in service:
    raise SystemExit("PlayerService AudioFx creation anchor not found")

old_destroy = """        fx?.release()
        fx = null"""
new_destroy = """        fx?.let {
            PlaybackFade.detach(it)
            it.release()
        }
        fx = null"""
if old_destroy in service:
    service = service.replace(old_destroy, new_destroy, 1)
elif new_destroy not in service:
    raise SystemExit("PlayerService AudioFx release anchor not found")
service_path.write_text(service, encoding="utf-8")

# Add an opt-in 10-second fade to the timed sleep timer.
vm_path = base / "MusicViewModel.kt"
vm = vm_path.read_text(encoding="utf-8")
state_anchor = """    var sleepAfterTrack by mutableStateOf(false)
        private set
"""
state_new = state_anchor + """    var sleepFadeEnabled by mutableStateOf(false)
        private set
"""
if "var sleepFadeEnabled by mutableStateOf(false)" not in vm:
    if state_anchor not in vm:
        raise SystemExit("MusicViewModel end-track state anchor not found")
    vm = vm.replace(state_anchor, state_new, 1)

vm = vm.replace(
    """    fun setSleep(minutes: Int) {
        sleepAfterTrack = false
        sleepJob?.cancel()""",
    """    fun setSleep(minutes: Int) {
        sleepAfterTrack = false
        PlaybackFade.cancel()
        sleepJob?.cancel()""",
    1
) if "fun setSleep(minutes: Int) {\n        sleepAfterTrack = false\n        PlaybackFade.cancel()" not in vm else vm

old_loop = """        sleepJob = viewModelScope.launch {
            while (sleepRemainingMs > 0L) {
                delay(1_000L)
                sleepRemainingMs = (sleepEndsAt - System.currentTimeMillis()).coerceAtLeast(0L)
            }
            controller?.pause()
            sleepEndsAt = 0L
            sleepRemainingMs = 0L
        }"""
new_loop = """        sleepJob = viewModelScope.launch {
            var fadeStarted = false
            while (sleepRemainingMs > 0L) {
                delay(1_000L)
                sleepRemainingMs = (sleepEndsAt - System.currentTimeMillis()).coerceAtLeast(0L)
                if (sleepFadeEnabled && !fadeStarted && sleepRemainingMs in 1L..10_000L) {
                    PlaybackFade.fadeOut(sleepRemainingMs)
                    fadeStarted = true
                }
            }
            controller?.pause()
            PlaybackFade.cancel()
            sleepEndsAt = 0L
            sleepRemainingMs = 0L
        }"""
if old_loop in vm:
    vm = vm.replace(old_loop, new_loop, 1)
elif new_loop not in vm:
    raise SystemExit("MusicViewModel sleep countdown loop anchor not found")

fade_toggle_anchor = "    fun setSleepAfterTrack() {\n"
fade_toggle_method = """    fun updateSleepFadeEnabled(enabled: Boolean) {
        sleepFadeEnabled = enabled
        if (!enabled) PlaybackFade.cancel()
        message = if (enabled) "Fade-out 10 detik diaktifkan" else "Fade-out dinonaktifkan"
    }

"""
if "fun updateSleepFadeEnabled(enabled: Boolean)" not in vm:
    if fade_toggle_anchor not in vm:
        raise SystemExit("MusicViewModel end-track method anchor not found")
    vm = vm.replace(fade_toggle_anchor, fade_toggle_method + fade_toggle_anchor, 1)
vm = vm.replace(
    """    fun setSleepAfterTrack() {
        sleepJob?.cancel()""",
    """    fun setSleepAfterTrack() {
        PlaybackFade.cancel()
        sleepJob?.cancel()""",
    1
)
vm_path.write_text(vm, encoding="utf-8")

# Expose the opt-in fade setting in the existing timer dropdown.
ui_path = base / "PlayerUi.kt"
ui = ui_path.read_text(encoding="utf-8")
menu_anchor = """                        DropdownMenu(expanded = sleepMenu, onDismissRequest = { sleepMenu = false }) {
                            DropdownMenuItem(
                                text = { Text(if (vm.sleepAfterTrack) "✓ Berhenti setelah lagu ini" else "Berhenti setelah lagu ini") },"""
menu_new = """                        DropdownMenu(expanded = sleepMenu, onDismissRequest = { sleepMenu = false }) {
                            DropdownMenuItem(
                                text = { Text((if (vm.sleepFadeEnabled) "✓ " else "") + "Fade-out 10 detik") },
                                onClick = { vm.updateSleepFadeEnabled(!vm.sleepFadeEnabled) }
                            )
                            DropdownMenuItem(
                                text = { Text(if (vm.sleepAfterTrack) "✓ Berhenti setelah lagu ini" else "Berhenti setelah lagu ini") },"""
if menu_anchor in ui:
    ui = ui.replace(menu_anchor, menu_new, 1)
elif menu_new not in ui:
    raise SystemExit("PlayerUi sleep menu anchor not found")
ui_path.write_text(ui, encoding="utf-8")
print("- add opt-in 10-second sleep-timer fade-out through service-owned AudioFx")
