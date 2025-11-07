package com.sunshinemoongit.heoby.heoby_android.service

import com.google.android.gms.wearable.MessageEvent
import com.google.android.gms.wearable.WearableListenerService
import com.sunshinemoongit.heoby.heoby_android.data.model.WearNotification
import com.sunshinemoongit.heoby.heoby_android.data.notifications.NotificationRepository
import com.sunshinemoongit.heoby.heoby_android.data.phone.DataLayerPaths
import org.json.JSONObject

class PhoneSyncListenerService : WearableListenerService() {

    override fun onMessageReceived(messageEvent: MessageEvent) {
        if (messageEvent.path == DataLayerPaths.PATH_NOTIFICATION) {
            handleNotification(messageEvent.data)
        } else {
            super.onMessageReceived(messageEvent)
        }
    }

    private fun handleNotification(payload: ByteArray) {
        runCatching {
            val json = JSONObject(String(payload, Charsets.UTF_8))
            val notification = WearNotification(
                id = json.optString("id", json.optString("notificationId", "")),
                title = json.optString("title"),
                message = json.optString("body"),
                timestamp = json.optLong("timestamp", System.currentTimeMillis())
            )
            NotificationRepository.upsert(notification)
        }
    }
}
