# Crypto Suite - Cybersecurity Lab

Suite cryptographique desktop en Python 3.10+ pour démonstration universitaire, portfolio GitHub et laboratoire pédagogique.

## Fonctionnalités

- GUI moderne CustomTkinter: dashboard dark mode, sidebar, console, graphiques matplotlib, exports TXT/PDF.
- Cryptographie classique: César, Vigenère, Hill 2x2/3x3, One-Time Pad.
- Symétrique: AES-128/192/256, DES, Triple DES, RC4, modes ECB/CBC/CTR, fichiers, avalanche.
- Asymétrique: RSA hybride RSA-OAEP + AES-GCM, Diffie-Hellman, ECDH, ElGamal pédagogique.
- Hachage: MD5, SHA-256, SHA-512, HMAC, hash de fichiers.
- Signatures: RSA-PSS, RSA PKCS1v15, DSA, ECDSA, ElGamal pédagogique.
- Attaques: brute force César, analyse fréquentielle, Kasiski, MITM DH, nonce reuse, crib dragging.
- Applications: chat TCP sécurisé, canal UDP sécurisé, vote électronique pédagogique, interface Bluetooth extensible.
- Benchmarks: débit AES, débit hash, temps RSA/ECDSA.

## Installation

```bash
cd crypto_suite
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Depuis la racine du workspace:

```bash
python -m crypto_suite.main
```

## Tests

```bash
pytest crypto_suite/tests
python -m compileall crypto_suite
```

## Exemples rapides

```python
from crypto_suite.symmetric.aes import AESCipher

cipher = AESCipher.from_password("mot de passe robuste", mode="CBC")
token = cipher.encrypt_text("message confidentiel")
plain = cipher.decrypt_text(token)
```

```python
from crypto_suite.asymmetric.rsa import RSAHybridCipher

rsa = RSAHybridCipher.generate()
token = rsa.encrypt_text("secret")
assert rsa.decrypt_text(token) == "secret"
```

## Chat TCP sécurisé

Terminal 1:

```bash
python -m crypto_suite.secure_app.tcp_secure_chat --server
```

Terminal 2:

```bash
python -m crypto_suite.secure_app.tcp_secure_chat --client
```

Le prototype distribue une clé de session AES-GCM. Pour une production réelle, il faut authentifier l'échange de clé avec certificats, signatures ou TOFU.

## Limites assumées

Ce projet est éducatif. Les primitives modernes utilisent `cryptography` et `pycryptodome`. Les algorithmes historiques ou rares non fournis par les backends standards, comme MARS/RC6/Serpent/Twofish, sont exposés via interfaces extensibles afin de garder l'architecture complète sans prétendre fournir une validation cryptographique certifiée.

## Rapport PDF

Le rapport détaillé se trouve dans `docs/rapport_crypto_suite.pdf`. Le script `docs/generate_report.py` permet de le régénérer.

