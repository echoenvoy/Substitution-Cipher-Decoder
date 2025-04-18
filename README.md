---

# Substitution Cipher Decoder

A powerful Python tool for **automatically decrypting substitution ciphers** using frequency analysis, bigram scoring, and simulated annealing optimization.
The script also includes interactive refinement tools, text analysis features, and multiple test modes.

---

## Main Features

### ✔ **1. Automatic Substitution Cipher Decryption**

The script attempts to decrypt monoalphabetic substitution ciphers using:

* Letter frequency analysis
* English language statistics
* Bigram patterns
* Common word detection
* Simulated annealing optimization

This produces a progressively improving mapping until the text becomes readable.

---

### ✔ **2. Frequency Analysis Utilities**

The program can analyze:

* Letter frequencies
* Bigram frequencies
* Frequency ordering compared to English

Useful for manually investigating encrypted messages.

---

### ✔ **3. Mapping & Decryption System**

* Generates an initial cipher→plain mapping using frequency analysis
* Allows swapping letters
* Ensures **bijective** mapping (each letter assigned once)
* Supports preserving original letter case
* Prints mappings in readable tables

---

### ✔ **4. Simulated Annealing Optimization**

To escape local minima, the script:

* Randomly swaps letter assignments
* Accepts better mappings always
* Sometimes accepts worse ones (temperature-based)
* Improves score using multiple language heuristics

This is the core that turns a rough mapping into an almost-correct decryption.

---

### ✔ **5. Interactive Refinement Mode**

You can:

* Swap two cipher letters
* Manually assign a mapping
* Reset to automatic mapping
* Preview decrypted text live

This is extremely helpful for finishing near-complete decryptions.

---

### ✔ **6. Built-in Testing & Custom Mode**

The script includes:

* A full **test suite** with known substitutions
* A longer text encryption/decryption demonstration
* Option to paste your own ciphertext
* Option to save results to a file

---

##  File Contents Summary

| Component                               | Description                                                |
| --------------------------------------- | ---------------------------------------------------------- |
| `SubstitutionCipherDecoder`             | Main class for decryption and analysis                     |
| `clean_text()`                          | Cleans and normalizes text                                 |
| `get_frequency_analysis()`              | Computes letter frequencies                                |
| `create_initial_mapping()`              | First guess for cipher→plain mapping                       |
| `decrypt_with_mapping()`                | Applies a mapping to text                                  |
| `score_decryption()`                    | Rates English-likeness of text                             |
| `improve_mapping_simulated_annealing()` | Optimization algorithm                                     |
| `interactive_refine()`                  | User-guided manual adjustment                              |
| `decrypt()`                             | Full automated decryption pipeline                         |
| `analyze_text()`                        | Detailed text frequency inspection                         |
| `test_decoder()`                        | Built-in tests                                             |
| `decrypt_custom_text()`                 | Allows user to input their own ciphertext                  |
| CLI Menu                                | Lets users run tests, decrypt text, or analyze frequencies |

---

## How to Run

```bash
python Substitution_Cipher.py
```

You will see this menu:

```
1. Run tests with examples
2. Decrypt your own text
3. Analyze frequency of text
4. Exit
```

---
