#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo "客服知识助手启动中：http://localhost:8000"
exec python3 app/main.py
