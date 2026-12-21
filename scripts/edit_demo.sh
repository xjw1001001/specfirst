#!/usr/bin/env bash
# The edit loop on the pilot (std-3, PLAN.md section 13.4): three edits of the pilot's own
# vector, and one edit that no catalog alternative fits.
#
#   scripts/edit_demo.sh [FOLDER]     default build/edit-demo/cdiscpilot01
#
# Each command is what the edit-decision skill runs (.claude/skills/edit-decision): the
# decision, its new value, the reason. `--full` builds the edited vector in full as well:
# the referee of what the graph predicted (ADR-028). The demo fixes the time of its log
# lines (`--time`), so that two runs write the same bytes; an edit by a person takes the
# clock. Needs `. scripts/env.sh` and the fetch cache (`specfirst fetch`); about 5 minutes.
# Over catalog@4 nobody with a role of the catalog has confirmed the pilot's records, so each
# edit passes --allow-proposed (ADR-030, decision 7).
set -eu
here="$(dirname "$0")"
echo "edit_demo: the pilot's records are proposed (ADR-030, decision 7): each edit passes --allow-proposed"
folder="${1:-build/edit-demo/cdiscpilot01}"
if [ -e "$folder/decisions.log.jsonl" ]; then
    echo "edit_demo: $folder holds a log already; give a new folder" >&2
    exit 2
fi

# 1. The end of the treatment-emergent window.
specfirst edit cdiscpilot01 --allow-proposed --folder "$folder" --full --time 2026-12-07T00:00:01Z \
    --set ae.teae.end mod-ae-emergence '{"rule": "last_dose_plus_days", "days": 30}' \
    --reason "Treatment emergence should end 30 days after the last dose."

# 2. The age groups.
specfirst edit cdiscpilot01 --allow-proposed --folder "$folder" --full --time 2026-12-07T00:00:02Z \
    --set demo.age.groups mod-demographics '{"rule": "lt65_ge65"}' \
    --reason "Two age groups: below 65, and 65 and above."

# 3. The Total column of the adverse event summary.
specfirst edit cdiscpilot01 --allow-proposed --folder "$folder" --full --time 2026-12-07T00:00:03Z \
    --set tfl.columns.total tfl-ae-summary '{"rule": "all_arms"}' \
    --reason "The adverse event summary needs a Total column over all arms."

# 4. An edit with no catalog alternative: its fragment written by hand (section 7.6, step
# 2), flagged as custom, a proposal filed, nothing built.
specfirst edit cdiscpilot01 --allow-proposed --folder "$folder" --time 2026-12-07T00:00:04Z \
    --set ae.teae.end mod-ae-emergence '{"rule": "end_of_study"}' \
    --statement "Treatment emergence ends at the end of the study." \
    --fragment "$here/edit_demo.fragment.yaml" \
    --reason "Count events up to the end of the study as treatment-emergent."

echo "edit_demo: the page is $folder/index.html"
