#!/usr/bin/env bash
# Alat bantu Octopus Deploy untuk proyek tikus-berdasi-3d.
# Memakai REST API Octopus (butuh curl + python3).
#
# Pemakaian:
#   scripts/octopus_helper.sh check    <url> <api-key>
#   scripts/octopus_helper.sh spaces   <url> <api-key>
#   scripts/octopus_helper.sh envs     <url> <api-key> [space]
#   scripts/octopus_helper.sh projects <url> <api-key> [space]
#   scripts/octopus_helper.sh push     <url> <api-key> <file.zip> [space]
#   scripts/octopus_helper.sh release  <url> <api-key> <project> <versi> [space]
#   scripts/octopus_helper.sh deploy   <url> <api-key> <project> <versi> <environment> [space]
#
# Contoh:
#   scripts/octopus_helper.sh check https://instance.octopus.app API-xxxx
#   scripts/octopus_helper.sh deploy https://instance.octopus.app API-xxxx tikus-berdasi-3d 1.0.1 Production Default
set -euo pipefail

CMD="${1:-help}"
if [ "$CMD" = "help" ] || [ -z "$CMD" ]; then
    grep '^#' "$0" | sed 's/^# \{0,1\}//'
    exit 0
fi
URL="${1:?URL server wajib, contoh: https://instance.octopus.app}"
shift
KEY="${1:?API key wajib (diawali API-)}"
shift

api() { curl -sSf -H "X-Octopus-Apikey: $KEY" "$URL$1"; }
api_post() {
    local path="$1" body="$2"
    curl -sSf -H "X-Octopus-Apikey: $KEY" -H "Content-Type: application/json" \
        -d "$body" "$URL$path"
}

space_id() {
    local name="${1:-Default}"
    api "/api/spaces/all" | SPACE_NAME="$name" python3 -c '
import os, sys, json
d = json.load(sys.stdin)
want = os.environ["SPACE_NAME"].lower()
for s in d:
    if s["Name"].lower() == want or s["Id"].lower() == want:
        print(s["Id"]); break
else:
    print("Spaces-1")'
}

lookup_id() {  # lookup_id <json-dari-stdin> <nama> -> cetak Id
    python3 -c '
import sys, json
d = json.load(sys.stdin)
want = sys.argv[1].lower()
for item in d:
    if item.get("Slug", "").lower() == want or item["Name"].lower() == want:
        print(item["Id"]); break
else:
    raise SystemExit("ERROR: %s tidak ditemukan" % sys.argv[1])' "$1"
}

case "$CMD" in
    check)
        api "/api/users/me" | python3 -m json.tool
        ;;
    spaces)
        api "/api/spaces/all" | python3 -c '
import sys, json
[print(s["Id"], "-", s["Name"]) for s in json.load(sys.stdin)]'
        ;;
    envs)
        SP=$(space_id "${1:-Default}")
        api "/api/$SP/environments/all" | python3 -c '
import sys, json
[print(e["Id"], "-", e["Name"]) for e in json.load(sys.stdin)]'
        ;;
    projects)
        SP=$(space_id "${1:-Default}")
        api "/api/$SP/projects/all" | python3 -c '
import sys, json
[print(p["Id"], "-", p["Name"], "(slug:", p["Slug"], ")") for p in json.load(sys.stdin)]'
        ;;
    push)
        FILE="${1:?file.zip wajib}"
        SP=$(space_id "${2:-Default}")
        echo "Mengunggah $FILE ke space $SP ..."
        api "/api/$SP/packages/raw?replace=true" >/dev/null 2>&1 || true
        curl -sSf -H "X-Octopus-Apikey: $KEY" -F "file=@$FILE" \
            "$URL/api/$SP/packages/raw?replace=true" | python3 -m json.tool
        ;;
    release)
        PROJ="${1:?nama project wajib}"
        VER="${2:?versi wajib, contoh 1.0.1}"
        SP=$(space_id "${3:-Default}")
        PID=$(api "/api/$SP/projects/all" | lookup_id "$PROJ")
        echo "Membuat release $VER untuk project $PID (space $SP) ..."
        api_post "/api/$SP/projects/$PID/releases" "{\"Version\":\"$VER\"}" \
            | python3 -m json.tool
        ;;
    deploy)
        PROJ="${1:?nama project wajib}"
        VER="${2:?versi wajib}"
        ENVN="${3:?environment wajib}"
        SP=$(space_id "${4:-Default}")
        PID=$(api "/api/$SP/projects/all" | lookup_id "$PROJ")
        REL=$(api_post "/api/$SP/projects/$PID/releases" "{\"Version\":\"$VER\"}")
        RELID=$(printf '%s' "$REL" | python3 -c 'import sys,json;print(json.load(sys.stdin)["Id"])')
        ENVID=$(api "/api/$SP/environments/all" | lookup_id "$ENVN")
        echo "Men-deploy $RELID ke $ENVID ..."
        api_post "/api/$SP/deployments" \
            "{\"ReleaseId\":\"$RELID\",\"EnvironmentId\":\"$ENVID\",\"Comments\":\"deploy via octopus_helper\"}" \
            | python3 -m json.tool
        ;;
    *)
        echo "Perintah tidak dikenal: $CMD"
        exit 1
        ;;
esac
