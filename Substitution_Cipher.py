import string
import re
import random
from collections import Counter

class SimpleSubstitutionDecoder:
    def __init__(self):
        self.english_freq = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
        self.common_words = {
            'THE', 'AND', 'OF', 'TO', 'IN', 'IS', 'IT', 'THAT', 'FOR', 'WITH',
            'WAS', 'ARE', 'AS', 'BE', 'THIS', 'HAVE', 'FROM', 'OR', 'BY', 'BUT',
            'NOT', 'WHAT', 'ALL', 'WERE', 'WHEN', 'WE', 'THERE', 'CAN', 'AN',
            'YOUR', 'WHICH', 'THEIR', 'WILL', 'ONE', 'WOULD', 'SO', 'NO', 'IF',
            'MY', 'HAS', 'VERY', 'OUT', 'UP', 'DO', 'SHE', 'HE', 'HIM', 'HIS',
            'HER', 'HERE', 'THEY', 'THEM', 'THEN', 'SOME', 'TIME', 'PEOPLE',
            'INTO', 'YEAR', 'LIKE', 'KNOW', 'JUST', 'OVER', 'THINK', 'COME',
            'TAKE', 'MAKE', 'GOOD', 'NEW', 'ANY', 'SEE', 'WELL', 'ONLY',
            'OTHER', 'ABOUT', 'MANY', 'WORK', 'DOWN', 'SHOULD', 'BEEN', 'ALSO'
        }
        
        self.common_bigrams = {
            'TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ND', 'AT', 'ON', 'NT',
            'HA', 'ES', 'ST', 'EN', 'ED', 'TO', 'IT', 'OU', 'EA', 'HI',
            'IS', 'OR', 'TI', 'AS', 'TE', 'ET', 'NG', 'OF', 'AL', 'DE'
        }
        
        self.common_trigrams = {
            'THE', 'AND', 'ING', 'HER', 'HAT', 'HIS', 'THA', 'ERE', 'FOR', 'ENT',
            'ION', 'TER', 'WAS', 'YOU', 'ITH', 'VER', 'ALL', 'WIT', 'THI', 'TIO'
        }
    
    def clean_text(self, text):
        text = text.upper()
        return re.sub(r'[^A-Z]', '', text)
    
    def get_frequency_analysis(self, ciphertext):
        clean = self.clean_text(ciphertext)
        freq = Counter(clean)
        
        freq_sorted = [letter for letter, count in freq.most_common()]
        
        for letter in string.ascii_uppercase:
            if letter not in freq_sorted:
                freq_sorted.append(letter)
        
        return freq_sorted
    
    def create_initial_mapping(self, ciphertext):
        cipher_freq = self.get_frequency_analysis(ciphertext)
        mapping = {}
        used_plaintext = set()
        
        for i, cipher_letter in enumerate(cipher_freq[:26]):
            if i < len(self.english_freq):
                plain_letter = self.english_freq[i]
                if plain_letter not in used_plaintext:
                    mapping[cipher_letter] = plain_letter
                    used_plaintext.add(plain_letter)
                else:
                    for letter in self.english_freq:
                        if letter not in used_plaintext:
                            mapping[cipher_letter] = letter
                            used_plaintext.add(letter)
                            break
        
        all_letters = set(string.ascii_uppercase)
        remaining_cipher = all_letters - set(mapping.keys())
        remaining_plain = all_letters - set(mapping.values())
        
        for cipher, plain in zip(sorted(remaining_cipher), sorted(remaining_plain)):
            mapping[cipher] = plain
        
        return mapping
    
    def decrypt_with_mapping(self, ciphertext, mapping):
        result = []
        
        for char in ciphertext:
            upper_char = char.upper()
            if upper_char in mapping:
                result.append(mapping[upper_char])
            else:
                result.append(char)
        
        return ''.join(result)
    
    def score_decryption(self, text):
        words = re.findall(r'[A-Z]+', text.upper())
        
        if not words:
            return 0.0
        
        word_score = 0.0
        
        for word in words:
            if word in self.common_words:
                word_score += len(word)
        
        text_no_spaces = self.clean_text(text)
        bigram_hits = 0
        for i in range(len(text_no_spaces) - 1):
            bigram = text_no_spaces[i:i+2]
            if bigram in self.common_bigrams:
                bigram_hits += 1
        
        trigram_hits = 0
        for i in range(len(text_no_spaces) - 2):
            trigram = text_no_spaces[i:i+3]
            if trigram in self.common_trigrams:
                trigram_hits += 1
        
        word_norm = word_score / max(len(words), 1)
        bigram_norm = bigram_hits / max(len(text_no_spaces) - 1, 1)
        trigram_norm = trigram_hits / max(len(text_no_spaces) - 2, 1)
        
        score = word_norm * 10 + bigram_norm * 5 + trigram_norm * 15
        
        unlikely = ['QJ', 'QZ', 'ZX', 'ZQ', 'JX', 'JQ']
        penalty = 0
        for pattern in unlikely:
            if pattern in text_no_spaces:
                penalty += text_no_spaces.count(pattern) * 2
        
        return score - penalty
    
    def improve_mapping(self, ciphertext, initial_mapping, iterations=3000):
        current_mapping = initial_mapping.copy()
        current_decrypt = self.decrypt_with_mapping(ciphertext, current_mapping)
        current_score = self.score_decryption(current_decrypt)
        
        best_mapping = current_mapping.copy()
        best_score = current_score
        
        temp = 20.0
        cooling_rate = 20.0 / iterations
        
        for i in range(iterations):
            new_mapping = current_mapping.copy()
            
            cipher_letters = list(string.ascii_uppercase)
            idx1, idx2 = random.sample(range(len(cipher_letters)), 2)
            cipher1, cipher2 = cipher_letters[idx1], cipher_letters[idx2]
            
            new_mapping[cipher1], new_mapping[cipher2] = new_mapping[cipher2], new_mapping[cipher1]
            
            decrypted = self.decrypt_with_mapping(ciphertext, new_mapping)
            new_score = self.score_decryption(decrypted)
            
            delta_score = new_score - current_score
            
            if delta_score > 0 or random.random() < 2.71828 ** (delta_score / temp):
                current_mapping = new_mapping.copy()
                current_score = new_score
                
                if new_score > best_score:
                    best_mapping = new_mapping.copy()
                    best_score = new_score
            
            temp = max(temp - cooling_rate, 0.01)
        
        return best_mapping
    
    def decrypt(self, ciphertext, iterations=3000, verbose=True):
        if verbose:
            print("\n" + "="*50)
            print("SUBSTITUTION CIPHER DECODER")
            print("="*50)
            print(f"\nCiphertext length: {len(ciphertext)} characters")
        
        if verbose:
            print("\n1. Performing frequency analysis...")
        
        if verbose:
            print("2. Creating initial mapping...")
        mapping = self.create_initial_mapping(ciphertext)
        
        initial_decrypt = self.decrypt_with_mapping(ciphertext, mapping)
        if verbose:
            print("\n3. Initial decryption attempt:")
            print("-" * 40)
            print(initial_decrypt[:200] + ("..." if len(initial_decrypt) > 200 else ""))
        
        if verbose:
            print(f"\n4. Improving mapping ({iterations} iterations)...")
        mapping = self.improve_mapping(ciphertext, mapping, iterations)
        
        final_decrypt = self.decrypt_with_mapping(ciphertext, mapping)
        
        if verbose:
            print("\n5. Final decryption:")
            print("-" * 50)
            print(final_decrypt)
            print("-" * 50)
            
            print("\n6. Mapping used (Cipher -> Plain):")
            for cipher in sorted(mapping.keys()):
                print(f"   {cipher} -> {mapping[cipher]}")
            
            score = self.score_decryption(final_decrypt)
            print(f"\nDecryption quality score: {score:.2f}")
        
        return final_decrypt, mapping

def main():
    decoder = SimpleSubstitutionDecoder()
    
    print("Simple Substitution Cipher Decoder")
    print("="*50)
    
    print("\nEXAMPLE 1: Simple substitution")
    print("-" * 30)
    
    mapping = {}
    for i in range(26):
        mapping[chr(65 + i)] = chr(65 + (i + 3) % 26)
    
    plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    ciphertext = ''
    for char in plaintext.upper():
        if char in mapping:
            ciphertext += mapping[char]
        else:
            ciphertext += char
    
    print(f"Original:  {plaintext}")
    print(f"Ciphertext: {ciphertext}")
    
    result, mapping = decoder.decrypt(ciphertext, iterations=1000)
    
    print("\n" + "="*50)
    print("EXAMPLE 2: Try your own ciphertext")
    print("="*50)
    
    user_ciphertext = "ZPVE ZCZV ZQFX KF R UZXK, ZPVE ZCZV ZQFX KF R UZXK"
    print(f"\nCiphertext: {user_ciphertext}")
    
    result, mapping = decoder.decrypt(user_ciphertext, iterations=2000)

if __name__ == "__main__":
    main()