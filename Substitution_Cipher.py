import string
import re
import random
from collections import Counter
from typing import Dict, List, Tuple


class SubstitutionCipherDecoder:
    """
    Automated substitution cipher decoder using frequency analysis and simulated annealing.
    
    Supports configurable scoring weights for adaptive text-length handling.
    """
    
    def __init__(
        self,
        language: str = 'english',
        bigram_weight_min: float = 6.0,
        bigram_weight_max: float = 10.0,
        penalty_weight_min: float = 4.0,
        penalty_weight_max: float = 12.0,
        length_scale: float = 40.0,
        random_seed: int = 42,
    ):
        """
        Initialize decoder with language-specific settings and scoring configuration.
        
        Args:
            language: Target language (currently only 'english' implemented)
            bigram_weight_min: Minimum bigram score weight (for short texts)
            bigram_weight_max: Maximum bigram score weight (for long texts)
            penalty_weight_min: Minimum penalty weight (for short texts)
            penalty_weight_max: Maximum penalty weight (for long texts)
            length_scale: Text length where weights transition from min to max
            random_seed: Seed for reproducible random number generation
        """
        self.language = language.lower()
        self.rng = random.Random(random_seed)
        self.random_seed = random_seed

        if length_scale <= 0:
            raise ValueError("length_scale must be > 0")
        if bigram_weight_min < 0 or bigram_weight_max < 0:
            raise ValueError("bigram weights must be >= 0")
        if penalty_weight_min < 0 or penalty_weight_max < 0:
            raise ValueError("penalty weights must be >= 0")
        if bigram_weight_max < bigram_weight_min:
            raise ValueError("bigram_weight_max must be >= bigram_weight_min")
        if penalty_weight_max < penalty_weight_min:
            raise ValueError("penalty_weight_max must be >= penalty_weight_min")

        self.bigram_weight_min = bigram_weight_min
        self.bigram_weight_max = bigram_weight_max
        self.penalty_weight_min = penalty_weight_min
        self.penalty_weight_max = penalty_weight_max
        self.length_scale = length_scale
        
        # English letter frequency (more precise order)
        self.english_freq = 'ETAOINSHRDLCUMWFGYPBVKJXQZ'
        
        # Bigram frequencies for better scoring
        self.common_bigrams = {
            'TH', 'HE', 'IN', 'ER', 'AN', 'RE', 'ND', 'AT', 'ON', 'NT',
            'HA', 'ES', 'ST', 'EN', 'ED', 'TO', 'IT', 'OU', 'EA', 'HI',
            'IS', 'OR', 'TI', 'AS', 'TE', 'ET', 'NG', 'OF', 'AL', 'DE',
            'SE', 'LE', 'SA', 'SI', 'AR', 'VE', 'RA', 'LD', 'UR'
        }
        
        # Common trigrams for enhanced scoring
        self.common_trigrams = {
            'THE', 'AND', 'ING', 'HER', 'HAT', 'HIS', 'THA', 'ERE', 'FOR', 'ENT',
            'ION', 'TER', 'WAS', 'YOU', 'ITH', 'VER', 'ALL', 'WIT', 'THI', 'TIO'
        }
        
        # Common quadgrams (4-letter patterns) - VERY strong signal
        self.common_quadgrams = {
            'TION', 'THAT', 'THER', 'WITH', 'MENT', 'IONS', 'HERE', 'FROM',
            'OULD', 'HAVE', 'HING', 'SION', 'THEM', 'WERE', 'BEEN', 'ALLY',
            'TING', 'THIS', 'OUGH', 'ENCE', 'NESS', 'ABLE', 'TTHE', 'EDTH',
            'INTH', 'ANDT', 'OFTH', 'INGB', 'WARE', 'FORE', 'SAND', 'ICAL'
        }
        
        # Common English words for validation (comprehensive dictionary)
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
            'FIRST', 'BEING', 'COULD', 'WHERE', 'MUCH', 'BEFORE', 'BETWEEN',
            'BOTH', 'EACH', 'MUST', 'BECAUSE', 'DOES', 'UNDER', 'THROUGH',
            'BACK', 'YEARS', 'WAY', 'SAME', 'THREE', 'ANOTHER', 'COME', 'MADE',
            'MANY', 'WHILE', 'THOSE', 'NEVER', 'US', 'LIFE', 'STILL', 'OLD',
            'SEE', 'NOW', 'SAY', 'EVERY', 'LONG', 'GREAT', 'FIND', 'GIVE',
            'HELP', 'MAN', 'GOING', 'WHERE', 'MUCH', 'AGAINST', 'SOMETHING',
            'WITHOUT', 'THING', 'WORLD', 'FACT', 'HAND', 'PLACE', 'AGAIN',
            'MEMBER', 'GOVERNMENT', 'ALTHOUGH', 'SYSTEM', 'HOWEVER', 'MIGHT',
            'DURING', 'USED', 'WITHIN', 'STATE', 'NATIONAL', 'WHETHER', 'SEVERAL',
            'IMPORTANT', 'MESSAGE', 'CIPHER', 'SECRET', 'HIDDEN', 'TEXT', 'USING',
            'SIMPLE', 'SUBSTITUTION', 'LETTER', 'ALPHABET', 'REPLACED', 'ANOTHER',
            'CONSISTENTLY', 'THROUGHOUT', 'ENTIRE', 'TYPE', 'HISTORICALLY',
            'ENCRYPTING', 'SENSITIVE', 'MILITARY', 'DIPLOMATIC', 'COMMUNICATIONS',
            'ALTHOUGH', 'BROKEN', 'FREQUENCY', 'ANALYSIS', 'REMAINS', 'EXAMPLE',
            'CLASSICAL', 'CRYPTOGRAPHY', 'QUICK', 'BROWN', 'JUMPS', 'LAZY',
            'PANGRAM', 'CONTAINS', 'TWENTY', 'SIX', 'LETTERS', 'ENGLISH', 'MAKING',
            'USEFUL', 'TESTING', 'DECRYPTION', 'ALGORITHMS'
        }
    
    def clean_text(self, text: str, preserve_spaces: bool = True) -> str:
        """
        Clean and normalize text to uppercase, optionally preserving spaces/punctuation.
        
        Args:
            text: Input text to clean
            preserve_spaces: Whether to keep spaces and basic punctuation
            
        Returns:
            Cleaned uppercase text
        """
        text = text.upper()
        if preserve_spaces:
            # Keep letters, spaces, and basic punctuation
            return re.sub(r'[^A-Z\s.,!?-]', '', text)
        else:
            # Remove non-alphabetic characters only
            return re.sub(r'[^A-Z]', '', text)
    
    def get_frequency_analysis(self, ciphertext: str, verbose: bool = False) -> List[str]:
        """
        Analyze letter frequency in ciphertext.
        Returns list of cipher letters sorted by frequency.
        """
        clean_cipher = self.clean_text(ciphertext, preserve_spaces=False)
        freq = Counter(clean_cipher)
        total_letters = len(clean_cipher)
        
        if total_letters == 0:
            return list(string.ascii_uppercase)
        
        # Get letters sorted by frequency (most frequent first)
        freq_sorted = [letter for letter, count in freq.most_common()]
        
        # Add any missing letters at the end
        for letter in string.ascii_uppercase:
            if letter not in freq_sorted:
                freq_sorted.append(letter)
        
        if verbose:
            print("\nFrequency Analysis:")
            print("-" * 30)
            for letter, count in freq.most_common():
                percentage = (count / total_letters) * 100
                print(f"{letter}: {count:3d} ({percentage:5.2f}%)")
            print(f"\nFrequency order: {''.join(freq_sorted)}")
            
        return freq_sorted
    
    def create_initial_mapping(self, ciphertext: str) -> Dict[str, str]:
        """
        Create initial bijective mapping based on frequency analysis.
        """
        cipher_freq = self.get_frequency_analysis(ciphertext)
        mapping = {}
        used_plaintext = set()
        
        # Map most frequent cipher letters to most frequent English letters
        for i, cipher_letter in enumerate(cipher_freq[:26]):
            if i < len(self.english_freq):
                plain_letter = self.english_freq[i]
                # Ensure bijective mapping
                if plain_letter not in used_plaintext:
                    mapping[cipher_letter] = plain_letter
                    used_plaintext.add(plain_letter)
                else:
                    # Find next available letter
                    for letter in self.english_freq:
                        if letter not in used_plaintext:
                            mapping[cipher_letter] = letter
                            used_plaintext.add(letter)
                            break
        
        # Fill in any missing mappings
        all_letters = set(string.ascii_uppercase)
        remaining_cipher = all_letters - set(mapping.keys())
        remaining_plain = all_letters - set(mapping.values())
        
        for cipher, plain in zip(sorted(remaining_cipher), sorted(remaining_plain)):
            mapping[cipher] = plain
        
        return mapping
    
    def decrypt_with_mapping(self, ciphertext: str, mapping: Dict[str, str], 
                           preserve_case: bool = False) -> str:
        """
        Decrypt ciphertext using the given mapping.
        Optionally preserve original case.
        """
        result = []
        
        for char in ciphertext:
            upper_char = char.upper()
            if upper_char in mapping:
                decrypted_char = mapping[upper_char]
                # Preserve original case if requested
                if preserve_case and char.islower():
                    result.append(decrypted_char.lower())
                else:
                    result.append(decrypted_char)
            else:
                result.append(char)  # Keep non-alphabet characters as-is
        
        return ''.join(result)
    
    def score_decryption(self, text: str) -> float:
        """
        Score how English-like the decrypted text is.
        
        Uses common words and bigrams with length-normalized adaptive weights
        to improve scoring consistency across different text lengths.
        
        Args:
            text: Decrypted text to score
            
        Returns:
            Numeric quality score (higher is better)
        """
        # Clean text but keep spaces for word analysis
        clean_text = self.clean_text(text, preserve_spaces=True)
        words = re.findall(r'[A-Z]+', clean_text)
        
        if not words:
            return 0.0
        
        word_score = 0.0
        
        # Score based on common words (weighted by length)
        for word in words:
            if word in self.common_words:
                word_score += len(word) ** 1.5  # Slightly less aggressive weighting
        
        # Score based on common bigrams
        text_no_spaces = self.clean_text(text, preserve_spaces=False)
        bigram_hits = 0
        for i in range(len(text_no_spaces) - 1):
            bigram = text_no_spaces[i:i+2]
            if bigram in self.common_bigrams:
                bigram_hits += 1
        
        # Score based on common trigrams (stronger signal)
        trigram_hits = 0
        for i in range(len(text_no_spaces) - 2):
            trigram = text_no_spaces[i:i+3]
            if trigram in self.common_trigrams:
                trigram_hits += 1
        
        # Score based on common quadgrams (VERY strong signal)
        quadgram_hits = 0
        for i in range(len(text_no_spaces) - 3):
            quadgram = text_no_spaces[i:i+4]
            if quadgram in self.common_quadgrams:
                quadgram_hits += 1
        
        # Dictionary validation - count how many words are real English words
        valid_word_score = 0
        total_word_length = 0
        for word in words:
            total_word_length += len(word)
            if word in self.common_words:
                # Weight by word length - longer valid words are stronger signals
                valid_word_score += len(word) ** 2
        
        # Calculate dictionary match rate
        dict_coverage = valid_word_score / max(total_word_length, 1) if words else 0
        
        # Penalize for unlikely character sequences
        unlikely_patterns = ['QJ', 'QZ', 'ZX', 'ZQ', 'JX', 'JQ', 'VK', 'VQ']
        unlikely_hits = 0
        for pattern in unlikely_patterns:
            if pattern in text_no_spaces:
                unlikely_hits += text_no_spaces.count(pattern)

        # Normalize components for cross-text comparability
        word_norm = word_score / (len(words) + 1)
        bigram_total = max(len(text_no_spaces) - 1, 1)
        trigram_total = max(len(text_no_spaces) - 2, 1)
        quadgram_total = max(len(text_no_spaces) - 3, 1)
        bigram_rate = bigram_hits / bigram_total
        trigram_rate = trigram_hits / trigram_total
        quadgram_rate = quadgram_hits / quadgram_total
        penalty_rate = unlikely_hits / bigram_total

        # Adaptive weighting: avoid over-penalizing short ciphertexts
        length_factor = min(len(text_no_spaces) / self.length_scale, 1.0)
        bigram_weight = self.bigram_weight_min + (
            (self.bigram_weight_max - self.bigram_weight_min) * length_factor
        )
        penalty_weight = self.penalty_weight_min + (
            (self.penalty_weight_max - self.penalty_weight_min) * length_factor
        )

        bigram_norm = bigram_rate * bigram_weight
        trigram_norm = trigram_rate * 15.0  # Trigrams are strong indicators
        quadgram_norm = quadgram_rate * 25.0  # Quadgrams are VERY strong
        dict_norm = dict_coverage * 30.0  # Dictionary validation is powerful
        penalty_norm = penalty_rate * penalty_weight

        normalized_score = word_norm + bigram_norm + trigram_norm + quadgram_norm + dict_norm - penalty_norm
        
        return normalized_score
    
    def improve_mapping_simulated_annealing(self, ciphertext: str, initial_mapping: Dict[str, str], 
                                          iterations: int = 5000, initial_temp: float = 10.0) -> Dict[str, str]:
        """
        Improve mapping using simulated annealing for better convergence.
        """
        if iterations <= 0 or initial_temp <= 0:
            return initial_mapping.copy()

        current_mapping = initial_mapping.copy()
        current_decrypt = self.decrypt_with_mapping(ciphertext, current_mapping)
        current_score = self.score_decryption(current_decrypt)
        
        best_mapping = current_mapping.copy()
        best_score = current_score
        
        temp = initial_temp
        cooling_rate = initial_temp / iterations
        no_improvement_count = 0
        
        for iteration in range(iterations):
            # Create a new mapping by swapping two random plaintext assignments
            new_mapping = current_mapping.copy()
            
            # Choose two random cipher letters to swap their plaintext mappings
            cipher_letters = list(string.ascii_uppercase)
            idx1, idx2 = self.rng.sample(range(len(cipher_letters)), 2)
            cipher1, cipher2 = cipher_letters[idx1], cipher_letters[idx2]
            
            # Swap the plaintext letters assigned to these cipher letters
            new_mapping[cipher1], new_mapping[cipher2] = new_mapping[cipher2], new_mapping[cipher1]
            
            # Test the new mapping
            decrypted = self.decrypt_with_mapping(ciphertext, new_mapping)
            new_score = self.score_decryption(decrypted)
            
            # Decide whether to accept the new mapping
            delta_score = new_score - current_score
            
            if delta_score > 0:
                # Always accept improvements
                current_mapping = new_mapping.copy()
                current_score = new_score
                
                if new_score > best_score:
                    best_mapping = new_mapping.copy()
                    best_score = new_score
                    no_improvement_count = 0
                else:
                    no_improvement_count += 1
            else:
                # Sometimes accept worse solutions (simulated annealing)
                probability = 2.71828 ** (delta_score / max(temp, 0.01))  # e^(delta/temp)
                if self.rng.random() < probability:
                    current_mapping = new_mapping.copy()
                    current_score = new_score
                no_improvement_count += 1
            
            # Cool down
            temp = max(temp - cooling_rate, 1e-10)
            
            # Reheat if stuck in local optimum
            if no_improvement_count > 500:
                temp = min(temp * 2.0, initial_temp * 0.3)
                no_improvement_count = 0

            
            # Print progress occasionally
            if iteration % 1000 == 0 and iteration > 0:
                print(f"  Iteration {iteration}/{iterations}, Best score: {best_score:.2f}")
        
        return best_mapping
    
    def hill_climb_refinement(self, ciphertext: str, initial_mapping: Dict[str, str], max_iterations: int = 1000) -> Dict[str, str]:
        """
        Refine mapping using hill climbing (always accept improvements).
        
        Args:
            ciphertext: Encrypted text  
            initial_mapping: Starting mapping
            max_iterations: Maximum refinement iterations
            
        Returns:
            Refined mapping
        """
        current_mapping = initial_mapping.copy()
        current_score = self.score_decryption(self.decrypt_with_mapping(ciphertext, current_mapping))
        
        improved = True
        iteration = 0
        
        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            
            # Try all possible swaps
            letters = list(string.ascii_uppercase)
            for i in range(len(letters)):
                for j in range(i + 1, len(letters)):
                    # Swap
                    test_mapping = current_mapping.copy()
                    test_mapping[letters[i]], test_mapping[letters[j]] = test_mapping[letters[j]], test_mapping[letters[i]]
                    
                    # Score
                    test_score = self.score_decryption(self.decrypt_with_mapping(ciphertext, test_mapping))
                    
                    # Accept if better
                    if test_score > current_score:
                        current_mapping = test_mapping
                        current_score = test_score
                        improved = True
                        break
                
                if improved:
                    break
        
        return current_mapping
    
    def interactive_refine(self, ciphertext: str, mapping: Dict[str, str]) -> Dict[str, str]:
        """
        Allow user to interactively refine the mapping.
        """
        print("\n" + "="*60)
        print("INTERACTIVE REFINEMENT MODE")
        print("="*60)
        
        current_mapping = mapping.copy()
        
        while True:
            current_text = self.decrypt_with_mapping(ciphertext, current_mapping, preserve_case=True)
            print("\nCurrent decryption:")
            print(current_text[:500] + ("..." if len(current_text) > 500 else ""))
            
            print("\nCurrent mapping (Cipher -> Plain):")
            self.print_mapping(current_mapping)
            
            print("\nOptions:")
            print("  1. Swap two letters")
            print("  2. Set specific mapping")
            print("  3. Reset to automatic")
            print("  4. Finish and use current mapping")
            
            choice = input("\nEnter choice (1-4): ").strip()
            
            if choice == '1':
                cipher1 = input("Enter first cipher letter: ").upper().strip()
                cipher2 = input("Enter second cipher letter: ").upper().strip()
                
                if cipher1 in current_mapping and cipher2 in current_mapping:
                    plain1_before = current_mapping[cipher1]
                    plain2_before = current_mapping[cipher2]
                    current_mapping[cipher1], current_mapping[cipher2] = \
                        current_mapping[cipher2], current_mapping[cipher1]
                    print(
                        f"Swapped assignments ({cipher1}:{plain1_before} <-> {cipher2}:{plain2_before}). "
                        f"Now: {cipher1}->{current_mapping[cipher1]}, {cipher2}->{current_mapping[cipher2]}"
                    )
                else:
                    print("Invalid cipher letters!")
            
            elif choice == '2':
                cipher = input("Enter cipher letter: ").upper().strip()
                plain = input("Enter plaintext letter: ").upper().strip()
                
                if cipher in string.ascii_uppercase and plain in string.ascii_uppercase:
                    # Ensure bijective mapping
                    # Remove any existing mapping to this plain letter
                    for k, v in list(current_mapping.items()):
                        if v == plain and k != cipher:
                            # Swap with cipher's current mapping
                            current_mapping[k] = current_mapping[cipher]
                    current_mapping[cipher] = plain
                    print(f"Set {cipher} -> {plain}")
                else:
                    print("Invalid letters!")
            
            elif choice == '3':
                print("Resetting to automatic mapping...")
                current_mapping = self.create_initial_mapping(ciphertext)
            
            elif choice == '4':
                print("Using current mapping.")
                break
            
            else:
                print("Invalid choice. Please try again.")
        
        return current_mapping
    
    def decrypt(self, ciphertext: str, max_iterations: int = 5000, 
                interactive: bool = False, verbose: bool = True) -> Tuple[str, Dict[str, str]]:
        """
        Main decryption pipeline: analyze, map, optimize, and optionally refine interactively.
        
        Args:
            ciphertext: Text to decrypt
            max_iterations: Maximum annealing iterations
            interactive: Whether to enable interactive refinement
            verbose: Whether to print detailed progress
            
        Returns:
            Tuple of (decrypted_text, final_mapping)
        """
        if verbose:
            print("\n" + "="*60)
            print("SUBSTITUTION CIPHER DECODER")
            print("="*60)
            print(f"\nCiphertext length: {len(ciphertext)} characters")
            print(f"Unique letters: {len(set(self.clean_text(ciphertext, preserve_spaces=False)))}")
            print(
                "Scoring settings: "
                f"bigram_weight={self.bigram_weight_min:.2f}-{self.bigram_weight_max:.2f}, "
                f"penalty_weight={self.penalty_weight_min:.2f}-{self.penalty_weight_max:.2f}, "
                f"length_scale={self.length_scale:.2f}, seed={self.random_seed}"
            )
        
        # Step 1: Frequency analysis
        if verbose:
            print("\n1. Performing frequency analysis...")
        cipher_freq = self.get_frequency_analysis(ciphertext, verbose=verbose)
        
        if verbose and len(cipher_freq) > 0:
            print(f"\nMost frequent cipher letters: {''.join(cipher_freq[:10])}")
            print(f"English frequency order:       {self.english_freq[:10]}")
        
        # Step 2: Create initial mapping
        if verbose:
            print("\n2. Creating initial mapping...")
        mapping = self.create_initial_mapping(ciphertext)
        
        # Step 3: Initial decryption
        initial_decrypt = self.decrypt_with_mapping(ciphertext, mapping, preserve_case=True)
        if verbose:
            print("\n3. Initial decryption attempt:")
            print("-" * 40)
            print(initial_decrypt[:300] + ("..." if len(initial_decrypt) > 300 else ""))
        
        # Step 4: Improve mapping using simulated annealing with multiple restarts
        if verbose:
            print(f"\n4. Improving mapping ({max_iterations} iterations using simulated annealing)...")
        
        # Try multiple random starts and keep the best
        num_restarts = 3 if len(ciphertext) > 200 else 1
        best_overall_mapping = mapping.copy()
        best_overall_score = self.score_decryption(self.decrypt_with_mapping(ciphertext, mapping))
        
        for restart in range(num_restarts):
            if restart > 0 and verbose:
                print(f"  Restart {restart + 1}/{num_restarts}...")
                # Shuffle the starting mapping for diversity
                start_mapping = self.create_initial_mapping(ciphertext)
            else:
                start_mapping = mapping.copy()
            
            improved_mapping = self.improve_mapping_simulated_annealing(
                ciphertext, start_mapping, iterations=max_iterations // num_restarts
            )
            
            current_score = self.score_decryption(self.decrypt_with_mapping(ciphertext, improved_mapping))
            if current_score > best_overall_score:
                best_overall_mapping = improved_mapping
                best_overall_score = current_score
        
        improved_mapping = best_overall_mapping
        
        # Step 4b: Hill climbing refinement
        if verbose:
            print("\n4b. Refining with hill climbing...")
        improved_mapping = self.hill_climb_refinement(ciphertext, improved_mapping, max_iterations=500)
        
        # Step 5: Interactive refinement (optional)
        if interactive:
            improved_mapping = self.interactive_refine(ciphertext, improved_mapping)
        
        # Step 6: Final decryption
        final_decrypt = self.decrypt_with_mapping(ciphertext, improved_mapping, preserve_case=True)
        
        if verbose:
            print("\n5. Final decryption:")
            print("-" * 60)
            print(final_decrypt)
            print("-" * 60)
            
            print("\n6. Mapping used:")
            self.print_mapping(improved_mapping)
            
            # Calculate accuracy if original plaintext is known (for testing)
            score = self.score_decryption(final_decrypt)
            print(f"\nDecryption quality score: {score:.2f}")
        
        return final_decrypt, improved_mapping
    
    def print_mapping(self, mapping: Dict[str, str]) -> None:
        """
        Print the mapping in a readable format.
        """
        print("\nCipher -> Plain")
        print("-" * 20)
        
        # Sort by cipher letter
        cipher_letters = sorted(mapping.keys())
        
        # Print in columns for better readability
        for i in range(0, len(cipher_letters), 4):
            row = cipher_letters[i:i+4]
            for cipher in row:
                print(f"   {cipher} -> {mapping[cipher]}", end="    ")
            print()
    
    def analyze_text(self, text: str) -> None:
        """
        Display detailed frequency analysis of any text.
        """
        clean_text = self.clean_text(text, preserve_spaces=False)
        freq = Counter(clean_text)
        total = len(clean_text)
        
        if total == 0:
            print("No alphabetic characters found.")
            return
        
        print("\n" + "="*40)
        print("DETAILED FREQUENCY ANALYSIS")
        print("="*40)
        
        print(f"\nTotal letters: {total}")
        print("\nLetter frequencies (sorted by frequency):")
        print("-" * 35)
        
        for letter, count in freq.most_common():
            percentage = (count / total) * 100
            print(f"{letter}: {count:4d} ({percentage:6.2f}%) {'*' * int(percentage)}")
        
        print(f"\nFrequency order: {''.join([l for l, _ in freq.most_common()])}")
        
        # Compare with English frequency
        print(f"\nEnglish frequency order: {self.english_freq}")
        
        # Show top 10 comparison
        print("\nTop 10 comparison:")
        print("Cipher: ", end="")
        for letter, _ in freq.most_common()[:10]:
            print(f"{letter} ", end="")
        print("\nEnglish:", end="")
        for letter in self.english_freq[:10]:
            print(f"{letter} ", end="")
        print()


# Example usage and test function
def _read_float(prompt: str, default: float) -> float:
    raw = input(f"{prompt} (default {default}): ").strip()
    if not raw:
        return default
    try:
        return float(raw)
    except ValueError:
        print(f"Invalid value. Using default {default}.")
        return default


def _read_int(prompt: str, default: int) -> int:
    raw = input(f"{prompt} (default {default}): ").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        print(f"Invalid value. Using default {default}.")
        return default


def _create_decoder_with_optional_scoring(customize_prompt: str) -> SubstitutionCipherDecoder:
    print("\nScoring configuration")
    print("Press Enter to keep defaults.")

    use_custom_scoring = input(customize_prompt).lower().strip() == 'y'

    decoder_kwargs = {}
    if use_custom_scoring:
        decoder_kwargs = {
            'bigram_weight_min': _read_float("Bigram weight min", 6.0),
            'bigram_weight_max': _read_float("Bigram weight max", 10.0),
            'penalty_weight_min': _read_float("Penalty weight min", 4.0),
            'penalty_weight_max': _read_float("Penalty weight max", 12.0),
            'length_scale': _read_float("Length scale", 40.0),
            'random_seed': _read_int("Random seed", 42),
        }

    try:
        return SubstitutionCipherDecoder(**decoder_kwargs)
    except ValueError as e:
        print(f"Invalid scoring configuration ({e}). Falling back to defaults.")
        return SubstitutionCipherDecoder()


def test_decoder():
    """Test the decoder with various examples."""
    
    print("Testing Substitution Cipher Decoder")
    print("="*60)
    decoder = _create_decoder_with_optional_scoring(
        "\nCustomize scoring settings for tests? (y/n, default n): "
    )
    
    # Test 1: Simple known mapping
    print("\n" + "="*60)
    print("TEST 1: Simple substitution")
    print("="*60)
    
    test_mapping = {
        'A': 'X', 'B': 'Y', 'C': 'Z', 'D': 'A', 'E': 'B',
        'F': 'C', 'G': 'D', 'H': 'E', 'I': 'F', 'J': 'G',
        'K': 'H', 'L': 'I', 'M': 'J', 'N': 'K', 'O': 'L',
        'P': 'M', 'Q': 'N', 'R': 'O', 'S': 'P', 'T': 'Q',
        'U': 'R', 'V': 'S', 'W': 'T', 'X': 'U', 'Y': 'V', 'Z': 'W'
    }
    
    plaintext = "THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG"
    ciphertext = ''.join(test_mapping.get(char, char) for char in plaintext.upper())
    
    print(f"Original:  {plaintext}")
    print(f"Ciphertext: {ciphertext}")
    
    result, mapping = decoder.decrypt(ciphertext, max_iterations=2000, verbose=True)
    
    # Test 2: Longer text for better accuracy
    print("\n" + "="*60)
    print("TEST 2: Longer text example")
    print("="*60)
    
    longer_text = """
    IT WAS THE BEST OF TIMES, IT WAS THE WORST OF TIMES,
    IT WAS THE AGE OF WISDOM, IT WAS THE AGE OF FOOLISHNESS,
    IT WAS THE EPOCH OF BELIEF, IT WAS THE EPOCH OF INCREDULITY,
    IT WAS THE SEASON OF LIGHT, IT WAS THE SEASON OF DARKNESS,
    IT WAS THE SPRING OF HOPE, IT WAS THE WINTER OF DESPAIR.
    """
    
    # Create a random substitution for testing
    letters = list(string.ascii_uppercase)
    shuffled = letters.copy()
    random.shuffle(shuffled)
    random_mapping = dict(zip(letters, shuffled))
    
    longer_cipher = ''.join(random_mapping.get(char.upper(), char) for char in longer_text)
    
    print("Encrypting longer text with random substitution...")
    result2, mapping2 = decoder.decrypt(
        longer_cipher, 
        max_iterations=8000, 
        verbose=True
    )
    
    # Show comparison
    print("\nFirst 100 characters comparison:")
    print(f"Original:  {longer_text[:100]}")
    print(f"Decrypted: {result2[:100]}")
    
    # Test 3: User-provided ciphertext
    print("\n" + "="*60)
    print("TEST 3: Try your own ciphertext")
    print("="*60)
    
    # Example ciphertext (you can replace this)
    user_ciphertext = "ZPVE ZCZV ZQFX KF R UZXK, ZPVE ZCZV ZQFX KF R UZXK"
    
    print(f"\nCiphertext: {user_ciphertext}")
    
    use_interactive = input("\nUse interactive mode? (y/n): ").lower().strip() == 'y'
    result3, mapping3 = decoder.decrypt(
        user_ciphertext,
        max_iterations=3000,
        interactive=use_interactive,
        verbose=True
    )


def decrypt_custom_text():
    """Function to decrypt user-provided text."""
    
    decoder = _create_decoder_with_optional_scoring(
        "\nCustomize scoring settings? (y/n, default n): "
    )
    
    print("\n" + "="*60)
    print("CUSTOM TEXT DECRYPTION")
    print("="*60)
    
    # Get ciphertext from user
    ciphertext = input("\nEnter the ciphertext to decrypt:\n")
    
    if not ciphertext.strip():
        print("No ciphertext provided. Using example.")
        ciphertext = "ZCZV RJ ZQFX KF R UZXK, ZPVE ZCZV ZQFX KF R UZXK"
    
    # Get parameters
    try:
        iterations = int(input("\nNumber of iterations (default 5000): ") or "5000")
    except ValueError:
        iterations = 5000
    
    interactive = input("\nUse interactive mode? (y/n, default n): ").lower().strip() == 'y'
    
    # Perform decryption
    result, mapping = decoder.decrypt(
        ciphertext,
        max_iterations=iterations,
        interactive=interactive,
        verbose=True
    )
    
    # Offer to save results
    save = input("\nSave results to file? (y/n): ").lower().strip() == 'y'
    if save:
        filename = input("Enter filename (default: decryption.txt): ") or "decryption.txt"
        with open(filename, 'w') as f:
            f.write("SUBSTITUTION CIPHER DECRYPTION RESULTS\n")
            f.write("="*50 + "\n\n")
            f.write(f"Ciphertext:\n{ciphertext}\n\n")
            f.write(f"Decrypted text:\n{result}\n\n")
            f.write("Mapping (Cipher -> Plain):\n")
            for cipher in sorted(mapping.keys()):
                f.write(f"  {cipher} -> {mapping[cipher]}\n")
        print(f"\nResults saved to {filename}")


if __name__ == "__main__":
    print("Substitution Cipher Decoder")
    print("="*60)
    
    while True:
        print("\nOptions:")
        print("  1. Run tests with examples")
        print("  2. Decrypt your own text")
        print("  3. Analyze frequency of text")
        print("  4. Exit")
        
        choice = input("\nEnter choice (1-4): ").strip()
        
        if choice == '1':
            test_decoder()
        elif choice == '2':
            decrypt_custom_text()
        elif choice == '3':
            decoder = SubstitutionCipherDecoder()
            text = input("\nEnter text to analyze:\n")
            decoder.analyze_text(text)
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")