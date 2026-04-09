set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
PIG_DIR="$ROOT/apache_pig"
PARAMS="$PIG_DIR/params.properties"

if ! command -v pig >/dev/null 2>&1; then
  echo "Apache Pig not found. Please install Apache Pig to run these scripts."
  exit 1
fi

cat >"$PARAMS" <<EOF
INPUT_REVIEW=$ROOT/data/hotel-review.csv
INPUT_STOP=$ROOT/data/stopwords.txt
OUT_TASK1=$ROOT/output/output1
OUT_TASK2A=$ROOT/output/output2a
OUT_TASK2B=$ROOT/output/output2b
OUT_TASK2C=$ROOT/output/output2c
OUT_TASK3A=$ROOT/output/output3a
OUT_TASK3B=$ROOT/output/output3b
OUT_TASK4A=$ROOT/output/output4a
OUT_TASK4B=$ROOT/output/output4b
OUT_TASK5=$ROOT/output/output5
EOF

echo "Running as user: $(whoami)"
echo "Lab root: $ROOT"

rm -rf \
  "$ROOT/output/output1" \
  "$ROOT/output/output2a" \
  "$ROOT/output/output2b" \
  "$ROOT/output/output2c" \
  "$ROOT/output/output3a" \
  "$ROOT/output/output3b" \
  "$ROOT/output/output4a" \
  "$ROOT/output/output4b" \
  "$ROOT/output/output5"

pig -x local -param_file "$PARAMS" -f "$PIG_DIR/task1.pig"
pig -x local -param_file "$PARAMS" -f "$PIG_DIR/task2.pig"
pig -x local -param_file "$PARAMS" -f "$PIG_DIR/task3.pig"
pig -x local -param_file "$PARAMS" -f "$PIG_DIR/task4.pig"
pig -x local -param_file "$PARAMS" -f "$PIG_DIR/task5.pig"

echo "Pig outputs are under $ROOT/output/ (output1, output2a, etc.)."
