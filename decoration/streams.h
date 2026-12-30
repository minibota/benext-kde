// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <QJsonArray>
#include <QJsonObject>
#include <QSet>
#include <QStringList>

namespace BeNext {
struct Stream {
    int index;
    bool muted;
    bool operator==(const Stream &) const = default;
};

inline QString applicationKey(QString name)
{
    name = name.toLower();
    if (name.endsWith(".desktop"))
        name.chop(8);
    return name.section('/', -1).section('.', -1);
}

// The PulseAudio compatibility server also publishes native PipeWire playback
// streams. Match by process first, then by exact application identity for web
// browsers and other apps using a separate audio process.
inline QList<Stream> playback(const QJsonArray &inputs, int pid, const QSet<QString> &apps)
{
    QList<Stream> direct, related;
    for (const auto &entry : inputs) {
        const auto input = entry.toObject();
        const int index = input["index"].toInt(-1);
        if (index < 0 || input["corked"].toBool() || !input["mute"].isBool())
            continue;
        const auto props = input["properties"].toObject();
        if (props["media.role"].toString() == "event")
            continue;
        const Stream stream{index, input["mute"].toBool()};
        if (pid > 0 && props["application.process.id"].toVariant().toInt() == pid) {
            direct.append(stream);
            continue;
        }
        for (auto field : {"application.id", "application.process.binary", "application.name"}) {
            const QString key = applicationKey(props[field].toString());
            if (!key.isEmpty() && apps.contains(key)) {
                related.append(stream);
                break;
            }
        }
    }
    return direct.isEmpty() ? related : direct;
}
}
