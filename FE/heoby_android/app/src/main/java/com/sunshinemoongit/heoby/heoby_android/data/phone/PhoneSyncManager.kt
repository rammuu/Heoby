package com.sunshinemoongit.heoby.heoby_android.data.phone

import android.content.Context
import com.sunshinemoongit.heoby.heoby_android.data.model.HealthMetrics
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.launch
import kotlinx.coroutines.tasks.await
import org.json.JSONObject
import com.google.android.gms.wearable.MessageClient
import com.google.android.gms.wearable.NodeClient
import com.google.android.gms.wearable.Wearable

class PhoneSyncManager(
    context: Context,
    private val scope: CoroutineScope
) {

    enum class ConnectionState {
        Connected,
        Disconnected
    }

    private val messageClient: MessageClient = Wearable.getMessageClient(context)
    private val nodeClient: NodeClient = Wearable.getNodeClient(context)

    private val phonePingListener = MessageClient.OnMessageReceivedListener { event ->
        if (event.path == DataLayerPaths.PATH_PHONE_PING) {
            _connectionState.value = ConnectionState.Connected
        }
    }

    private var listenJob: Job? = null

    private val _connectionState = MutableStateFlow(ConnectionState.Disconnected)
    val connectionState: StateFlow<ConnectionState> = _connectionState.asStateFlow()

    fun start() {
        listenJob?.cancel()
        listenJob = scope.launch(Dispatchers.IO) {
            messageClient.addListener(phonePingListener)
            refreshConnectionState()
            sendReadySignal()
        }
    }

    fun stop() {
        listenJob?.cancel()
        messageClient.removeListener(phonePingListener)
    }

    fun refreshConnectionState() {
        scope.launch(Dispatchers.IO) {
            runCatching {
                nodeClient.connectedNodes.await()
            }.onSuccess { nodes ->
                _connectionState.value = if (nodes.isNotEmpty()) {
                    ConnectionState.Connected
                } else {
                    ConnectionState.Disconnected
                }
            }.onFailure {
                _connectionState.value = ConnectionState.Disconnected
            }
        }
    }

    fun sendHealthMetrics(metrics: HealthMetrics) {
        scope.launch(Dispatchers.IO) {
            val payload = JSONObject().apply {
                metrics.heartRateBpm?.let { put("heartRateBpm", it) }
                metrics.stepsSinceBoot?.let { put("steps", it) }
                put("timestamp", metrics.lastUpdatedEpochMillis)
            }.toString().encodeToByteArray()

            sendPayloadToAllNodes(DataLayerPaths.PATH_HEALTH_METRICS, payload)
        }
    }

    private fun sendReadySignal() {
        scope.launch(Dispatchers.IO) {
            sendPayloadToAllNodes(DataLayerPaths.PATH_WATCH_READY, ByteArray(0))
        }
    }

    private suspend fun sendPayloadToAllNodes(path: String, payload: ByteArray) {
        val nodes = runCatching { nodeClient.connectedNodes.await() }.getOrNull().orEmpty()
        if (nodes.isEmpty()) {
            _connectionState.value = ConnectionState.Disconnected
            return
        }

        nodes.forEach { node ->
            runCatching {
                messageClient.sendMessage(node.id, path, payload).await()
            }.onSuccess {
                _connectionState.value = ConnectionState.Connected
            }.onFailure {
                _connectionState.value = ConnectionState.Disconnected
            }
        }
    }
}

