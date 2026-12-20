// SPDX-License-Identifier: GPL-3.0-or-later
package com.simplemusic.app

import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Home
import androidx.compose.material.icons.filled.LibraryMusic
import androidx.compose.material.icons.filled.MoreHoriz
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Icon
import androidx.compose.material3.NavigationBar
import androidx.compose.material3.NavigationBarItem
import androidx.compose.material3.NavigationBarItemDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.unit.dp

@Composable
fun SpotifyBottomBar(vm: MusicViewModel) {
    val labels = listOf("Beranda", "Jelajahi", "Koleksi", "Lainnya")
    val icons = listOf(Icons.Filled.Home, Icons.Filled.Search, Icons.Filled.LibraryMusic, Icons.Filled.MoreHoriz)
    NavigationBar(
        modifier = Modifier.fillMaxWidth().height(66.dp),
        containerColor = Color.Black,
        contentColor = Color.White,
        tonalElevation = 0.dp
    ) {
        labels.forEachIndexed { index, label ->
            NavigationBarItem(
                selected = vm.tab == index,
                onClick = { vm.tab = index },
                icon = { Icon(icons[index], contentDescription = label) },
                label = { Text(label) },
                alwaysShowLabel = true,
                colors = NavigationBarItemDefaults.colors(
                    selectedIconColor = Color(0xFF1ED760),
                    selectedTextColor = Color.White,
                    indicatorColor = Color(0xFF151515),
                    unselectedIconColor = Color(0xFF777777),
                    unselectedTextColor = Color(0xFF777777)
                )
            )
        }
    }
}
