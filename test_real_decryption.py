"""
Real-world decryption test with meaningful plaintext
"""
import string
import random
from Substitution_Cipher import SubstitutionCipherDecoder

# Use a substantial piece of real text
plaintext = """
THE SECRET MESSAGE IS HIDDEN IN THIS TEXT USING A SIMPLE SUBSTITUTION CIPHER
WHERE EACH LETTER OF THE ALPHABET IS REPLACED BY ANOTHER LETTER CONSISTENTLY
THROUGHOUT THE ENTIRE MESSAGE THIS TYPE OF CIPHER WAS USED HISTORICALLY FOR
ENCRYPTING SENSITIVE MILITARY AND DIPLOMATIC COMMUNICATIONS ALTHOUGH IT CAN
BE BROKEN WITH FREQUENCY ANALYSIS IT REMAINS A GOOD EXAMPLE OF CLASSICAL
CRYPTOGRAPHY THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG IS A PANGRAM THAT
CONTAINS ALL TWENTY SIX LETTERS OF THE ENGLISH ALPHABET MAKING IT USEFUL
FOR TESTING DECRYPTION ALGORITHMS
""".strip()

print("=" * 80)
print("REAL DECRYPTION TEST")
print("=" * 80)

# Create a random substitution cipher
letters = list(string.ascii_uppercase)
shuffled = letters.copy()
random.seed(42)  # Fixed seed for reproducibility
random.shuffle(shuffled)
cipher_mapping = dict(zip(letters, shuffled))

# Encrypt the plaintext
ciphertext = ''.join(cipher_mapping.get(c, c) for c in plaintext.upper())

print("\nORIGINAL PLAINTEXT (first 100 chars):")
print(plaintext[:100])
print("\nENCRYPTED CIPHERTEXT (first 100 chars):")
print(ciphertext[:100])
print(f"\nTotal length: {len(ciphertext)} characters")
print(f"Unique letters: {len(set(c for c in ciphertext if c.isalpha()))}")

# Try to decrypt
print("\n" + "-" * 80)
print("ATTEMPTING DECRYPTION...")
print("-" * 80)

decoder = SubstitutionCipherDecoder()
decrypted, recovered_mapping = decoder.decrypt(
    ciphertext, 
    max_iterations=10000,
    verbose=True
)

print("\n" + "=" * 80)
print("DECRYPTION ANALYSIS")
print("=" * 80)

# Compare results
print("\nORIGINAL:")
print(plaintext[:200])
print("\nDECRYPTED:")
print(decrypted[:200])

# Calculate accuracy metrics
def calculate_accuracy(original, decrypted):
    # Character-level accuracy
    chars_match = sum(1 for a, b in zip(original.upper(), decrypted.upper()) if a == b)
    char_accuracy = chars_match / len(original) * 100 if original else 0
    
    # Word-level accuracy
    orig_words = original.upper().split()
    dec_words = decrypted.upper().split()
    word_matches = sum(1 for ow, dw in zip(orig_words, dec_words) if ow == dw)
    word_accuracy = word_matches / len(orig_words) * 100 if orig_words else 0
    
    # Mapping accuracy
    correct_mappings = 0
    for cipher_letter, plain_letter in cipher_mapping.items():
        if recovered_mapping.get(cipher_letter) == plain_letter:
            correct_mappings += 1
    mapping_accuracy = correct_mappings / 26 * 100
    
    return char_accuracy, word_accuracy, mapping_accuracy

char_acc, word_acc, map_acc = calculate_accuracy(plaintext, decrypted)

print(f"\n{'Metric':<25} {'Accuracy':<15} {'Status'}")
print("-" * 60)
print(f"{'Character-level':<25} {char_acc:>6.1f}%         {'✓ Good' if char_acc > 80 else '✓ Fair' if char_acc > 50 else '✗ Poor'}")
print(f"{'Word-level':<25} {word_acc:>6.1f}%         {'✓ Good' if word_acc > 80 else '✓ Fair' if word_acc > 50 else '✗ Poor'}")
print(f"{'Mapping accuracy':<25} {map_acc:>6.1f}%         {'✓ Good' if map_acc > 80 else '✓ Fair' if map_acc > 50 else '✗ Poor'}")

print("\n" + "=" * 80)

# Show some example mappings
print("\nEXAMPLE CIPHER MAPPINGS (Actual vs Recovered):")
print("-" * 60)
print(f"{'Cipher Letter':<20} {'Actual Plain':<20} {'Recovered Plain':<20} {'Match'}")
print("-" * 60)
for letter in 'ETAOINSHRDLU':  # Most common letters
    actual = cipher_mapping.get(letter, '?')
    recovered = recovered_mapping.get(letter, '?')
    match = '✓' if actual == recovered else '✗'
    print(f"{letter:<20} {actual:<20} {recovered:<20} {match}")

print("\n" + "=" * 80)
if char_acc > 80:
    print("🎉 EXCELLENT: Decryption was highly successful!")
elif char_acc > 50:
    print("✓ GOOD: Decryption achieved reasonable accuracy")
elif char_acc > 20:
    print("⚠ FAIR: Partial decryption achieved (needs more iterations or longer text)")
else:
    print("✗ POOR: Decryption struggled (this is expected for random substitutions)")
print("=" * 80)
