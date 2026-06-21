import base64
import hmac
import hashlib

SECRET_KEY = b"supersecret"

def generate_token(payload_str: str) -> str:
    # 编码 payload
    b64_payload = base64.urlsafe_b64encode(payload_str.encode()).decode().rstrip("=")
    # HMAC 签名
    signature = hmac.new(SECRET_KEY, b64_payload.encode(), hashlib.sha256).hexdigest()
    return f"{b64_payload}.{signature}"

def verify_token(token: str) -> str or None:
    try:
        b64_payload, signature = token.split(".")
        expected_sig = hmac.new(SECRET_KEY, b64_payload.encode(), hashlib.sha256).hexdigest()
        if hmac.compare_digest(expected_sig, signature):
            # 还原原始 payload
            padded = b64_payload + "=" * (-len(b64_payload) % 4)
            return base64.urlsafe_b64decode(padded.encode()).decode()
        else:
            return None
    except Exception:
        return None
