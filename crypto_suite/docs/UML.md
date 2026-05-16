# Diagrammes UML

## Architecture globale

```mermaid
flowchart LR
    GUI["GUI CustomTkinter"] --> Classical["classical"]
    GUI --> Symmetric["symmetric"]
    GUI --> Asymmetric["asymmetric"]
    GUI --> Hashing["hashing"]
    GUI --> Signatures["signatures"]
    GUI --> Attacks["attacks"]
    GUI --> Benchmarks["benchmarks"]
    GUI --> SecureApp["secure_app"]
    Classical --> Utils["utils"]
    Symmetric --> Utils
    Attacks --> Utils
    SecureApp --> Sockets["socket + threading"]
```

## Classes principales

```mermaid
classDiagram
    class CryptoSuiteApp {
        +show_page(page)
        -_classical()
        -_symmetric()
        -_asymmetric()
        -_benchmarks()
    }
    class AESCipher {
        +key bytes
        +mode str
        +encrypt(data) bytes
        +decrypt(payload) bytes
        +encrypt_file(src, dst)
    }
    class RSAHybridCipher {
        +generate()
        +encrypt(data) str
        +decrypt(token) bytes
        +export_private_pem()
    }
    class RSASignature {
        +sign_pss(data) bytes
        +verify_pss(data, signature) bool
    }
    CryptoSuiteApp --> AESCipher
    CryptoSuiteApp --> RSAHybridCipher
    CryptoSuiteApp --> RSASignature
```

