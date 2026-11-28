# Recorded demo

Builds `out/fred-demo.mp4`: a narrated walkthrough recorded against the local stack. It covers sign-up, the
demo-kit files, uploading them, every role's results, the crew approving a follow-up, the email arriving, the board pack and the track
record.

| File | What it does |
|---|---|
| `scenes.py` | Narration and on-screen caption for each scene |
| `voice.py` | Kokoro (local, voice `af_heart`) → one wav per scene + durations |
| `helper.py` | Local test inbox (SMTP :1025, viewer :8025) and the data-files page (:8025/kit) |
| `compose.demo.yml` | Points the local API's email at that inbox |
| `flow.py`, `record.py` | Playwright drives the app; Chrome screencast frames with wall-clock timestamps |
| `edit.py` | Cuts the waits, adds captions, voice, generated music (ducked under the voice), loudness-normalised |

```sh
export DOCKER_HOST=...            # rootless podman socket
docker compose -f docker-compose.yml -f deploy/demo_video/compose.demo.yml up -d
docker run -d --name fred-demo-helper --network fred_backend --network-alias fred-demo-helper -p 8025:8025 \
  -v "$PWD/demo-kit:/kit:ro,z" -v "$PWD/deploy/demo_video/helper.py:/helper.py:ro,z" \
  --entrypoint python fred-api:latest /helper.py /kit
cd deploy/demo_video
python3 voice.py /tmp/v                              # ~2 min on CPU
python3 record.py /tmp/v /tmp/rec you@example.test   # ~6 min; any unused email
python3 edit.py /tmp/v /tmp/rec out/fred-demo.mp4
```

Each run signs up a fresh local test workspace. The recording's page text is saved in `/tmp/rec/text/`, so the
narrated numbers can be checked against what was on screen.
