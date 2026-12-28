#!/usr/bin/env bash
set -euo pipefail

BACKEND_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE_URL="${BASE_URL:-http://localhost:8000}"
JAR="$(mktemp)"
SERVER_LOG="$(mktemp)"
SERVER_PID=""

cleanup() {
    rm -f "$JAR" "$JAR.del"
    if [[ -n "$SERVER_PID" ]]; then
        kill "$SERVER_PID" 2>/dev/null || true
        wait "$SERVER_PID" 2>/dev/null || true
        echo "Test server stopped."
    fi
}
trap cleanup EXIT

fail() {
    echo "FAIL: $1" >&2
    exit 1
}

req() {
    local method="$1" path="$2" jar_mode="${3:-}" data="${4:-}"
    local out
    out="$(mktemp)"
    local args=(-s -o "$out" -w "%{http_code}" -X "$method" "${BASE_URL}${path}")
    if [[ "$jar_mode" == "auth" ]]; then
        args+=(-b "$JAR" -c "$JAR")
    elif [[ "$jar_mode" == "save" ]]; then
        args+=(-c "$JAR")
    fi
    if [[ -n "$data" ]]; then
        args+=(-H "Content-Type: application/json" -d "$data")
    fi
    STATUS="$(curl "${args[@]}")"
    BODY="$(cat "$out")"
    rm -f "$out"
}

expect_status() {
    local want="$1" msg="$2"
    [[ "$STATUS" == "$want" ]] || fail "$msg: expected HTTP $want, got $STATUS (body: $BODY)"
    echo "PASS [$STATUS]: $msg"
}

expect_py() {
    local expr="$1" msg="$2"
    if BODY="$BODY" python3 -c "import json, os; d = json.loads(os.environ['BODY']); assert ($expr), d"; then
        echo "PASS: $msg"
    else
        fail "$msg — unexpected body: $BODY"
    fi
}

# ---------- start server if not already running ----------
if ! curl -s -m 2 "${BASE_URL}/api/public/roadmaps" >/dev/null 2>&1; then
    echo "Starting backend server..."
    (cd "$BACKEND_DIR/src" && exec "$BACKEND_DIR/venv/bin/python" main.py) >"$SERVER_LOG" 2>&1 &
    SERVER_PID=$!
    for _ in $(seq 1 30); do
        if curl -s -m 2 "${BASE_URL}/api/public/roadmaps" >/dev/null 2>&1; then
            break
        fi
        sleep 0.5
    done
    curl -s -m 2 "${BASE_URL}/api/public/roadmaps" >/dev/null 2>&1 || {
        cat "$SERVER_LOG" >&2
        fail "Backend server failed to start"
    }
fi

LOGIN="buyer_$(date +%s)_$RANDOM"

# ---------- 1. Auth and contract checks ----------
req POST /api/progress/buy_level none '{"lid":1}'
expect_status 401 "POST /buy_level without cookie returns 401"

req POST /api/account/signup save "{\"login\":\"${LOGIN}\",\"password\":\"pass12345\",\"confirm_password\":\"pass12345\"}"
expect_status 201 "Signup creates fresh user with 0 exp_points"

req GET /api/public/profile auth
expect_status 200 "Profile endpoint works"
expect_py "d['exp_points'] == 0 and d['authorized'] is True" "Initial exp_points == 0"

req GET "/api/public/levels?rid=1"
expect_status 200 "Public /levels works"
expect_py "all('cost' in x and 'reward' in x and x['cost'] > 0 and x['reward'] > 0 for x in d)" "LevelCardSchema contains cost and reward"

req GET "/api/progress/level?lid=1" auth
expect_status 200 "Progress /level works"
expect_py "'cost' in d and 'reward' in d and 'task' in d" "LevelSchema contains cost and reward"

req GET /api/public/show_map
expect_status 200 "Public /show_map works"
expect_py "all('cost' not in lv and 'reward' not in lv for rm in d.values() for lv in rm['levels'])" "LevelPreviewSchema has NO cost and reward"

# ---------- 2. Buying rules: sequence, status, balance ----------
req POST /api/progress/buy_level auth '{"lid":99999}'
expect_status 404 "Buying nonexistent level returns 404"

req POST /api/progress/buy_level auth '{"lid":2}'
expect_status 409 "Cannot buy level 2 while level 1 is not passed (only next unlocked level)"

req POST /api/progress/buy_level auth '{"lid":1}'
expect_status 402 "Cannot buy level 1 with insufficient exp_points (0 < cost)"

# ---------- 3. Passing level for reward ----------
req POST /api/progress/check_solution auth '{"lid":1,"answer":"1 цифровая гигиена это набор правил и привычек безопасного использования устройств и интернета"}'
expect_status 200 "Passing level 1 via check_solution"
expect_py "d['is_correct'] is True" "Level 1 solution is correct"

req GET /api/public/profile auth
expect_py "d['exp_points'] == 50" "Reward +50 credited after solving level 1"

req POST /api/progress/check_solution auth '{"lid":1,"answer":"1 цифровая гигиена это набор правил и привычек безопасного использования устройств и интернета"}'
expect_status 409 "Re-solving already passed level 1 is rejected (no reward farming)"

req POST /api/progress/buy_level auth '{"lid":3}'
expect_status 409 "Cannot skip level 2 to buy level 3"

req POST /api/progress/buy_level auth '{"lid":2}'
expect_status 402 "Cannot buy level 2 yet: balance 50 < cost 80"

# ---------- 4. Buying unlocked level: pay cost, NO reward ----------
req POST /api/progress/check_solution auth '{"lid":2,"answer":"2 личные данные это фамилия имя адрес телефон паспортные данные которые нельзя передавать посторонним потому что их могут использовать злоумышленники"}'
expect_status 200 "Passing level 2 via check_solution"
expect_py "d['is_correct'] is True" "Level 2 solution is correct"

req GET /api/public/profile auth
expect_py "d['exp_points'] == 150" "Reward +100 credited after solving level 2 (50 + 100 = 150)"

req POST /api/progress/buy_level auth '{"lid":3}'
expect_status 200 "Buying unlocked level 3 succeeds"
expect_py "d['lid'] == 3 and d['beat_status'] == 'passed' and d['exp_points'] == 30" "Purchase response: lid=3, status=passed, balance = 150 - cost(120) = 30 (no reward given)"

req GET /api/public/profile auth
expect_py "d['exp_points'] == 30" "Profile confirms balance 30 (cost deducted, reward NOT credited)"

req POST /api/progress/buy_level auth '{"lid":3}'
expect_status 409 "Already bought (passed) level 3 cannot be bought again"

req POST /api/progress/buy_level auth '{"lid":4}'
expect_status 402 "Next level 4 is now unlocked and next in line (402 insufficient funds, not 409 locked)"

# ---------- cleanup test user via API ----------
curl -s -b "$JAR" -o "$JAR.del" -w "%{http_code}" -X POST "${BASE_URL}/api/account/delete_account" \
    -H "Content-Type: application/json" \
    -d "{\"login\":\"${LOGIN}\",\"password\":\"pass12345\",\"confirm_msg\":\"banana\"}" | grep -q 200 \
    || echo "Warning: test user cleanup failed"

# Clean orphan progress rows of deleted test users from local sqlite file
python3 - "$BACKEND_DIR/app.db" <<'PY'
import sqlite3, sys, pathlib
db = pathlib.Path(sys.argv[1])
if db.exists():
    conn = sqlite3.connect(db)
    conn.execute("DELETE FROM user_progress WHERE uid NOT IN (SELECT id FROM users)")
    conn.commit()
PY

echo ""
echo "ALL EXP_POINTS / BUY_LEVEL CHECKS PASSED"
