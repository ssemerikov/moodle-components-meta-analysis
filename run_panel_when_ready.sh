#!/bin/bash
# Retries the synthetic coder panel until the Ollama cloud quota allows it to finish.
cd "$(dirname "$0")"
for attempt in $(seq 1 40); do
  echo "=== attempt $attempt at $(date +%H:%M:%S) ==="
  python3 synthetic_coders.py 2>&1 | tail -6
  if python3 -c "
import json,sys
try: d=json.load(open('out/synthetic_coding.json'))
except Exception: sys.exit(1)
L={'Information','Resources','Activities','Communication','Assessment','AcademicPerformance','Engagement','Satisfaction','NotMappable'}
n=sum(1 for k in d for v in d[k].values() if v in L)
print(f'  valid answers so far: {n}/336', file=sys.stderr)
sys.exit(0 if n>=336 else 1)
"; then echo "PANEL COMPLETE"; python3 analyse_agreement.py; exit 0; fi
  sleep 600
done
echo "gave up after 40 attempts"
