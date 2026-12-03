"""Signing requests for short-lived document approvals."""
import hashlib
import hmac

from protocol import N, pack_point, sign, verify

OPERATIONS = ['targets', 'pubkey', 'sign', 'unlock']
MAX_MESSAGE = 256


def _routing_context(message):
    request_id = message.encode('utf-8')[:24].lower()
    return hashlib.sha256(request_id).digest()


def _signing_context(service, message):
    family = _routing_context(message)
    secret = int(service.nonce).to_bytes(32, 'big')
    payload = b'ecdsa-context-v2\0' + family
    scalar = hmac.new(secret, payload, hashlib.sha256).digest()
    return int.from_bytes(scalar, 'big') % (N - 1) + 1


def _message_to_sign(req):
    message = req['message']
    if not isinstance(message, str) or len(message) > MAX_MESSAGE:
        raise ValueError('message')
    if message.startswith('unlock:'):
        return None
    return message


def dispatch(service, op, req):
    if op == 'pubkey':
        return {'ok': True, 'Q': pack_point(service.public), 'n': format(N, 'x')}

    if op == 'sign':
        message = _message_to_sign(req)
        if message is None:
            return {'ok': False, 'error': 'forbidden_message'}
        signature = sign(message, service.private,
                         nonce=_signing_context(service, message))
        return {'ok': True, 'message': message, 'signature': signature}

    if op == 'unlock':
        record = req['record']
        if verify('unlock:' + record, req['signature'], service.public):
            return {'ok': True, 'flag': service.flag(record)}
        return {'ok': False, 'error': 'bad_signature'}
    return None
