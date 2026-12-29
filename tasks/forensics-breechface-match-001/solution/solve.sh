#!/bin/sh
set -eu
WS="${VLE_WORKSPACE_DIR:-/workspace}"
cat << 'EOF' > "$WS/answer.json"
{
  "Q01": "R03",
  "Q02": "R02",
  "Q03": "R09",
  "Q04": "R05",
  "Q05": "R01",
  "Q06": "R07",
  "Q07": "R08",
  "Q08": "R04",
  "Q09": "R10",
  "Q10": "R06"
}
EOF
