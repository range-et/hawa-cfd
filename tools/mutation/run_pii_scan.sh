#!/usr/bin/env bash
# Whole-module mutation study for the repository PII and secret scan gate.
source "$(dirname "$0")/lib.sh"
mutate=(tools/check_pii.py)
source_paths=(src tools/check_pii.py)
import_roots=(tools)
tests=(tests/test_pii_scan.py)
reviewed=(tools/check_pii.py tests/test_pii_scan.py)
test_args=(tests/test_pii_scan.py)
run_study "$@"
