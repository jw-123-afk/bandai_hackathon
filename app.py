from __future__ import annotations

from uuid import uuid4

from flask import Flask, render_template, request

from agents import run_procurement_agents
from band_layer import BandLayer


app = Flask(__name__)
band = BandLayer(mode="simulated")


def build_request_data(form) -> dict:
    return {
        "department": form.get("department", "").strip(),
        "item_name": form.get("item_name", "").strip(),
        "category": form.get("category", "Hardware"),
        "amount": float(form.get("amount", 0) or 0),
        "department_budget": float(form.get("department_budget", 0) or 0),
        "vendor_name": form.get("vendor_name", "").strip(),
        "vendor_status": form.get("vendor_status", "approved"),
        "vendor_country": form.get("vendor_country", "").strip() or "unknown",
        "business_justification": form.get("business_justification", "").strip(),
        "quote_attached": form.get("quote_attached", "no"),
    }


def create_band_channel(request_id: str) -> str:
    return f"procurement-request-{request_id}"


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    request_data = None
    request_id = None
    channel = None
    timeline = []

    if request.method == "POST":
        request_id = str(uuid4())
        channel = create_band_channel(request_id)
        request_data = build_request_data(request.form)
        band.clear_channel(channel)
        band.post_message(
            channel,
            {
                "agent": "ProcurePilot",
                "type": "request.submitted",
                "payload": {
                    "request_id": request_id,
                    "request": request_data,
                },
            },
        )
        final_message = run_procurement_agents(band, channel, request_data)
        result = final_message["payload"]
        timeline = band.read_messages(channel)

    return render_template(
        "index.html",
        request_id=request_id,
        channel=channel,
        request_data=request_data,
        result=result,
        timeline=timeline,
    )


if __name__ == "__main__":
    app.run(debug=True)
