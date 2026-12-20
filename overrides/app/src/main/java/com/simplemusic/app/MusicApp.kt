// SPDX-License-Identifier: GPL-3.0-or-later
package com.simplemusic.app

import android.app.Activity
import androidx.activity.compose.BackHandler
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
import kotlinx.coroutines.delay

@Composable
fun MusicApp(vm: MusicViewModel, onVoice: () -> Unit) {
    val snack = remember { SnackbarHostState() }
    val view = LocalView.current
    val activity = view.context as? Activity
    SideEffect {
        activity?.window?.let { window ->
            window.statusBarColor = android.graphics.Color.BLACK
            window.navigationBarColor = android.graphics.Color.BLACK
            WindowCompat.getInsetsController(window, view).apply {
                isAppearanceLightStatusBars = false
                isAppearanceLightNavigationBars = false
            }
        }
    }
    LaunchedEffect(Unit) {
        while (true) {
            vm.poll()
            delay(500)
        }
    }
    LaunchedEffect(vm.message) {
        val message = vm.message
        if (message != null) {
            snack.showSnackbar(message)
            vm.message = null
        }
    }
    BackHandler(enabled = vm.showPlayer) { vm.showPlayer = false }
    BackHandler(enabled = vm.islandSettingsOpen) { vm.islandSettingsOpen = false }
    BackHandler(enabled = !vm.showPlayer && !vm.islandSettingsOpen && vm.artistOpen) { vm.closeArtist() }
    BackHandler(enabled = !vm.showPlayer && !vm.islandSettingsOpen && !vm.artistOpen && vm.detailTitle != null) { vm.closeDetail() }

    Box(Modifier.fillMaxSize().background(BG)) {
        when (vm.tab) {
            0 -> SpotifyHomeScreen(vm)
            1 -> SearchScreen(vm)
            2 -> LibraryScreen(vm)
            else -> MuzelyxStudioScreen(vm)
        }
        if (vm.detailTitle != null) DetailScreen(vm)
        if (vm.artistOpen) ArtistScreen(vm)
        if (vm.islandSettingsOpen) IslandSettingsScreen(vm)
        if (vm.tab == 0 || vm.tab == 1) {
            Box(Modifier.align(Alignment.BottomEnd).navigationBarsPadding().padding(end = 14.dp)) {
                MicFab(vm, onVoice)
            }
        }
        Column(
            Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(horizontal = 8.dp, vertical = 4.dp),
            verticalArrangement = Arrangement.spacedBy(4.dp)
        ) {
            if (vm.current != null) MiniPlayer(vm)
            SpotifyBottomBar(vm)
        }
        SnackbarHost(
            snack,
            Modifier.align(Alignment.BottomCenter).navigationBarsPadding().padding(bottom = 190.dp)
        )
        DynamicIsland(vm, Modifier.align(Alignment.TopCenter))
        AnimatedVisibility(
            visible = vm.showPlayer,
            enter = slideInVertically { it },
            exit = slideOutVertically { it }
        ) {
            PlayerScreen(vm)
        }
    }

    val picking = vm.pickSong
    if (picking != null) PickPlaylistDialog(vm, picking)
    val error = vm.errorDetail
    if (error != null) ReportDialog("Detail error pemutaran", error) { vm.errorDetail = null }
    val diagnostic = vm.diagReport
    if (diagnostic != null) ReportDialog("Hasil tes pemutaran", diagnostic) { vm.diagReport = null }
}
