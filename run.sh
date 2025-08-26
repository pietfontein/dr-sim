#!/bin/bash
set -euo pipefail
docker-compose up -d
echo "Services started. Give the DB nodes ~30s to initialize, then try:",
echo "  curl http://localhost:5000/"
