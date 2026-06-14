# MicroPython frozen module manifest for HELTEC_TRACKER_V2
# SPDX-FileCopyrightText: 2026 Gerrie de Jager
# SPDX-License-Identifier: MIT

# No frozen modules are required by default; the application is copied to the
# filesystem with mpremote.  If you want to freeze the bring-up app into the
# firmware image, add:
#   freeze("../../src")
# below, but note that this will prevent easy in-field updates.

include("$(PORT_DIR)/boards/manifest.py")
