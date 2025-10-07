@echo off
REM Simple Docker script for TalkGuest on Windows

if "%1"=="build" goto build
if "%1"=="run" goto run
goto help

:build
echo Building Docker image...
docker build -f docker/Dockerfile -t talkguest .
goto end

:run
echo Running TalkGuest...
docker run --rm -v "%cd%/data:/app/data" -v "%cd%/output:/app/output" -v "%cd%/docker/config-docker.yml:/app/config.yml" talkguest
goto end

:help
echo Usage: %~nx0 {build^|run}
echo   build - Build the Docker image
echo   run   - Run the application

:end
pause