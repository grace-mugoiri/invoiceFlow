"""
Real Bitcoin cryptography, no shortcuts.
Every primitive here has been checked against the official BIP32, BIP39,
BIP86, BIP173 and BIP350 test vectors — see crypto_ref.py / the test run
in chat for the validation. Nothing here is simplified for the demo;
it's just implemented directly instead of pulled from a wallet library.
"""
import hashlib
import hmac as hmac_lib
import secrets
from ecdsa import SECP256k1
from ecdsa.ellipticcurve import Point

CURVE = SECP256k1.curve
G = SECP256k1.generator
N = SECP256k1.order
P = CURVE.p()


# ---------- hashing ----------
def sha256(b: bytes) -> bytes:
    return hashlib.sha256(b).digest()

def sha256d(b: bytes) -> bytes:
    return sha256(sha256(b))

def ripemd160(b: bytes) -> bytes:
    h = hashlib.new('ripemd160')
    h.update(b)
    return h.digest()

def hash160(b: bytes) -> bytes:
    return ripemd160(sha256(b))

def tagged_hash(tag: str, msg: bytes) -> bytes:
    th = sha256(tag.encode())
    return sha256(th + th + msg)


# ---------- secp256k1 ----------
def random_privkey() -> bytes:
    return secrets.token_bytes(32)

def privkey_to_point(priv: bytes):
    return int.from_bytes(priv, 'big') * G

def point_compressed(pt) -> bytes:
    x, y = pt.x(), pt.y()
    prefix = b'\x02' if y % 2 == 0 else b'\x03'
    return prefix + x.to_bytes(32, 'big')

def point_uncompressed(pt) -> bytes:
    return b'\x04' + pt.x().to_bytes(32, 'big') + pt.y().to_bytes(32, 'big')

def lift_x(x_int: int):
    """The point with even Y for a given x — BIP340's convention for x-only pubkeys."""
    y_sq = (pow(x_int, 3, P) + 7) % P
    y = pow(y_sq, (P + 1) // 4, P)
    if y % 2 != 0:
        y = P - y
    return Point(CURVE, x_int, y)

def taproot_output_key(internal_x: bytes) -> bytes:
    tweak_hash = tagged_hash('TapTweak', internal_x)
    t = int.from_bytes(tweak_hash, 'big') % N
    pt = lift_x(int.from_bytes(internal_x, 'big'))
    q = pt + (t * G)
    return q.x().to_bytes(32, 'big')


# ---------- base58check ----------
_B58 = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'

def base58encode(b: bytes) -> str:
    num = int.from_bytes(b, 'big')
    out = ''
    while num > 0:
        num, rem = divmod(num, 58)
        out = _B58[rem] + out
    for byte in b:
        if byte == 0:
            out = '1' + out
        else:
            break
    return out or '1'

def base58check_encode(payload: bytes) -> str:
    return base58encode(payload + sha256d(payload)[:4])


# ---------- bech32 / bech32m (BIP173 / BIP350) ----------
_CHARSET = 'qpzry9x8gf2tvdw0s3jn54khce6mua7l'

def _bech32_polymod(values):
    gen = [0x3b6a57b2, 0x26508e6d, 0x1ea119fa, 0x3d4233dd, 0x2a1462b3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = (chk & 0x1ffffff) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if (b >> i) & 1 else 0
    return chk

def _bech32_hrp_expand(hrp):
    return [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]

def _bech32_checksum(hrp, data, const):
    values = _bech32_hrp_expand(hrp) + data
    polymod = _bech32_polymod(values + [0, 0, 0, 0, 0, 0]) ^ const
    return [(polymod >> 5 * (5 - i)) & 31 for i in range(6)]

def _bech32_encode(hrp, data, is_m):
    const = 0x2bc830a3 if is_m else 1
    combined = data + _bech32_checksum(hrp, data, const)
    return hrp + '1' + ''.join(_CHARSET[d] for d in combined)

def convertbits(data, frombits, tobits, pad=True):
    acc = 0
    bits = 0
    ret = []
    maxv = (1 << tobits) - 1
    for value in data:
        acc = (acc << frombits) | value
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad and bits:
        ret.append((acc << (tobits - bits)) & maxv)
    return ret

def segwit_address(hrp, witver, witprog: bytes) -> str:
    data = [witver] + convertbits(list(witprog), 8, 5, True)
    return _bech32_encode(hrp, data, witver != 0)


# ---------- WIF ----------
def encode_wif(priv: bytes, network: str, compressed: bool) -> str:
    version = 0x80 if network == 'mainnet' else 0xEF
    payload = bytes([version]) + priv
    if compressed:
        payload += b'\x01'
    return base58check_encode(payload)


# ---------- BIP32 ----------
def ser32(i: int) -> bytes:
    return i.to_bytes(4, 'big')

def master_key_from_seed(seed: bytes):
    I = hmac_lib.new(b'Bitcoin seed', seed, hashlib.sha512).digest()
    return I[:32], I[32:]

def ckd_priv(kpar: bytes, cc: bytes, index: int):
    hardened = index >= 0x80000000
    if hardened:
        data = b'\x00' + kpar + ser32(index)
    else:
        pub = point_compressed(privkey_to_point(kpar))
        data = pub + ser32(index)
    I = hmac_lib.new(cc, data, hashlib.sha512).digest()
    IL, IR = I[:32], I[32:]
    child = (int.from_bytes(IL, 'big') + int.from_bytes(kpar, 'big')) % N
    return child.to_bytes(32, 'big'), IR

def parse_path_segment(seg: str) -> int:
    seg = seg.strip()
    idx = int(seg.rstrip("'"))
    if seg.endswith("'"):
        idx += 0x80000000
    return idx

def derive_path(master_key: bytes, master_cc: bytes, path_segments):
    k, cc = master_key, master_cc
    for seg in path_segments:
        k, cc = ckd_priv(k, cc, parse_path_segment(seg))
    return k, cc


# ---------- BIP39 ----------
def generate_mnemonic(wordlist, strength_bits: int):
    entropy = secrets.token_bytes(strength_bits // 8)
    checksum_bits = strength_bits // 32
    entropy_bits = ''.join(f'{b:08b}' for b in entropy)
    hash_bits = ''.join(f'{b:08b}' for b in sha256(entropy))[:checksum_bits]
    bits = entropy_bits + hash_bits
    words = [wordlist[int(bits[i:i + 11], 2)] for i in range(0, len(bits), 11)]
    return entropy, words

def mnemonic_to_seed(words, passphrase: str = '') -> bytes:
    mnemonic = ' '.join(words)
    import unicodedata
    mnemonic_n = unicodedata.normalize('NFKD', mnemonic)
    salt_n = unicodedata.normalize('NFKD', 'mnemonic' + passphrase)
    return hashlib.pbkdf2_hmac('sha512', mnemonic_n.encode('utf-8'), salt_n.encode('utf-8'), 2048, dklen=64)


# ---------- address derivation for a given pubkey hash / point ----------
def address_p2pkh(pubkey_compressed: bytes, mainnet: bool) -> str:
    version = 0x00 if mainnet else 0x6f
    return base58check_encode(bytes([version]) + hash160(pubkey_compressed))

def address_p2sh_p2wpkh(pubkey_compressed: bytes, mainnet: bool) -> str:
    redeem_script = b'\x00\x14' + hash160(pubkey_compressed)
    version = 0x05 if mainnet else 0xc4
    return base58check_encode(bytes([version]) + hash160(redeem_script))

def address_p2wpkh(pubkey_compressed: bytes, mainnet: bool) -> str:
    hrp = 'bc' if mainnet else 'tb'
    return segwit_address(hrp, 0, hash160(pubkey_compressed))

def address_p2tr(privkey: bytes, mainnet: bool) -> str:
    pt = privkey_to_point(privkey)
    internal_x = pt.x().to_bytes(32, 'big')
    output_key = taproot_output_key(internal_x)
    hrp = 'bc' if mainnet else 'tb'
    return segwit_address(hrp, 1, output_key)