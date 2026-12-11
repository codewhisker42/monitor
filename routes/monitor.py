from flask import Blueprint, render_template, session, jsonify
from sqlalchemy import text
from extensions import db
import json

monitor_bp = Blueprint("monitor", __name__)

@monitor_bp.route("/monitor")
def monitor():
    try:
        with open("/tmp/ping_status.json") as f:
            latencies = json.load(f).get("latencies", {})
    except:
        latencies = {}

    try:
        with open("/tmp/dns_status.json") as f:
            dns_status = json.load(f)
    except:
        dns_status = {}

    rows = db.session.execute(text("""
        SELECT d.id, d.hostname, d.status, s.service_name, s.status AS service_status
        FROM devices d
        LEFT JOIN services s ON d.id = s.device_id
    """)).fetchall()

    result = {}
    for r in rows:
        if r.id not in result:
            result[r.id] = {"hostname": r.hostname, "status": r.status, "services": []}
        if r.service_name:
            result[r.id]["services"].append((r.service_name, r.service_status))

    return render_template("index.html", result=result, latencies=latencies, user=session.get("user"), dns_status=dns_status)


@monitor_bp.route("/api/status")
def api_status():
    rows = db.session.execute(text("""
        SELECT d.id, d.hostname, d.status, s.service_name, s.status AS service_status
        FROM devices d
        LEFT JOIN services s ON d.id = s.device_id
    """)).fetchall()

    result = {}
    for r in rows:
        if r.id not in result:
            result[r.id] = {"id": r.id, "hostname": r.hostname, "status": r.status, "services": []}
        if r.service_name:
            result[r.id]["services"].append({"name": r.service_name, "status": r.service_status})

    return jsonify(list(result.values()))
