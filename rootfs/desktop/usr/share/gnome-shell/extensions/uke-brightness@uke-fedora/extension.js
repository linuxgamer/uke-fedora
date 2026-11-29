// SPDX-License-Identifier: GPL-3.0-only
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';

// Interpolate through minimum, ambient target, and maximum. The midpoint
// still follows the light sensor, and the two endpoints are always reachable.
function brightnessForPosition(position, target) {
    return position <= 0.5
        ? 2 * position * target
        : target + (2 * position - 1) * (1 - target);
}

export default class UkeBrightness extends Extension {
    enable() {
        const manager = Main.brightnessManager;
        if (!(manager?._monitorScales instanceof Map) || typeof manager._sync !== 'function')
            throw new Error('Unsupported GNOME Shell brightness manager');

        this._manager = manager;
        this._originalSync = manager._sync;
        const originalSync = this._originalSync;

        // Keep GNOME 51's scale updates, OSD, dimming and manual mode. Change
        // only the value passed to the backlight while automatic mode runs.
        this._sync = function (...args) {
            const target = this.autoBrightnessTarget;
            if (!(target >= 0 && target <= 1) || this._inhibitUpdates)
                return originalSync.apply(this, args);

            const originals = new Map();
            try {
                for (const scale of this._monitorScales.values()) {
                    const own = Object.getOwnPropertyDescriptor(scale, 'setBacklight');
                    const write = scale.setBacklight;
                    originals.set(scale, own);
                    scale.setBacklight = () => {
                        const cap = this.dimming ? this._dimmingTarget : 1;
                        write.call(scale, Math.min(cap, brightnessForPosition(scale.value, target)));
                    };
                }
                return originalSync.apply(this, args);
            } finally {
                for (const [scale, own] of originals) {
                    if (own)
                        Object.defineProperty(scale, 'setBacklight', own);
                    else
                        delete scale.setBacklight;
                }
            }
        };
        manager._sync = this._sync;
        manager._sync({showOSD: false});
    }

    disable() {
        if (this._manager?._sync === this._sync) {
            this._manager._sync = this._originalSync;
            this._manager._sync({showOSD: false});
        }
        this._manager = null;
        this._originalSync = null;
        this._sync = null;
    }
}
