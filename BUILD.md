# Offline build

    python3 src/build.py
    python3 tests/verify.py --tools "$TOOLS" --clips "$CLIPS" --pages "$PAGES"
    python3 tests/integration.py --tools "$TOOLS" --clips "$CLIPS"
    python3 tests/full56.py --tools "$TOOLS" --clips "$CLIPS"

Provide the original replication fixtures, including src56.mp4 and a56.m4a. The HTML snapshots and local media are not redistributed. Requires macOS JavaScriptCore, dash, ffprobe and FFmpeg with VideoToolbox.
