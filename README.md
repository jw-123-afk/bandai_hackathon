# ProcurePilot

ProcurePilot is a Flask web app for a Band multi-agent hackathon. It simulates an enterprise procurement approval workflow with rule-based agents and an in-memory Band collaboration layer.

No paid LLM API is required.

## Workflow

1. A user submits a procurement request.
2. A Band channel is created from the request id, such as `procurement-request-<request_id>`.
3. The request is posted to Band as structured JSON.
4. Each agent reads structured messages from Band.
5. Each agent posts a structured JSON message back to Band.
6. The Decision Agent returns `Approved`, `Rejected`, or `Need Manager Approval`.
7. The frontend displays the final decision, risk score, and Band timeline.

## Agents

- Triage Agent
- Budget Analysis Agent
- Vendor Risk Agent
- Compliance Review Agent
- Decision Agent

## Band Layer

`band_layer.py` isolates the collaboration API behind three replacement-ready methods:

```python
post_message(channel, message)
read_messages(channel)
clear_channel(channel)
```

The current implementation uses simulated in-memory channels. To connect a real Band SDK later, replace the private `_post_real_band_message`, `_read_real_band_messages`, and `_clear_real_band_channel` methods.

## Project Structure

```text
ProcurePilot/
├── app.py
├── agents.py
├── band_layer.py
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   └── style.css
└── README.md
```

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Deploy on Render

ProcurePilot is ready for Render as a Python web service.

1. Push this folder to a GitHub repository.
2. In Render, create a new Web Service from that repository.
3. Use these settings:
   - Language: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `gunicorn app:app`
4. Deploy and open the generated `onrender.com` URL.

The included `render.yaml` can also be used as a Render Blueprint.

Note: the current Band layer uses simulated in-memory messages. The workflow functions during each request, but message history resets when the Render service restarts or sleeps.
