#!/bin/bash
set -euo pipefail
echo "Cluster status from pg-0 (if available):"
docker exec pg-0 /opt/bitnami/scripts/postgresql-repmgr/entrypoint.sh repmgr -f /opt/bitnami/repmgr/conf/repmgr.conf cluster show || true
echo "Cluster status from pg-1 (if available):"
docker exec pg-1 /opt/bitnami/scripts/postgresql-repmgr/entrypoint.sh repmgr -f /opt/bitnami/repmgr/conf/repmgr.conf cluster show || true
