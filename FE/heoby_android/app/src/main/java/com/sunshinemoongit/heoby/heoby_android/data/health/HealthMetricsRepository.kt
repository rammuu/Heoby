package com.sunshinemoongit.heoby.heoby_android.data.health

import com.sunshinemoongit.heoby.heoby_android.data.model.HealthMetrics
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

object HealthMetricsRepository {
    private val _metrics = MutableStateFlow(
        HealthMetrics(
            heartRateBpm = null,
            stepsSinceBoot = null,
            lastUpdatedEpochMillis = 0L
        )
    )

    val metrics: StateFlow<HealthMetrics> = _metrics.asStateFlow()

    fun update(metrics: HealthMetrics) {
        _metrics.value = metrics
    }
}

