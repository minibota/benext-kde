import QtQuick
import "Pulse.js" as Pulse

Canvas {
    id: chart
    required property var samples
    required property string metric
    required property color ink
    property real maximum: 0

    onSamplesChanged: requestPaint()
    onMetricChanged: requestPaint()
    onInkChanged: requestPaint()
    onMaximumChanged: requestPaint()
    onVisibleChanged: if (visible) requestPaint()

    onPaint: {
        const ctx = getContext("2d")
        ctx.clearRect(0, 0, width, height)
        const values = samples.map(point => point[metric])
        const limit = maximum || values.reduce((n, v) => Pulse.valid(v) ? Math.max(v, n) : n, 1)
        ctx.strokeStyle = ink
        ctx.lineWidth = 1.6
        ctx.beginPath()
        let connected = false
        for (let i = 0; i < values.length; ++i) {
            const v = values[i]
            if (!Pulse.valid(v)) {
                connected = false
                continue
            }
            const x = width * (60 - values.length + i) / 59
            const y = 1 + (height - 2) * (1 - Math.min(1, v / limit))
            if (connected) ctx.lineTo(x, y)
            else ctx.moveTo(x, y)
            connected = true
        }
        ctx.stroke()
    }
}
