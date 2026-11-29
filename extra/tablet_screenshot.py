# SPDX-License-Identifier: GPL-3.0-only
"""Capture the signed-in tablet desktop through the screenshot portal."""

import json
import os
from pathlib import Path
import subprocess


MAX_PNG_BYTES = 16 * 1024 * 1024
PORTAL_CAPTURE = r"""
const {Gio, GLib} = imports.gi;
const portal = 'org.freedesktop.portal.Desktop';
const endpoint = '/org/freedesktop/portal/desktop';
const request = 'org.freedesktop.portal.Request';
const bus = Gio.bus_get_sync(Gio.BusType.SESSION, null);
const token = 'uke_' + GLib.uuid_string_random().replaceAll('-', '');
const sender = bus.get_unique_name().slice(1).replaceAll('.', '_');
const path = `${endpoint}/request/${sender}/${token}`;
const loop = GLib.MainLoop.new(null, false);
let response;
const subscription = bus.signal_subscribe(portal, request, 'Response', path, null,
    Gio.DBusSignalFlags.NONE, (_bus, _sender, _path, _interface, _signal, values) => {
        response = values.deep_unpack();
        loop.quit();
    });

try {
    const options = {
        handle_token: new GLib.Variant('s', token),
        interactive: new GLib.Variant('b', false),
    };
    const [receivedPath] = bus.call_sync(portal, endpoint, 'org.freedesktop.portal.Screenshot',
        'Screenshot', new GLib.Variant('(sa{sv})', ['', options]), new GLib.VariantType('(o)'),
        Gio.DBusCallFlags.NONE, 10000, null).deep_unpack();
    if (receivedPath !== path)
        throw new Error('The desktop returned an unexpected screenshot request path.');

    const timeout = GLib.timeout_add(GLib.PRIORITY_DEFAULT, 55000, () => {
        loop.quit();
        return GLib.SOURCE_REMOVE;
    });
    if (!response)
        loop.run();
    if (response)
        GLib.source_remove(timeout);
    else {
        bus.call_sync(portal, path, request, 'Close', null, null, Gio.DBusCallFlags.NONE, 3000, null);
        throw new Error('Screenshot timed out. Approve the prompt on the tablet and retry.');
    }
    const [status, result] = response;
    if (status !== 0 || !result.uri)
        throw new Error(status === 1 ? 'Screenshot canceled on the tablet.' : 'The desktop portal could not capture the screen.');

    const file = Gio.File.new_for_uri(result.uri.deep_unpack());
    if (!file.is_native() || file.query_info('standard::size', Gio.FileQueryInfoFlags.NONE, null).get_size() > MAX_PNG_BYTES)
        throw new Error('The screenshot must be a local file of at most 16 MiB.');
    const [, data] = file.load_contents(null);
    if (data.length > MAX_PNG_BYTES)
        throw new Error('The screenshot exceeds 16 MiB.');
    print(JSON.stringify({png: GLib.base64_encode(data)}));
} catch (error) {
    print(JSON.stringify({error: error.message}));
} finally {
    bus.signal_unsubscribe(subscription);
}
"""


def capture():
    session = subprocess.check_output(
        ["loginctl", "show-seat", "seat0", "--property=ActiveSession", "--value"],
        text=True, timeout=5,
    ).strip()
    if not session:
        raise ValueError("Sign in to the tablet desktop before taking a screenshot.")
    details = subprocess.check_output(
        ["loginctl", "show-session", session, "-p", "User", "-p", "Type", "-p", "Class"],
        text=True, timeout=5,
    )
    properties = dict(line.split("=", 1) for line in details.splitlines())
    uid = os.getuid()
    if (properties.get("User") != str(uid) or properties.get("Class") != "user"
            or properties.get("Type") not in {"wayland", "x11"}):
        raise ValueError("Use the same Fedora account as the active tablet desktop.")
    runtime = Path(f"/run/user/{uid}")
    if not (runtime / "bus").is_socket():
        raise ValueError("The tablet desktop session bus is unavailable.")
    env = dict(os.environ, XDG_RUNTIME_DIR=str(runtime), DBUS_SESSION_BUS_ADDRESS=f"unix:path={runtime}/bus")
    try:
        result = subprocess.run(["gjs", "-c", f"const MAX_PNG_BYTES = {MAX_PNG_BYTES};\n{PORTAL_CAPTURE}"],
                                env=env, text=True, capture_output=True, timeout=75)
    except FileNotFoundError as error:
        raise ValueError("Tablet screenshots require the Fedora gjs package.") from error
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Could not contact the desktop screenshot portal.")
    return json.loads(result.stdout)


if __name__ == "__main__":
    try:
        print(json.dumps(capture()))
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as error:
        print(json.dumps({"error": str(error)}))
