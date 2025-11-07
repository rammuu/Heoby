package com.sunshinemoongit.heoby.heoby_android.presentation

import android.app.Application
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import com.sunshinemoongit.heoby.heoby_android.data.health.HealthDataCollector
import com.sunshinemoongit.heoby.heoby_android.data.health.HealthMetricsRepository
import com.sunshinemoongit.heoby.heoby_android.data.notifications.NotificationRepository
import com.sunshinemoongit.heoby.heoby_android.data.phone.PhoneSyncManager
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

class MainViewModel(application: Application) : AndroidViewModel(application) {

    private val phoneSyncManager = PhoneSyncManager(application, viewModelScope)
    private val healthDataCollector =
        HealthDataCollector(application, phoneSyncManager, viewModelScope)

    val notifications = NotificationRepository.notifications
    val healthMetrics = HealthMetricsRepository.metrics
    val connectionState = phoneSyncManager.connectionState

    private val _sensorsActive = MutableStateFlow(false)
    val sensorsActive: StateFlow<Boolean> = _sensorsActive.asStateFlow()

    init {
        phoneSyncManager.start()
    }

    fun onSensorsPermissionResult(granted: Boolean) {
        if (granted) {
            healthDataCollector.start()
            _sensorsActive.value = true
        } else {
            healthDataCollector.stop()
            _sensorsActive.value = false
        }
    }

    override fun onCleared() {
        super.onCleared()
        healthDataCollector.stop()
        phoneSyncManager.stop()
    }
}

