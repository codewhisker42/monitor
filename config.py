
def read_env(filepath="/etc/monitor/.private"):
    config = {}
    with open(filepath, "r") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            value = value.strip().strip('"').strip("'")
            config[key.strip()] = value
    return config


config = read_env()

SECRET_KEY = config["SECRET_KEY"]
API_KEY = config["API_KEY"]
DB_URI = config["SQLALCHEMY_DATABASE_URI"]
TOTP_SECRET = config["TOTP_SECRET"]
