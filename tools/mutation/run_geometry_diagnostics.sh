#!/usr/bin/env bash
# Whole-module mutation study for advisory thin-feature geometry diagnostics (#79).
source "$(dirname "$0")/lib.sh"
mutate=(src/hawa/geometry_diagnostics.py)
tests=(tests/test_geometry_diagnostics.py)
reviewed=(src/hawa/geometry_diagnostics.py tests/test_geometry_diagnostics.py)
test_args=(tests/test_geometry_diagnostics.py)
run_study "$@"
