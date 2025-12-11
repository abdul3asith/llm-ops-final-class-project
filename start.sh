#!/bin/bash
uvicorn api_local.main:app --host 0.0.0.0 --port $PORT
