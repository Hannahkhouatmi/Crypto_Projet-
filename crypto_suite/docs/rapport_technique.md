# Rapport technique — Crypto Suite v1.0

## 1. Résumé exécutif

Crypto Suite est une application desktop Python 3.10+ offrant un laboratoire cryptographique complet : chiffrement classique et moderne, hachage, signatures, benchmarks, démonstrations d'attaques et applications réseau sécurisées. L'architecture sépare strictement la logique métier (`classical/`, `symmetric/`, etc.) de l'interface (`gui/`).

## 2. Objectifs

- **Éducatif** : visualiser vulnérabilités (ECB, OTP reuse, MITM DH).
- **Professionnel** : implémentations basées sur `cryptography` et `pycryptodome`.
- **Extensible** : moteur symétrique unifié (`SymmetricCipherBase`).

## 3. Stack technique

| Composant | Bibliothèque |
|-----------|--------------|
| GUI | CustomTkinter 5.x |
| Symétrique | PyCryptodome (AES, DES, RC4) |
| Asymétrique | cryptography + PyCryptodome |
| Maths | NumPy, SymPy (Hill) |
| Graphiques | Matplotlib |
| PDF | ReportLab |

## 4. Architecture

```
crypto_suite/
├── gui/           # Présentation (MVC-like)
├── classical/     # César, Vigenère, Hill, OTP
├── symmetric/     # AES, DES, RC4, finalists AES
├── asymmetric/    # RSA, DH, ECC, ElGamal
├── hashing/       # MD5, SHA-256/512, HMAC
├── signatures/    # RSA-PSS, DSA, ECDSA
├── attacks/       # Brute force, Kasiski, MITM…
├── benchmarks/    # Débit Mo/s
└── secure_app/    # TCP, UDP, vote, BT simulé
```

## 5. Sécurité

- Clés générées via `os.urandom` / `secrets`.
- MD5 documenté comme legacy uniquement.
- Twofish/Serpent/RC6/MARS : wrappers pédagogiques (voir logs).
- Vote : anonymisation par hash de token, pas de ZKP en v1.

## 6. Performances (indicatives)

Les benchmarks mesurent débit symétrique (Mo/s), temps de hachage et latence RSA/ECC. Résultats dépendants du matériel ; exécutables depuis l'onglet Benchmarks.

## 7. Limitations connues

1. ElGamal byte-by-byte : lent, usage démo uniquement.
2. Bluetooth : simulation TCP locale.
3. Finalistes AES non natifs : fallback documenté.

## 8. Évolutions futures

- GCM/ChaCha20-Poly1305
- Intégration HSM / PKCS#11
- ZKP pour le module vote
- Tests unitaires CI (pytest)

## 9. Conclusion

Le projet répond aux exigences d'une soutenance universitaire ou portfolio GitHub : code modulaire, GUI moderne, documentation UML et rapport PDF détaillé.
