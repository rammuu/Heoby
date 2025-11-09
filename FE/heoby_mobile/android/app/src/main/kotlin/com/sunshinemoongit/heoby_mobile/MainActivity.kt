package com.sunshinemoongit.heoby_mobile

import android.os.Bundle
import android.util.Log
import com.google.android.gms.wearable.Wearable
import com.google.android.gms.wearable.MessageClient
import io.flutter.embedding.android.FlutterActivity
import io.flutter.plugin.common.MethodChannel
import org.json.JSONObject

class MainActivity : FlutterActivity() {
    private val TAG = "MainActivity"
    private val CHANNEL = "com.sunshinemoongit.heoby_mobile/wearable"
    private val PATH_NOTIFICATION = "/phone/notification"

    private lateinit var messageClient: MessageClient

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        messageClient = Wearable.getMessageClient(this)
        Log.d(TAG, "MainActivity created, MessageClient initialized")

        flutterEngine?.dartExecutor?.binaryMessenger?.let { messenger ->
            MethodChannel(messenger, CHANNEL).setMethodCallHandler { call, result ->
                when (call.method) {
                    "sendNotificationToWatch" -> {
                        val title = call.argument<String>("title") ?: ""
                        val body = call.argument<String>("body") ?: ""
                        val notificationId = call.argument<String>("notificationId") ?: ""

                        Log.d(TAG, "Received sendNotificationToWatch call: title=$title, body=$body")
                        sendNotificationToWatch(title, body, notificationId)
                        result.success(true)
                    }
                    else -> result.notImplemented()
                }
            }
        }
    }

    private fun sendNotificationToWatch(title: String, body: String, notificationId: String) {
        val json = JSONObject().apply {
            put("title", title)
            put("body", body)
            put("notificationId", notificationId)
            put("timestamp", System.currentTimeMillis())
        }

        val payload = json.toString().toByteArray(Charsets.UTF_8)
        Log.d(TAG, "Prepared notification payload: ${json.toString()}")

        Wearable.getNodeClient(this).connectedNodes.addOnSuccessListener { nodes ->
            Log.d(TAG, "Connected nodes count: ${nodes.size}")
            if (nodes.isEmpty()) {
                Log.w(TAG, "No connected wearable devices found!")
            }
            nodes.forEach { node ->
                Log.d(TAG, "Sending message to node: ${node.displayName} (${node.id})")
                messageClient.sendMessage(node.id, PATH_NOTIFICATION, payload)
                    .addOnSuccessListener {
                        Log.d(TAG, "Message sent successfully to ${node.displayName}")
                    }
                    .addOnFailureListener { e ->
                        Log.e(TAG, "Failed to send message to ${node.displayName}: ${e.message}")
                    }
            }
        }.addOnFailureListener { e ->
            Log.e(TAG, "Failed to get connected nodes: ${e.message}")
        }
    }
}
