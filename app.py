import os
import random
from flask import Flask, render_template, request, redirect, url_for, session, has_request_context  # type: ignore[reportMissingImports]

import btc_tools as cu

app = Flask(__name__, template_folder='.')
app.secret_key = os.environ.get('SECRET_KEY', 'dev-only-' + os.urandom(8).hex())

ADDR_TYPES = ['p2pkh', 'p2sh', 'p2wpkh', 'p2tr']

ADDR_INFO = {
    'p2pkh': {
        'name': 'Legacy',
        'code': 'P2PKH',
        'tagline': "Grandpa's address. Still cashes fine.",
        'prefix_hint': 'starts with 1',
        'bip': 'the original 2009 format',
        'color': 'yellow',
        'blurb': "Pay-to-Public-Key-Hash. Your public key gets SHA-256'd then RIPEMD-160'd into a 20-byte hash, glued to a version byte, checksummed, and Base58Check-encoded. No SegWit discount, no Taproot privacy, just the OG script.",
    },
    'p2sh': {
        'name': 'Nested SegWit',
        'code': 'P2SH',
        'tagline': "The middleman. Wraps SegWit so old software doesn't panic.",
        'prefix_hint': 'starts with 3',
        'bip': 'BIP16, repurposed for SegWit by BIP141',
        'color': 'blue',
        'blurb': "A P2WPKH witness program gets wrapped inside a standard-looking P2SH script, so wallets that had never heard of SegWit could still send to it. A compatibility costume, basically.",
    },
    'p2wpkh': {
        'name': 'Native SegWit',
        'code': 'P2WPKH',
        'tagline': "The upgrade nobody actually argued about.",
        'prefix_hint': 'starts with bc1q',
        'bip': 'BIP141 / BIP173',
        'color': 'pink',
        'blurb': "Same hash as legacy (HASH160 of the pubkey), but Bech32-encoded instead of Base58Check, and the signature moves out of the scriptSig into the witness — which is exactly what makes SegWit transactions cheaper.",
    },
    'p2tr': {
        'name': 'Taproot',
        'code': 'P2TR',
        'tagline': "Wearing a trench coat. Could be one key, could be a committee, you can't tell from outside.",
        'prefix_hint': 'starts with bc1p',
        'bip': 'BIP340 / BIP341 / BIP342',
        'color': 'purple',
        'blurb': "The public key gets cryptographically tweaked before it ever touches the chain. A plain key-spend and a complex multi-script spend look byte-for-byte identical on-chain — that's the whole point.",
    },
}


def new_round():
    priv = cu.random_privkey()
    atype = random.choice(ADDR_TYPES)
    pub = cu.point_compressed(cu.privkey_to_point(priv))
    mainnet = True
    if atype == 'p2pkh':
        address = cu.address_p2pkh(pub, mainnet)
    elif atype == 'p2sh':
        address = cu.address_p2sh_p2wpkh(pub, mainnet)
    elif atype == 'p2wpkh':
        address = cu.address_p2wpkh(pub, mainnet)
    else:
        address = cu.address_p2tr(priv, mainnet)
    session['round_priv'] = priv.hex()
    session['round_type'] = atype
    session['round_address'] = address
    session['round_guess'] = None
    session['reuse_count'] = 0


@app.context_processor
def inject_globals():
    if not has_request_context():
        return {}
    return dict(
        score=session.get('score', 0),
        rounds=session.get('rounds', 0),
        unlocked=len(session.get('types_seen', [])),
    )


@app.route('/')
def home():
    return render_template('home.html')

@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('home'))


# ============================================================
# GAME 1 — guess the address type
# ============================================================
@app.route('/addresses/play')
def address_play():
    if 'round_address' not in session:
        new_round()
    return render_template('address_play.html', address=session['round_address'])


@app.route('/addresses/guess', methods=['POST'])
def addr_guess():
    guess = request.form.get('guess')
    session['round_guess'] = guess
    correct = session.get('round_type')
    session['rounds'] = session.get('rounds', 0) + 1
    if guess == correct:
        session['score'] = session.get('score', 0) + 1
    seen = set(session.get('types_seen', []))
    seen.add(correct)
    session['types_seen'] = list(seen)
    return redirect(url_for('address_reveal'))


@app.route('/addresses/reveal')
def address_reveal():
    if 'round_address' not in session or session.get('round_guess') is None:
        return redirect(url_for('address_play'))
    atype = session['round_type']
    guess = session['round_guess']
    priv = bytes.fromhex(session['round_priv'])
    pub = cu.point_compressed(cu.privkey_to_point(priv))
    detail = compute_detail(atype, priv, pub)
    return render_template(
        'address_reveal.html',
        address=session['round_address'],
        atype=atype, guess=guess, correct=(guess == atype),
        info=ADDR_INFO[atype], detail=detail,
        reuse_count=session.get('reuse_count', 0),
    )


@app.route('/addresses/reuse', methods=['POST'])
def addr_reuse():
    session['reuse_count'] = session.get('reuse_count', 0) + 1
    return redirect(url_for('address_reveal'))


@app.route('/addresses/next', methods=['POST'])
def addr_next():
    new_round()
    return redirect(url_for('address_play'))


def compute_detail(atype, priv, pub):
    if atype == 'p2pkh':
        pkh = cu.hash160(pub)
        return {'HASH160(pubkey)': pkh.hex(), 'version byte': '0x00 (mainnet)'}
    if atype == 'p2sh':
        redeem = b'\x00\x14' + cu.hash160(pub)
        sh = cu.hash160(redeem)
        return {'witness program': redeem.hex(), 'HASH160(that)': sh.hex(), 'version byte': '0x05 (mainnet)'}
    if atype == 'p2wpkh':
        pkh = cu.hash160(pub)
        return {'witness program = HASH160(pubkey)': pkh.hex(), 'witness version': '0'}
    if atype == 'p2tr':
        pt = cu.privkey_to_point(priv)
        internal_x = pt.x().to_bytes(32, 'big')
        output_key = cu.taproot_output_key(internal_x)
        return {'internal key (x-only)': internal_x.hex(), 'tweaked output key': output_key.hex(), 'witness version': '1'}


# ============================================================
# GAME 2 — wallet type quiz
# ============================================================
QUIZ = [
    {
        'q': "How much bitcoin are we talking about?",
        'options': [
            ('a', "Sats I found in a couch cushion", {'hot': 2}),
            ('b', "Enough to buy a small coffee empire", {'cold': 1, 'selfcustody': 1}),
            ('c', "Life savings. Don't ask.", {'cold': 3, 'selfcustody': 2, 'multisig': 1}),
        ],
    },
    {
        'q': "How often do you want to touch it?",
        'options': [
            ('a', "Daily — I'm basically a day trader", {'hot': 3}),
            ('b', "A few times a year", {'cold': 1}),
            ('c', "Set it and forget it until I'm 80", {'cold': 3}),
        ],
    },
    {
        'q': "Who do you trust with your private keys?",
        'options': [
            ('a', "An exchange. They seem nice.", {'custodial': 3}),
            ('b', "Just me, myself and I", {'selfcustody': 2, 'singlesig': 1}),
            ('c', "Me plus two backup humans I actually trust", {'selfcustody': 2, 'multisig': 3}),
        ],
    },
    {
        'q': "Your phone falls in a lake tonight. What happens to your bitcoin?",
        'options': [
            ('a', "😰 I panic and email support", {'custodial': 2}),
            ('b', "I dig up my seed phrase from a drawer", {'selfcustody': 1, 'singlesig': 1}),
            ('c', "Nothing — it was never on that phone", {'selfcustody': 2, 'cold': 2}),
        ],
    },
]

VERDICTS = {
    'custodial': {
        'title': 'The Trusting Optimist',
        'emoji': '🏦',
        'summary': "You'd rather let an exchange hold your keys than deal with seed phrases yourself.",
        'explain': "This is a custodial setup, the exchange controls the private keys, not you. Convenient, but it means you're trusting them not to freeze withdrawals, get hacked, or go under. The saying \"not your keys, not your coins\" exists because of exactly this tradeoff.",
    },
    'hot_self': {
        'title': 'The Hot Wallet Gambler',
        'emoji': '🔥',
        'summary': "You want your keys in your own hands, ready to spend at a moment's notice.",
        'explain': "A software wallet on your phone or laptop, single-sig, keys online (\"hot\"). Great for spending money, the private key lives on an internet-connected device, which is exactly what makes it convenient and exactly what makes it a bigger attack surface than cold storage.",
    },
    'cold_single': {
        'title': 'The Quiet Hodler',
        'emoji': '🧊',
        'summary': "You want full control, but you're not touching this until you're old and grey.",
        'explain': "A hardware wallet — single-sig, keys generated and stored on a device that never exposes them to an internet-connected computer (\"cold\"). One seed phrase is the entire backup. Simple, proven, and the standard recommendation for long-term self-custody.",
    },
    'vault': {
        'title': 'The Vault Architect',
        'emoji': '🏛️',
        'summary': "One key isn't enough for you, you want a quorum.",
        'explain': "Multisig cold storage: funds require, say, 2-of-3 signatures from separate keys, often on separate hardware devices in separate locations. No single point of failure — losing one key, or one device getting compromised, isn't game over. More setup complexity, meaningfully more resilience.",
    },
}


@app.route('/wallets/play')
def wallet_play():
    step = session.get('quiz_step', 0)
    if step >= len(QUIZ):
        return redirect(url_for('wallet_result'))
    return render_template('wallet_play.html', step=step, total=len(QUIZ), question=QUIZ[step])


@app.route('/wallets/answer', methods=['POST'])
def wallet_answer():
    step = session.get('quiz_step', 0)
    if step >= len(QUIZ):
        return redirect(url_for('wallet_result'))
    choice = request.form.get('choice')
    tally = session.get('quiz_tally', {})
    opt = next((o for o in QUIZ[step]['options'] if o[0] == choice), None)
    if opt:
        for k, v in opt[2].items():
            tally[k] = tally.get(k, 0) + v
    session['quiz_tally'] = tally
    session['quiz_step'] = step + 1
    return redirect(url_for('wallet_play'))


@app.route('/wallets/result')
def wallet_result():
    tally = session.get('quiz_tally', {})
    if not tally:
        return redirect(url_for('wallet_play'))

    if tally.get('custodial', 0) >= tally.get('selfcustody', 0):
        key = 'custodial'
    elif tally.get('multisig', 0) > tally.get('singlesig', 0) and tally.get('cold', 0) >= tally.get('hot', 0):
        key = 'vault'
    elif tally.get('cold', 0) >= tally.get('hot', 0):
        key = 'cold_single'
    else:
        key = 'hot_self'

    return render_template('wallet_results.html', verdict=VERDICTS[key], tally=tally)


@app.route('/wallets/retake', methods=['POST'])
def wallet_retake():
    session['quiz_step'] = 0
    session['quiz_tally'] = {}
    return redirect(url_for('wallet_play'))


if __name__ == '__main__':
    app.run(debug=True, port=5050)