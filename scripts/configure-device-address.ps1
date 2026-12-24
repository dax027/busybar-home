# Shared by the foreground and Windows sign-in launchers for this installation.
# An explicit environment override always wins. This script does not contact the device.
if (-not $env:BUSYBAR_DEVICE_ADDRESS) {
    $env:BUSYBAR_DEVICE_ADDRESS = "10.0.4.20"
}
