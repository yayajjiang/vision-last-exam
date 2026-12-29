#!/bin/sh
set -eu
WS="${VLE_WORKSPACE_DIR:-/workspace}"
printf '%s\n' '["U02", "U09", "U03", "U07", "U08", "U06", "U05", "U10", "U01", "U12", "U04", "U11"]' > "$WS/answer.json"
