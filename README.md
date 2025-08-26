DR Simulation: PostgreSQL streaming replication + repmgr (Docker Compose)
----------------------------------------------------------------------
This project spins up a two-node PostgreSQL cluster using Bitnami's
postgresql-repmgr image, plus a tiny Flask app that automatically
detects the primary and reads/writes to it. The repo includes scripts
to simulate a primary failure and to promote the standby.

Quick start (tested locally):
  1. Install Docker & Docker Compose.
  2. In this folder run: docker-compose up -d
  3. Wait ~30-60s for the DB cluster to initialize.
  4. Try the app:
       curl http://localhost:5000/            # shows detected primary
       curl http://localhost:5000/write       # inserts a row on primary
       curl http://localhost:5000/read        # reads recent rows
  5. Simulate failover (in another terminal):
       ./simulate-failover.sh
     The script stops the primary container and attempts to promote the standby.
     Check cluster status with:
       ./check-cluster.sh

Files in this archive:
  - docker-compose.yml         : cluster definition (bitnami/postgresql-repmgr)
  - app/Dockerfile             : Flask app image
  - app/requirements.txt
  - app/app.py                 : tiny app that auto-detects primary
  - simulate-failover.sh       : script to simulate primary failure + promote standby
  - check-cluster.sh           : shows repmgr cluster status
  - run.sh                     : helper to bring everything up (docker-compose up -d)

Notes & learning objectives:
  - Uses Bitnami's postgresql-repmgr image which bundles repmgr (helps manage failover).
  - Demonstrates manual and (where configured) automatic failover with repmgr.
  - The app detects which node is primary by calling pg_is_in_recovery(); this avoids
    hard-coding the current primary and simulates how clients can re-find the primary after failover.
