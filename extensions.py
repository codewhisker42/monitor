from flask_sqlalchemy import SQLAlchemy
from pam import pam
import pyotp
from config import TOTP_SECRET

db = SQLAlchemy()
pam_auth = pam()
TOTP = pyotp.TOTP(TOTP_SECRET)

FLAG_FILE = "/etc/monitor/.mfa-enabled"