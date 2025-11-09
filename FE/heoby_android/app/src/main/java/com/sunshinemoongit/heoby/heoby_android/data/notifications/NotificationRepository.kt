package com.sunshinemoongit.heoby.heoby_android.data.notifications

import com.sunshinemoongit.heoby.heoby_android.data.model.WearNotification
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.update

object NotificationRepository {
    private val _notifications = MutableStateFlow<List<WearNotification>>(emptyList())
    val notifications: StateFlow<List<WearNotification>> = _notifications.asStateFlow()

    fun upsert(notification: WearNotification) {
        _notifications.update { current ->
            val mutable = current.toMutableList()
            val index = mutable.indexOfFirst { it.id == notification.id }
            if (index >= 0) {
                mutable[index] = notification
            } else {
                mutable.add(0, notification)
            }
            mutable
        }
    }
}

