// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <QObject>

namespace KDecoration3 { class DecoratedWindow; }

class BeNextTelemetry final : public QObject
{
    Q_OBJECT
public:
    explicit BeNextTelemetry(KDecoration3::DecoratedWindow *window, QObject *parent);
    ~BeNextTelemetry() override;
    bool focusMode() const;
    bool audio() const;
    bool muted() const;
    void toggleMute();
    // -1 hidden, -2 indeterminate, -3 success, -4 error, 0..100 measured
    int progress() const;

Q_SIGNALS:
    void changed();

private:
    struct State;
    State *d;
};
