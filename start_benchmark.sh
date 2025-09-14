#!/bin/bash

docker compose down && docker compose up -d && ./benchmark.py

