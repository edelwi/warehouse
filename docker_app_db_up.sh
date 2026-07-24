#!/bin/sh
docker compose \
    -f docker-compose.yml \
    -f infra/docker-compose.db.yml up