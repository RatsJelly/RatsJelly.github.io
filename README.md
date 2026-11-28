# rockcatlabs.com

The Rockcat Labs website: Trail Dash, the Trail Dash Detector, support and the privacy policy.
Served by GitHub Pages at https://ratsjelly.github.io, and at https://rockcatlabs.com once `USE_DOMAIN = True` in `tools/build.py` writes the `CNAME` file.

Pages are built from `tools/build.py` (each page carries its own CSS). To change text, edit that file, bump `SITE_VERSION`, then run:

    python3 tools/build.py

The support page reads the live tested-radios list from RatsJelly/trail-dash (`tested-radios.json`).
