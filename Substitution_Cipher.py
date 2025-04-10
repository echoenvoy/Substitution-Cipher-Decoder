import string
import re
import random
from collections import Counter
from typing import Dict, List, Tuple

class SubstitutionDecoder:
    def __init__(self, random_seed: int = 42):
        self.rng = random.Random(random_seed)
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
            'OTHER', 'ABOUT', 'MANY', 'WORK', 'DOWN', 'SHOULD', 'BEEN', 'ALSO',
            'THESE', 'SOME', 'MORE', 'THAN', 'SUCH', 'EVEN', 'MOST', 'AFTER',
            'FIRST', 'BEING', 'COULD', 'WHERE', 'MUCH', 'BEFORE', 'BETWEEN'
        }
        
        self.common_bigrams = {
            'TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ND', 'AT', 'ON', 'NT',
            'HA', 'ES', 'ST', 'EN', 'ED', 'TO', 'IT', 'OU', 'EA', 'HI',
            'IS', 'OR', 'TI', 'AS', 'TE', 'ET', 'NG', 'OF', 'AL', 'DE',
            'SE', 'LE', 'SA', 'SI', 'AR', 'VE', 'RA', 'LD', 'UR'
        }
        
        self.common_trigrams = {
            'THE', 'AND', 'ING', 'HER', 'HAT', 'HIS', 'THA', 'ERE', 'FOR', 'ENT',
            'ION', 'TER', 'WAS', 'YOU', 'ITH', 'VER', 'ALL', 'WIT', 'THI', 'TIO'
        }
        
        self.common_quadgrams = {
            'TION', 'THAT', 'THER', 'WITH', 'MENT', 'IONS', 'HERE', 'FROM',
            'OULD', 'HAVE', 'HING', 'SION', 'THEM', 'WERE', 'BEEN', 'ALLY',
            'TING', 'THIS', 'OUGH', 'ENCE', 'NESS', 'ABLE', 'TTHE', 'EDTH'
        }
    
    def clean_text(self, text: str, preserve_spaces: bool = False) -> str:
        text = text.upper()
        if preserve_spaces:
            return re.sub(r'[^A-Z\s]', '', text)
        return re.sub(r'[^A-Z]', '', text)
    
    def get_frequency_analysis(self, ciphertext: str) -> List[str]:
        clean = self.clean_text(ciphertext)
        freq = Counter(clean)
        freq_sorted = [letter for letter, _ in freq.most_common()]
        
        for letter in string.ascii_uppercase:
            if letter not in freq_sorted:
                freq_sorted.append(letter)
        
        return freq_sorted
    
    def create_initial_mapping(self, ciphertext: str) -> Dict[str, str]:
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
    
    def decrypt_with_mapping(self, ciphertext: str, mapping: Dict[str, str]) -> str:
        result = []
        for char in ciphertext:
            upper_char = char.upper()
            if upper_char in mapping:
                result.append(mapping[upper_char])
            else:
                result.append(char)
        return ''.join(result)
    
    def score_decryption(self, text: str) -> float:
        clean_text = self.clean_text(text, preserve_spaces=True)
        words = re.findall(r'[A-Z]+', clean_text)
        
        if not words:
            return 0.0
        
        word_score = 0.0
        for word in words:
            if word in self.common_words:
                word_score += len(word) ** 1.5
        
        text_no_spaces = self.clean_text(text)
        bigram_hits = sum(1 for i in range(len(text_no_spaces) - 1) 
                         if text_no_spaces[i:i+2] in self.common_bigrams)
        
        trigram_hits = sum(1 for i in range(len(text_no_spaces) - 2) 
                          if text_no_spaces[i:i+3] in self.common_trigrams)
        
        quadgram_hits = sum(1 for i in range(len(text_no_spaces) - 3) 
                           if text_no_spaces[i:i+4] in self.common_quadgrams)
        
        valid_word_score = 0
        total_word_length = 0
        for word in words:
            total_word_length += len(word)
            if word in self.common_words:
                valid_word_score += len(word) ** 2
        
        dict_coverage = valid_word_score / max(total_word_length, 1) if words else 0
        
        unlikely_patterns = ['QJ', 'QZ', 'ZX', 'ZQ', 'JX', 'JQ', 'VK', 'VQ']
        unlikely_hits = sum(text_no_spaces.count(pattern) for pattern in unlikely_patterns)
        
        bigram_total = max(len(text_no_spaces) - 1, 1)
        trigram_total = max(len(text_no_spaces) - 2, 1)
        quadgram_total = max(len(text_no_spaces) - 3, 1)
        
        bigram_rate = bigram_hits / bigram_total
        trigram_rate = trigram_hits / trigram_total
        quadgram_rate = quadgram_hits / quadgram_total
        penalty_rate = unlikely_hits / bigram_total
        
        normalized_score = (
            (word_score / (len(words) + 1)) +
            (bigram_rate * 8.0) +
            (trigram_rate * 15.0) +
            (quadgram_rate * 25.0) +
            (dict_coverage * 30.0) -
            (penalty_rate * 8.0)
        )
        
        return normalized_score
    
    def improve_mapping_sa(self, ciphertext: str, initial_mapping: Dict[str, str], 
                          iterations: int = 5000) -> Dict[str, str]:
        current_mapping = initial_mapping.copy()
        current_score = self.score_decryption(
            self.decrypt_with_mapping(ciphertext, current_mapping)
        )
        
        best_mapping = current_mapping.copy()
        best_score = current_score
        
        temp = 15.0
        cooling_rate = 15.0 / iterations
        no_improvement = 0
        
        for i in range(iterations):
            new_mapping = current_mapping.copy()
            cipher_letters = list(string.ascii_uppercase)
            idx1, idx2 = self.rng.sample(range(len(cipher_letters)), 2)
            cipher1, cipher2 = cipher_letters[idx1], cipher_letters[idx2]
            
            new_mapping[cipher1], new_mapping[cipher2] = new_mapping[cipher2], new_mapping[cipher1]
            
            decrypted = self.decrypt_with_mapping(ciphertext, new_mapping)
            new_score = self.score_decryption(decrypted)
            
            delta = new_score - current_score
            
            if delta > 0 or self.rng.random() < 2.71828 ** (delta / temp):
                current_mapping = new_mapping.copy()
                current_score = new_score
                
                if new_score > best_score:
                    best_mapping = new_mapping.copy()
                    best_score = new_score
                    no_improvement = 0
                else:
                    no_improvement += 1
            else:
                no_improvement += 1
            
            temp = max(temp - cooling_rate, 0.01)
            
            if no_improvement > 300:
                temp = min(temp * 1.5, 10.0)
                no_improvement = 0
            
            if i % 1000 == 0 and i > 0:
                print(f"  Iteration {i}/{iterations}, Best score: {best_score:.2f}")
        
        return best_mapping
    
    def hill_climb_refine(self, ciphertext: str, initial_mapping: Dict[str, str], 
                         max_iterations: int = 500) -> Dict[str, str]:
        current_mapping = initial_mapping.copy()
        current_score = self.score_decryption(
            self.decrypt_with_mapping(ciphertext, current_mapping)
        )
        
        improved = True
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            letters = list(string.ascii_uppercase)
            for i in range(len(letters)):
                for j in range(i + 1, len(letters)):
                    test_mapping = current_mapping.copy()
                    test_mapping[letters[i]], test_mapping[letters[j]] = (
                        test_mapping[letters[j]], test_mapping[letters[i]]
                    )
                    
                    test_score = self.score_decryption(
                        self.decrypt_with_mapping(ciphertext, test_mapping)
                    )
                    
                    if test_score > current_score:
                        current_mapping = test_mapping
                        current_score = test_score
                        improved = True
                        break
                
                if improved:
                    break
        
        return current_mapping
    
    def decrypt(self, ciphertext: str, iterations: int = 5000, verbose: bool = True) -> Tuple[str, Dict[str, str]]:
        if verbose:
            print("\n" + "="*60)
            print("SUBSTITUTION CIPHER DECODER v2")
            print("="*60)
            print(f"\nCiphertext length: {len(ciphertext)} characters")
            print(f"Unique letters: {len(set(self.clean_text(ciphertext)))}")
        
        if verbose:
            print("\n1. Performing frequency analysis...")
        
        mapping = self.create_initial_mapping(ciphertext)
        
        if verbose:
            print("2. Initial mapping created")
            
            initial_decrypt = self.decrypt_with_mapping(ciphertext, mapping)
            print("\n3. Initial decryption attempt:")
            print("-" * 40)
            print(initial_decrypt[:200] + ("..." if len(initial_decrypt) > 200 else ""))
        
        if verbose:
            print(f"\n4. Improving mapping with simulated annealing ({iterations} iterations)...")
        
        num_restarts = 3 if len(ciphertext) > 200 else 1
        best_overall_mapping = mapping.copy()
        best_overall_score = self.score_decryption(
            self.decrypt_with_mapping(ciphertext, mapping)
        )
        
        for restart in range(num_restarts):
            if restart > 0 and verbose:
                print(f"  Restart {restart + 1}/{num_restarts}...")
                start_mapping = self.create_initial_mapping(ciphertext)
                start_mapping = self.hill_climb_refine(ciphertext, start_mapping, 100)
            else:
                start_mapping = mapping.copy()
            
            improved = self.improve_mapping_sa(
                ciphertext, start_mapping, iterations // num_restarts
            )
            
            refined = self.hill_climb_refine(ciphertext, improved, 300)
            
            current_score = self.score_decryption(
                self.decrypt_with_mapping(ciphertext, refined)
            )
            
            if current_score > best_overall_score:
                best_overall_mapping = refined
                best_overall_score = current_score
        
        if verbose:
            print("\n5. Final decryption:")
            print("-" * 60)
        
        final_decrypt = self.decrypt_with_mapping(ciphertext, best_overall_mapping)
        
        if verbose:
            print(final_decrypt)
            print("-" * 60)
            
            print("\n6. Mapping (Cipher -> Plain):")
            sorted_mapping = sorted(best_overall_mapping.items())
            for i in range(0, len(sorted_mapping), 4):
                row = sorted_mapping[i:i+4]
                for cipher, plain in row:
                    print(f"   {cipher} -> {plain}", end="    ")
                print()
            
            score = self.score_decryption(final_decrypt)
            print(f"\nDecryption quality score: {score:.2f}")
        
        return final_decrypt, best_overall_mapping

def main():
    decoder = SubstitutionDecoder(random_seed=42)
    
    print("Substitution Cipher Decoder v2")
    print("="*60)
    
    mapping = {}
    for i in range(26):
        mapping[chr(65 + i)] = chr(65 + (i + 3) % 26)
    
    plaintext = """IT WAS THE BEST OF TIMES, IT WAS THE WORST OF TIMES,
    IT WAS THE AGE OF WISDOM, IT WAS THE AGE OF FOOLISHNESS,
    IT WAS THE EPOCH OF BELIEF, IT WAS THE EPOCH OF INCREDULITY"""
    
    ciphertext = ''.join(mapping.get(char.upper(), char) for char in plaintext)
    
    print(f"\nOriginal: {plaintext[:100]}...")
    print(f"Ciphertext: {ciphertext[:100]}...")
    
    result, mapping = decoder.decrypt(ciphertext, iterations=3000)
    
    print("\n" + "="*60)
    print("TEST WITH RANDOM SUBSTITUTION")
    print("="*60)
    
    letters = list(string.ascii_uppercase)
    shuffled = letters.copy()
    random.shuffle(shuffled)
    random_mapping = dict(zip(letters, shuffled))
    
    longer_text = """THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AND ALL THE KINGS HORSES AND ALL THE KINGS MEN COULDN'T PUT HUMPTY DUMPTY TOGETHER AGAIN"""
    
    ciphertext2 = ''.join(random_mapping.get(char.upper(), char) for char in longer_text)
    
    print(f"\nOriginal: {longer_text}")
    print(f"Ciphertext: {ciphertext2}")
    
    result2, mapping2 = decoder.decrypt(ciphertext2, iterations=2000)

if __name__ == "__main__":
    main()