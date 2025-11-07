package com.sunshinemoongit.heoby.heoby_android.data.health

import android.content.Context
import android.hardware.Sensor
import android.hardware.SensorEvent
import android.hardware.SensorEventListener
import android.hardware.SensorManager
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.launch
import com.sunshinemoongit.heoby.heoby_android.data.model.HealthMetrics
import com.sunshinemoongit.heoby.heoby_android.data.phone.PhoneSyncManager

class HealthDataCollector(
    private val context: Context,
    private val phoneSyncManager: PhoneSyncManager,
    private val scope: CoroutineScope
) : SensorEventListener {

    private val sensorManager: SensorManager =
        context.getSystemService(Context.SENSOR_SERVICE) as SensorManager
    private val heartRateSensor: Sensor? = sensorManager.getDefaultSensor(Sensor.TYPE_HEART_RATE)
    private val stepCounterSensor: Sensor? =
        sensorManager.getDefaultSensor(Sensor.TYPE_STEP_COUNTER)

    private var baseStepValue: Float? = null
    private var isCollecting = false

    fun start() {
        if (isCollecting) return
        isCollecting = true

        heartRateSensor?.let {
            sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_NORMAL)
        }

        stepCounterSensor?.let {
            sensorManager.registerListener(this, it, SensorManager.SENSOR_DELAY_NORMAL)
        }
    }

    fun stop() {
        if (!isCollecting) return
        sensorManager.unregisterListener(this)
        isCollecting = false
    }

    override fun onSensorChanged(event: SensorEvent?) {
        if (event == null) return
        val timestamp = System.currentTimeMillis()

        when (event.sensor.type) {
            Sensor.TYPE_HEART_RATE -> {
                val bpm = event.values.firstOrNull()?.toInt()
                val currentMetrics = HealthMetricsRepository.metrics.value
                val updated = currentMetrics.copy(
                    heartRateBpm = bpm,
                    lastUpdatedEpochMillis = timestamp
                )
                dispatchMetrics(updated)
            }

            Sensor.TYPE_STEP_COUNTER -> {
                if (baseStepValue == null) {
                    baseStepValue = event.values.firstOrNull()
                }
                val steps = event.values.firstOrNull()?.let { value ->
                    val base = baseStepValue ?: value
                    (value - base).toInt().coerceAtLeast(0)
                }

                val currentMetrics = HealthMetricsRepository.metrics.value
                val updated = currentMetrics.copy(
                    stepsSinceBoot = steps,
                    lastUpdatedEpochMillis = timestamp
                )
                dispatchMetrics(updated)
            }
        }
    }

    override fun onAccuracyChanged(sensor: Sensor?, accuracy: Int) {
        // no-op
    }

    private fun dispatchMetrics(metrics: HealthMetrics) {
        HealthMetricsRepository.update(metrics)
        scope.launch(Dispatchers.Default) {
            phoneSyncManager.sendHealthMetrics(metrics)
        }
    }
}

