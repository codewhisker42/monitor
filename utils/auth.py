from extensions import pam_auth
from config import API_KEY

def check_auth(username, password):
    """Auth PAM pour l’unique utilisateur 'loulax'."""
    if username != "loulax":
        return False
    return pam_auth.authenticate(username, password)

def require_key(request):
    """Vérifie la clé API machine."""
    return request.headers.get("X-API-Key") == API_KEY