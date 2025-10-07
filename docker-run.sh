#!/bin/bash

# Simple Docker script for TalkGuest

case "$1" in
    "build")
        echo "Building Docker image..."
        docker build -f docker/Dockerfile -t talkguest .
        ;;
    "run")
        echo "Running TalkGuest..."
        docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" -v "$(pwd)/docker/config-docker.yml:/app/config.yml" talkguest
        ;;
    *)
        echo "Usage: $0 {build|run}"
        echo "  build - Build the Docker image"
        echo "  run   - Run the application"
        ;;
esac