#!/bin/bash
# Grades the final state of the application. Always writes a reward; an error is a reward of 0 with its reason in grade.json.
mkdir -p /logs/verifier
python3 /tests/run.py || true
if [ ! -s /logs/verifier/reward.txt ]; then echo 0 > /logs/verifier/reward.txt; fi
