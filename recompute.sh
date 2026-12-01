#!/usr/bin/env bash
# Recompute the tables and counts of the final corpus.
# The final data files are laid over a copy of code/rebuild in a work directory
# (default: code/final/work; override with WORK=/some/dir).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../.." && pwd)"
export WORK="${WORK:-$HERE/work}"
mkdir -p "$WORK/code/search" "$WORK/latex/tables"
cp -r "$ROOT/code/rebuild" "$ROOT/code/inputs" "$WORK/code/"
cp "$ROOT/code/search/qac_merged.csv" "$WORK/code/search/"
for f in contributions_all.csv system_form.tsv defense_origin.tsv exec_defense_stage.tsv operator_class.tsv vuln_detection_targets.tsv field_overrides.tsv; do
  cp "$HERE/data/$f" "$WORK/code/rebuild/"
done
python3 -I "$HERE/scripts/term_filters.py" "$ROOT" "$WORK"   # Phase 2 and 3 counts with the extended title terms
python3 "$WORK/code/rebuild/gen_rq4.py"            # evidence tables (Section 6)
python3 "$HERE/scripts/sensitivity_groups.py"      # comparison with coded works outside the corpus (Table 9)
python3 "$HERE/scripts/build_corpus.py"            # list of the included works -> $WORK/final_corpus.csv
python3 "$HERE/scripts/agreement.py"               # agreement statistics (Section 2.4)
python3 "$HERE/scripts/insight_counts.py"          # counts behind Sections 6 and 7
echo "tables written to $WORK/latex/tables"
