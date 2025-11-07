package com.sunshinemoongit.heoby.heoby_android.presentation

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.viewModels
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.wear.compose.foundation.lazy.items
import androidx.wear.compose.foundation.lazy.rememberScalingLazyListState
import androidx.wear.compose.foundation.lazy.ScalingLazyColumn
import androidx.wear.compose.material.Button
import androidx.wear.compose.material.ButtonDefaults
import androidx.wear.compose.material.Card
import androidx.wear.compose.material.Icon
import androidx.wear.compose.material.Scaffold
import androidx.wear.compose.material.Text
import androidx.wear.compose.material.TimeText
import androidx.wear.remote.interactions.RemoteActivityHelper
import androidx.wear.tooling.preview.devices.WearDevices
import com.google.android.gms.wearable.Wearable
import com.sunshinemoongit.heoby.heoby_android.data.model.HealthMetrics
import com.sunshinemoongit.heoby.heoby_android.data.model.WearNotification
import com.sunshinemoongit.heoby.heoby_android.data.phone.PhoneSyncManager
import com.sunshinemoongit.heoby.heoby_android.presentation.theme.Heoby_androidTheme
import kotlinx.coroutines.guava.await
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {

    private val sensorPermissions = arrayOf(
        Manifest.permission.BODY_SENSORS,
        Manifest.permission.BODY_SENSORS_BACKGROUND,
        Manifest.permission.ACTIVITY_RECOGNITION
    )
    private val mainViewModel: MainViewModel by viewModels()

    override fun onCreate(savedInstanceState: Bundle?) {
        installSplashScreen()
        super.onCreate(savedInstanceState)

        setTheme(android.R.style.Theme_DeviceDefault)

        setContent {
            Heoby_androidTheme {
                WearApp(
                    viewModel = mainViewModel,
                    sensorPermissions = sensorPermissions
                )
            }
        }
    }
}

@Composable
fun WearApp(
    viewModel: MainViewModel,
    sensorPermissions: Array<String>
) {
    val context = LocalContext.current

    val connectionState by viewModel.connectionState.collectAsState()
    val healthMetrics by viewModel.healthMetrics.collectAsState()
    val notifications by viewModel.notifications.collectAsState()
    val sensorsActive by viewModel.sensorsActive.collectAsState()

    var permissionsChecked by remember { mutableStateOf(false) }

    val permissionLauncher =
        rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { result ->
            val granted = sensorPermissions.all { result[it] == true }
            viewModel.onSensorsPermissionResult(granted)
            permissionsChecked = true
        }


    LaunchedEffect(Unit) {
        val alreadyGranted = sensorPermissions.all {
            ContextCompat.checkSelfPermission(context, it) == PackageManager.PERMISSION_GRANTED
        }
        if (alreadyGranted) {
            viewModel.onSensorsPermissionResult(true)
            permissionsChecked = true
        } else {
            permissionLauncher.launch(sensorPermissions)
        }
    }

    WearScaffold(
        connectionState = connectionState,
        healthMetrics = healthMetrics,
        notifications = notifications,
        sensorsActive = sensorsActive,
        permissionsChecked = permissionsChecked,
        onRequestPermissions = {
            permissionLauncher.launch(sensorPermissions)
        }
    )
}

@Composable
private fun WearScaffold(
    connectionState: PhoneSyncManager.ConnectionState,
    healthMetrics: HealthMetrics,
    notifications: List<WearNotification>,
    sensorsActive: Boolean,
    permissionsChecked: Boolean,
    onRequestPermissions: () -> Unit
) {
    val listState = rememberScalingLazyListState()

    Scaffold(
        timeText = {
            TimeText()
        }
    ) {
        ScalingLazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .background(
                    brush = Brush.verticalGradient(
                        colors = listOf(Color(0xFF0F2027), Color(0xFF203A43), Color(0xFF2C5364))
                    )
                ),
            horizontalAlignment = Alignment.CenterHorizontally,
            state = listState,
            contentPadding = PaddingValues(horizontal = 8.dp, vertical = 12.dp)
        ) {
            item {
                ConnectionCard(connectionState = connectionState)
            }
            item {
                Spacer(modifier = Modifier.height(6.dp))
            }
            item {
                HealthMetricsCard(
                    metrics = healthMetrics,
                    sensorsActive = sensorsActive,
                    permissionsChecked = permissionsChecked,
                    onRequestPermissions = onRequestPermissions
                )
            }
            item {
                Spacer(modifier = Modifier.height(6.dp))
            }
            item {
                NotificationFeedHeader()
            }
            if (notifications.isEmpty()) {
                item {
                    Text(
                        text = "폰 알림 대기 중...",
                        color = Color.White.copy(alpha = 0.8f),
                        fontSize = 10.sp,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.padding(horizontal = 8.dp, vertical = 12.dp)
                    )
                }
            } else {
                items(notifications) { notification ->
                    NotificationRow(notification)
                }
            }
        }
    }
}

@Composable
private fun ConnectionCard(
    connectionState: PhoneSyncManager.ConnectionState
) {
    val (statusText, statusColor) = when (connectionState) {
        PhoneSyncManager.ConnectionState.Connected ->
            "폰 연결됨" to Color(0xFF81C784)

        PhoneSyncManager.ConnectionState.Disconnected ->
            "폰 연결 끊김" to Color(0xFFE57373)
    }

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp),
        onClick = {}
    ) {
        Column(
            modifier = Modifier.fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = "연결 상태",
                color = Color.White,
                fontSize = 12.sp,
                textAlign = TextAlign.Center,
                fontWeight = FontWeight.Bold
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = statusText,
                color = statusColor,
                fontSize = 12.sp,
                textAlign = TextAlign.Center,
                fontWeight = FontWeight.SemiBold
            )
        }
    }
}

@Composable
private fun HealthMetricsCard(
    metrics: HealthMetrics,
    sensorsActive: Boolean,
    permissionsChecked: Boolean,
    onRequestPermissions: () -> Unit
) {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 8.dp),
        onClick = { if (!sensorsActive && permissionsChecked) onRequestPermissions() }
    ) {
        Column(
            modifier = Modifier.fillMaxWidth(),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center
        ) {
            Text(
                text = "건강 데이터",
                fontSize = 12.sp,
                fontWeight = FontWeight.Bold,
                color = Color.White
            )
            Spacer(modifier = Modifier.height(4.dp))
            Text(
                text = metrics.heartRateBpm?.let { "$it 회/분" } ?: "심박수 측정 중...",
                color = Color.White,
                fontSize = 11.sp
            )
            Text(
                text = metrics.stepsSinceBoot?.let { "$it 걸음" } ?: "걸음 수 집계 중...",
                color = Color.White.copy(alpha = 0.9f),
                fontSize = 10.sp
            )
            if (!sensorsActive && permissionsChecked) {
                Spacer(modifier = Modifier.height(4.dp))
                Text(
                    text = "센서 비활성 (탭하여 권한 요청)",
                    color = Color(0xFFFFC107),
                    fontSize = 9.sp,
                    textAlign = TextAlign.Center
                )
            }
        }
    }
}

@Composable
private fun NotificationFeedHeader() {
    Text(
        text = "알림",
        color = Color.White,
        fontWeight = FontWeight.Bold,
        fontSize = 14.sp,
        modifier = Modifier.padding(top = 8.dp, bottom = 4.dp)
    )
}

@Composable
private fun NotificationRow(
    item: WearNotification
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(vertical = 4.dp),
        onClick = {}
    ) {
        Column(
            modifier = Modifier
                .fillMaxWidth()
                .padding(8.dp)
        ) {
            Text(
                text = item.title.ifEmpty { "새 알림" },
                color = Color.White,
                fontSize = 11.sp,
                fontWeight = FontWeight.SemiBold
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = item.message,
                color = Color.White.copy(alpha = 0.88f),
                fontSize = 10.sp
            )
            Spacer(modifier = Modifier.height(2.dp))
            Text(
                text = formatTimestamp(item.timestamp),
                color = Color.White.copy(alpha = 0.7f),
                fontSize = 9.sp
            )
            Spacer(modifier = Modifier.height(4.dp))
            Button(
                onClick = {
                    scope.launch {
                        openOnPhone(context, item.id)
                    }
                },
                modifier = Modifier.fillMaxWidth(),
                colors = ButtonDefaults.buttonColors(
                    backgroundColor = Color(0xFF2196F3)
                )
            ) {
                Text(
                    text = "폰에서 보기",
                    fontSize = 10.sp,
                    color = Color.White
                )
            }
        }
    }
}

private suspend fun openOnPhone(context: android.content.Context, notificationId: String) {
    try {
        val remoteActivityHelper = RemoteActivityHelper(context)

        // Flutter 앱의 패키지명 (실제 패키지명으로 변경 필요)
        val intent = Intent(Intent.ACTION_VIEW).apply {
            // 앱 패키지명 지정
            setPackage("com.sunshinemoongit.heoby")
            // 알림 ID를 데이터로 전달
            data = Uri.parse("heoby://notification/$notificationId")
            addCategory(Intent.CATEGORY_BROWSABLE)
        }

        remoteActivityHelper.startRemoteActivity(intent).await()
    } catch (e: Exception) {
        // 에러 처리 - 폰 앱이 없거나 연결 실패
        e.printStackTrace()
    }
}

private fun formatTimestamp(timestamp: Long): String {
    if (timestamp <= 0L) return ""
    val instant = java.time.Instant.ofEpochMilli(timestamp)
    val localTime = java.time.LocalTime.ofInstant(instant, java.time.ZoneId.systemDefault())
    return "%02d:%02d".format(localTime.hour, localTime.minute)
}

@androidx.compose.ui.tooling.preview.Preview(
    device = WearDevices.SMALL_ROUND,
    showSystemUi = true
)
@Composable
private fun PreviewWearApp() {
    Heoby_androidTheme {
        WearScaffold(
            connectionState = PhoneSyncManager.ConnectionState.Connected,
            healthMetrics = HealthMetrics(
                heartRateBpm = 72,
                stepsSinceBoot = 1240,
                lastUpdatedEpochMillis = System.currentTimeMillis()
            ),
            notifications = listOf(
                WearNotification(
                    id = "demo",
                    title = "Sample notification",
                    message = "The message body from the phone appears here.",
                    timestamp = System.currentTimeMillis()
                )
            ),
            sensorsActive = true,
            permissionsChecked = true,
            onRequestPermissions = {}
        )
    }
}
