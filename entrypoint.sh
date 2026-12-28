#!/bin/sh
set -e

python criar_tabelas.py

exec "$@"
