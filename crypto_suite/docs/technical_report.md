# Rapport technique - Crypto Suite

## 1. Objectif

Crypto Suite est une application desktop Python 3.10+ destinée à la démonstration de cryptographie appliquée. Elle réunit chiffrement, hachage, signatures, attaques pédagogiques, benchmarks et communications sécurisées dans une interface graphique moderne.

## 2. Architecture

Le projet sépare strictement la logique métier et la GUI. Les modules `classical`, `symmetric`, `asymmetric`, `hashing`, `signatures`, `attacks`, `benchmarks` et `secure_app` exposent des classes testables. Le package `gui` orchestre l'expérience utilisateur sans réimplémenter les primitives.

## 3. Choix cryptographiques

AES, RSA, DH, ECC, DSA et ECDSA s'appuient sur `cryptography` ou `pycryptodome`. Les modes modernes privilégient AES-GCM ou RSA-OAEP lorsque l'authenticité est requise. Les modes ECB, DES, RC4 et MD5 sont inclus à des fins pédagogiques pour montrer les faiblesses historiques.

## 4. Fonctionnalités GUI

L'application fournit un dashboard dark mode, une sidebar par catégories, des zones de saisie et sortie, une console de logs, des graphiques matplotlib, l'import de fichiers et l'export TXT/PDF. L'interface est structurée pour rester extensible lors d'une soutenance.

## 5. Attaques démontrées

Le brute force César montre l'espace de clés réduit. L'analyse fréquentielle et Kasiski exposent les faiblesses des chiffrements classiques. La simulation MITM illustre le danger d'un échange Diffie-Hellman non authentifié. Les modules nonce reuse et crib dragging démontrent la fuite causée par la réutilisation d'un flux XOR.

## 6. Communication sécurisée

Le chat TCP utilise sockets et threading. Les messages sont protégés par AES-GCM. Le prototype UDP expose une classe réutilisable. Le module Bluetooth est une interface d'intégration, car l'accès Bluetooth dépend fortement de l'environnement matériel et OS.

## 7. Vote électronique

Le mini système de vote anonymise les électeurs par HMAC et empêche un double vote simple. Il fournit un reçu et un comptage. Pour un système réel, il faudrait ajouter preuves vérifiables, registre append-only, séparation d'identité, audit indépendant et résistance coercition.

## 8. Sécurité opérationnelle

Les clés sont générées avec des sources cryptographiquement sûres. Les signatures vérifient l'intégrité et la non-répudiation pédagogique. Les erreurs de padding sont gérées. Les exports sont séparés des primitives. La journalisation est centralisée.

## 9. Limites

Le projet est éducatif et non certifié. Les algorithmes rares non disponibles dans PyCryptodome standard sont fournis comme wrappers extensibles. Avant usage production, il faut réaliser revue sécurité, tests fuzzing, gestion de secrets, authentification réseau et packaging signé.

## 10. Conclusion

Crypto Suite constitue une base solide pour une soutenance universitaire et un portfolio. Elle met en valeur l'architecture logicielle, la cryptographie appliquée, la pédagogie des attaques et la construction d'une interface professionnelle.

