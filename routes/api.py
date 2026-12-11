from flask import Blueprint, request, jsonify
from sqlalchemy import text
from extensions import db
from utils.notif import send_notif

api_bp = Blueprint("api", __name__)

@api_bp.route("/addDevice", methods=["POST"])
def addDevice():
    hostname = request.headers.get("X-Hostname")
    status = request.headers.get("X-Status")

    if not hostname:
        return jsonify({"error": "Invalid headers"}), 406

    query = text("SELECT 1 FROM devices WHERE hostname = :hostname LIMIT 1")
    result = db.session.execute(query, {"hostname": hostname}).first()

    if result:
        return jsonify({"error": f"device '{hostname}' already added"}), 409

    try:
        db.session.execute(
            text("INSERT INTO devices (hostname, status) VALUES (:hostname, :status)"),
            {"hostname": hostname, "status": status}
        )
        db.session.commit()
        return jsonify({"success": "Device added successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500


@api_bp.route("/update", methods=["POST"])
def update():
    hostname = request.headers.get("X-Hostname")
    service_name = request.headers.get("X-Service")
    status = request.headers.get("X-Status")
    port = request.headers.get("X-Port")

    if not all([hostname, service_name, status]):
        return jsonify({"error": "Invalid headers"}), 406

    if not status in("up", "down", "unknown"):

        return jsonify({"error": "Invalid headers"}), 406

    if status == "down":
        send_notif(f"{hostname}:{service_name}", f"{service_name} down on {hostname}")

    try:
        device_id = db.session.execute(
            text("SELECT id FROM devices WHERE hostname = :hostname"),
            {"hostname": hostname}
        ).scalar()

        if not device_id:
            return jsonify({"error": "Device not found"}), 404

        service_known = db.session.execute(
            text("SELECT 1 FROM services WHERE device_id = :d AND service_name = :s"),
            {"d": device_id, "s": service_name}
        ).first()

        if service_known:
            db.session.execute(text("""
                UPDATE services
                SET status=:status, port=COALESCE(:port, port), last_check=NOW()
                WHERE device_id=:d AND service_name=:s
            """), {"status": status, "port": int(port) if port else None, "d": device_id, "s": service_name})
        else:
            db.session.execute(text("""
                INSERT INTO services (device_id, service_name, port, status, last_check)
                VALUES (:d, :s, :p, :status, NOW())
            """), {"d": device_id, "s": service_name, "p": int(port) if port else None, "status": status})

        db.session.execute(text("UPDATE devices SET status='up', last_check=NOW() WHERE id=:d"), {"d": device_id})
        db.session.commit()

        return jsonify({"success": f"Service {service_name} updated"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
