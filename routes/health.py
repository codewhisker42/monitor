from flask import Blueprint, jsonify, request
from sqlalchemy import text
from extensions import db
from utils.notif import send_notif

health_bp = Blueprint("health", __name__)

@health_bp.route("/healthcheck")
def healthcheck():
    rows = db.session.execute(text("""
        SELECT id, hostname, last_check
        FROM devices
        WHERE last_check < NOW() - INTERVAL '5 minutes'
    """)).fetchall()

    if rows:
        for r in rows:
            send_notif(f"device:{r.id}", f"{r.hostname} down")
            db.session.execute(text("UPDATE services SET status='down' WHERE device_id=:id"), {"id": r.id})
            db.session.execute(text("UPDATE devices SET status='down' WHERE id=:id"), {"id": r.id})
        db.session.commit()
        return jsonify({"devices_offline": [dict(id=r.id, hostname=r.hostname) for r in rows]}), 200

    return jsonify({"message": "All devices healthy"}), 200
