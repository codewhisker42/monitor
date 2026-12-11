from flask import Blueprint, render_template, session, redirect, url_for, request, send_file
from extensions import FLAG_FILE, TOTP
from utils.auth import check_auth
import pyotp, qrcode, io, os

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/mfa-setup")
def mfa_setup():
    if not session.get("pending_user"):
        return redirect(url_for("auth.login"))

    if os.path.exists(FLAG_FILE):
        session["error"] = "MFA already enabled."
        return redirect(url_for("auth.login"))

    uri = TOTP.provisioning_uri(
        f"{session['pending_user']}@localhost",
        issuer_name="MonitorDashboard"
    )

    img = qrcode.make(uri)
    buffer = io.BytesIO()
    img.save(buffer, "PNG")
    buffer.seek(0)

    with open(FLAG_FILE, "w") as f:
        f.write("enabled\n")

    return send_file(buffer, mimetype="image/png")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    error = session.pop("error", None)

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        otp = request.form.get("otp")

        if check_auth(username, password):
            if not os.path.exists(FLAG_FILE):
                session["pending_user"] = username
                return redirect(url_for("mfa_setup"))

            if not otp:
                return render_template("login.html", error="Veuillez entrer le code OTP")

            if TOTP.verify(otp):
                session["user"] = username
                session.pop("pending_user", None)
                return redirect(url_for("monitor.monitor"))
            else:
                return render_template("login.html", error="Invalid token")
        else:
            return render_template("login.html", error="Invalid credentials")

    return render_template("login.html", error=error)
