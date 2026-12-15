# Jarvis Assistant

A small, dependency-free assistant with a terminal bot and a web chat interface.

## Run in the terminal

```bash
python3 jarvis.py
```

## Run the web app locally

```bash
python3 app.py
```

Open `http://localhost:10000` in a browser. The service uses Render's `PORT`
environment variable when deployed.

## Try

- `hello`
- `time`
- `date`
- `calculate 12 * 5 + 3`
- `research solar energy`
- `joke`
- `echo hello`
- `help`
- `exit`

Research searches English Wikipedia and returns up to three short article
introductions with source links. It requires an internet connection and no API
key.

## Test

```bash
python3 -m unittest
```

## Deploy on Render

This repository includes a `render.yaml` Blueprint. In Render, choose **New**
→ **Blueprint**, connect `princeuntouchable01/Jarvis`, and apply the Blueprint.
Render builds and starts the web service from the included configuration. After
deployment, open the service URL to use the chat page. The `/healthz` endpoint
is used for health checks. Research requires outbound internet access to
Wikipedia.
