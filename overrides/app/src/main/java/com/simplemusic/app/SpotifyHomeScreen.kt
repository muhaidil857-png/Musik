// SPDX-License-Identifier: GPL-3.0-or-later
package com.simplemusic.app
import java.util.Calendar
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.asPaddingValues
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBars
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.LazyRow
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Favorite
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.LibraryMusic
import androidx.compose.material.icons.filled.Search
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
@Composable
fun SpotifyHomeScreen(vm: MusicViewModel) {
    val hour = remember { Calendar.getInstance().get(Calendar.HOUR_OF_DAY) }
    val greeting = when { hour < 4 -> "Selamat malam"; hour < 11 -> "Selamat pagi"; hour < 15 -> "Selamat siang"; hour < 19 -> "Selamat sore"; else -> "Selamat malam" }
    val topInset = WindowInsets.statusBars.asPaddingValues().calculateTopPadding()
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(top = topInset + 48.dp, bottom = bottomSpace(vm))) {
        item {
            Row(Modifier.fillMaxWidth().padding(horizontal = 18.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically) {
                Column(Modifier.weight(1f)) {
                    Text(greeting, color = DIM, fontSize = 13.sp)
                    Text(if (Auth.loggedIn && Auth.accountName.isNotBlank()) Auth.accountName else "Selamat datang",
                        color = Color.White, fontSize = 27.sp, fontWeight = FontWeight.ExtraBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                }
                if (Auth.loggedIn && Auth.accountPhoto != null) Cover(Auth.accountPhoto, Modifier.size(42.dp), RoundedCornerShape(50))
            }
        }
        item {
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                QuickTile("Favorit", vm.favorites.size.toString() + " lagu", Icons.Filled.Favorite, Modifier.weight(1f)) { vm.openFavorites() }
                QuickTile("Riwayat", vm.history.size.toString() + " lagu", Icons.Filled.History, Modifier.weight(1f)) {
                    if (vm.history.isNotEmpty()) vm.play(vm.history, 0) else vm.message = "Riwayat masih kosong"
                }
            }
            Spacer(Modifier.height(8.dp))
            Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                QuickTile("Koleksi", "Playlist & unduhan", Icons.Filled.LibraryMusic, Modifier.weight(1f)) { vm.tab = 2 }
                QuickTile("Jelajahi", "Temukan musik", Icons.Filled.Search, Modifier.weight(1f)) { vm.tab = 1 }
            }
        }
        if (vm.history.isNotEmpty()) {
            item { SectionHeader("Baru diputar") }
            item {
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(14.dp)) {
                    items(vm.history.take(15)) { song ->
                        Column(Modifier.width(142.dp).clickable {
                            val index = vm.history.indexOfFirst { it.id == song.id }.coerceAtLeast(0)
                            vm.play(vm.history, index)
                        }) {
                            Cover(song.thumb, Modifier.fillMaxWidth().aspectRatio(1f), RoundedCornerShape(8.dp))
                            Text(song.title, color = Color.White, fontWeight = FontWeight.SemiBold, fontSize = 14.sp,
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 8.dp))
                            Text(song.artist, color = DIM, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        if (vm.favorites.isNotEmpty()) {
            item { SectionHeader("Lagu yang kamu sukai") }
            item {
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(vm.favorites.take(12)) { song ->
                        Column(Modifier.width(142.dp).clickable {
                            val index = vm.favorites.indexOfFirst { it.id == song.id }.coerceAtLeast(0)
                            vm.play(vm.favorites, index)
                        }) {
                            Cover(song.thumb, Modifier.fillMaxWidth().aspectRatio(1f), RoundedCornerShape(8.dp))
                            Text(song.title, color = Color.White, fontSize = 14.sp, fontWeight = FontWeight.SemiBold,
                                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 8.dp))
                            Text(song.artist, color = DIM, fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    }
                }
            }
        }
        items(vm.home) { section ->
            Column {
                SectionHeader(sectionTitle(section.title))
                LazyRow(contentPadding = PaddingValues(horizontal = 16.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    items(section.entries) { entry -> HomeCard(vm, section, entry) }
                }
            }
        }
        if (vm.home.isEmpty()) item {
            Box(Modifier.fillMaxWidth().padding(24.dp), contentAlignment = Alignment.Center) {
                if (vm.homeLoading) HomeSkeleton() else Text("Belum ada rekomendasi. Coba muat ulang beranda.", color = DIM)
            }
        }
    }
}
@Composable
private fun QuickTile(title: String, subtitle: String, icon: androidx.compose.ui.graphics.vector.ImageVector,
    modifier: Modifier = Modifier, onClick: () -> Unit) {
    Card(modifier = modifier.height(68.dp).clickable(onClick = onClick), shape = RoundedCornerShape(7.dp),
        colors = CardDefaults.cardColors(containerColor = Color(0xFF282828))) {
        Row(Modifier.fillMaxSize().padding(horizontal = 10.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon(icon, contentDescription = null, tint = Color(0xFF1ED760), modifier = Modifier.size(22.dp))
            Spacer(Modifier.width(9.dp))
            Column(Modifier.weight(1f)) {
                Text(title, color = Color.White, fontSize = 13.sp, fontWeight = FontWeight.Bold, maxLines = 1)
                Text(subtitle, color = DIM, fontSize = 10.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
    }
}