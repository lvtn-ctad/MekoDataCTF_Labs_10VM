"""Encrypted document transport with support for legacy clients."""
import hashlib
import hmac
import secrets

try:
    from Crypto.Cipher import AES
    from Crypto.Util.Padding import pad, unpad
except ModuleNotFoundError:
    from Cryptodome.Cipher import AES
    from Cryptodome.Util.Padding import pad, unpad

OPERATIONS = ['targets', 'ciphertext', 'encrypt', 'decrypt']
BLOCK_SIZE = 16


def _mac(service, record, payload):
    key = bytes.fromhex(service.keys['mac'])
    data = record.encode() + b'\0' + payload
    return hmac.new(key, data, hashlib.sha256).hexdigest()


def _failure_label(service, record, channel):
    key = bytes.fromhex(service.keys['mac'])
    data = b'document-status-v2\0' + record.encode() + b'\0' + bytes([channel])
    return 'fault_' + hmac.new(key, data, hashlib.sha256).hexdigest()[:10]


def seal(service, plain, record):
    iv = secrets.token_bytes(BLOCK_SIZE)
    cipher = AES.new(bytes.fromhex(service.keys['aes']), AES.MODE_CBC, iv)
    payload = iv + cipher.encrypt(pad(plain, BLOCK_SIZE))
    return {'ciphertext': payload.hex(), 'tag': _mac(service, record, payload)}


def _open(service, record, req):
    payload = bytes.fromhex(req['ciphertext'])
    if len(payload) < 2 * BLOCK_SIZE or len(payload) > 1024:
        raise ValueError('length')
    if len(payload) % BLOCK_SIZE:
        raise ValueError('alignment')

    supplied_tag = req.get('tag')
    if supplied_tag:
        if not isinstance(supplied_tag, str) or not hmac.compare_digest(
                supplied_tag, _mac(service, record, payload)):
            raise ValueError('tag')

    cipher = AES.new(bytes.fromhex(service.keys['aes']), AES.MODE_CBC,
                     payload[:BLOCK_SIZE])
    return unpad(cipher.decrypt(payload[BLOCK_SIZE:]), BLOCK_SIZE)


def dispatch(service, op, req):
    record = req.get('record', 'public')
    if not isinstance(record, str) or len(record) > 100:
        raise ValueError('record')

    if op == 'ciphertext':
        return {'ok': True, **seal(service, service.flag(record).encode(), record)}
    if op == 'encrypt':
        message = req['message']
        if not isinstance(message, str) or len(message) > 256:
            raise ValueError('message')
        return {'ok': True, **seal(service, b'public:' + message.encode(), record)}
    if op == 'decrypt':
        try:
            plain = _open(service, record, req)
        except (ValueError, KeyError, TypeError):
            return {'ok': False, 'error': _failure_label(service, record, 1)}
        if not plain.startswith(b'public:'):
            return {'ok': False, 'error': _failure_label(service, record, 2)}
        return {'ok': True, 'message': 'valid document'}
    return None
