#!/bin/bash
set -euo pipefail
echo "===> Simulating failure: stopping primary (pg-0)"
docker-compose stop pg-0
echo "===> Waiting 10 seconds for cluster to react..."
sleep 10
echo "===> Show repmgr cluster status (each container may show roles):"
docker exec pg-1 /opt/bitnami/scripts/postgresql-repmgr/entrypoint.sh repmgr -f /opt/bitnami/repmgr/conf/repmgr.conf cluster show || true
echo "===> If standby was NOT auto-promoted, promoting standby manually now..."
docker exec pg-1 /opt/bitnami/scripts/postgresql-repmgr/entrypoint.sh repmgr -f /opt/bitnami/repmgr/conf/repmgr.conf standby promote || true
echo "===> Final cluster status:"
docker exec pg-1 /opt/bitnami/scripts/postgresql-repmgr/entrypoint.sh repmgr -f /opt/bitnami/repmgr/conf/repmgr.conf cluster show || true
echo "Done."
