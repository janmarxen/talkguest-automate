# Docker Setup for TalkGuest

This directory contains all Docker-related files for the TalkGuest automation tool.

## Files

- **`Dockerfile`** - Main Docker image definition (Python 3.11 + dependencies)
- **`Dockerfile.ubuntu`** - Alternative Ubuntu-based Dockerfile  
- **`config-docker.yml`** - Docker-compatible configuration with relative paths
- **`requirements.txt`** - Python dependencies for the Docker image

## Usage

From the project root directory:

### Linux/macOS
```bash
# Build the image
./docker-run.sh build

# Run the application
./docker-run.sh run
```

### Windows
```cmd
# Build the image
docker-run.bat build

# Run the application  
docker-run.bat run
```

### Manual Commands
```bash
# Build
docker build -f docker/Dockerfile -t talkguest .

# Run
docker run --rm \
  -v "$(pwd)/data:/app/data" \
  -v "$(pwd)/output:/app/output" \
  -v "$(pwd)/docker/config-docker.yml:/app/config.yml" \
  talkguest
```

## Volume Mounts

- `./data` → `/app/data` (input files)
- `./output` → `/app/output` (generated reports)  
- `./docker/config-docker.yml` → `/app/config.yml` (configuration)

## Configuration

The `config-docker.yml` uses relative paths suitable for the container environment:
- `data/` instead of absolute host paths
- `output/` for generated reports