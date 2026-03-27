'''
Implementation of BloomFilter and Small Input loop to interface with it.

Alternatives considered:
More Hashes - It seems list majority of use cases are covered by hashlib, cut can add more as needed.
Could have made hash_functions a class of some sort but seemed overkill

TODO:
    More aggresive type and value checking / matchup. (Depends on use case)
    More options for hashing (probably not needed)
'''

from bitmap import BitMap
import sys
import hashlib
import math

def hash_wrapper(value, hash_type):
    '''
    Wraps the hashlib library - Hashes a new value with a hashtype

    Returns - Integer representation of hash result
    #TODO: Can probably make the hashing functions a class to be used by bloomfilter
    #TODO: Can decouple from hashlib
    '''
    hash_function = hashlib.new(hash_type)
    hash_function.update(value)

    hash_value = hash_function.digest()
    hash_index = int.from_bytes(hash_value, byteorder='big')

    return hash_index

def input_encode(val):
    '''
    Input checking function for values that enter a bloom filter. 
    Can be decided on a per-filter basis and provided to the constructor

    Returns: Encoded version of input if sucessful, None otherwise
    #TODO: Make this not hard-coded in BloomFilter class below
    '''
    try:
        if type(val) == str: 
            encoded = val.encode('utf-8')
            return encoded
        else:
            print(f"Converted {val} to string")
            encoded = str(val).encode('utf-8')
            return encoded

    except ValueError as e:
        print(f"Cannot convert {val} to string, Not Inserted [ValueError]")
        return None

    except AttributeError as e:
        print(f"Cannot encode {val}, Not Inserted [AttributeError]")
        return None

class bloomFilter():
    '''
    UTF-8 Encoded String Bloom Filter
    '''
    #Filter out Shake hash algorithms
    hash_options = [x for x in list(hashlib.algorithms_guaranteed) if not x.startswith('shak')]

    def __init__(self, bitmap_length, num_hashes=3):
        self.bitmap = BitMap(bitmap_length)

        if num_hashes > len(self.hash_options):
            num_hashes = len(self.hash_options)
            print(f"Requesting too many num_hashes, limiting to {num_hashes}")

        self.hash_list = self.hash_options[:num_hashes]

    @classmethod
    def fromConstraints(cls, max_elements, bits_per_element=6, num_hashes=None, falsepositive_rate=0):
        '''
        Alternate constructor for the bloom filter for users that want to provide constraints 
        instead of hard-coded bloom filter.

        Returns: BloomFilter 

        Flase Positive Formula:
        n = max_elements
        m = bitmap_length
        k = num_hashes
        error = (1 - e ^ ( (- k * n )/m)) ^ k

        TODO: Alternative combinations of constraints to build filter (such as optimize for false positives)
        TODO: Proper Checks of the incoming parameters to make sure positive, etc.
        '''
        bitmap_length = max(bits_per_element * max_elements, 100)

        if not num_hashes:
            #Based on approximate k_opt = m/n * ln(2)
            num_hashes = int(bits_per_element * math.log(2))

        num_hases = max(num_hashes, len(cls.hash_options))

        #Error Rate Definition
        error_rate = (1 - ( math.exp(-1 * (1 / bits_per_element) * num_hashes))) ** num_hashes
        print(f"Error rate is {error_rate}")

        return cls(bitmap_length, num_hashes)


    def check_saturation(self):
        '''
        Check Saturation of BloomFilter so can decide when adding/checking words not as reliable

        Returns: Percentage of bits set in the bitmap
        '''
        return self.bitmap.count() / self.bitmap.size()

    def insert(self, entry):
        '''
        Insert a new string into our bloom filter
        '''
        encoded_input = input_encode(entry)
        if encoded_input:

            for hash_type in self.hash_list:
                #TODO: Better way than just modulo?
                position = hash_wrapper(encoded_input, hash_type) % self.bitmap.size()
                self.bitmap.set(position)

    def check_membership(self, entry):
        '''
        Check a string for set membership. False positives possible.

        Returns: Boolean of set membership in filter
        '''
        encoded_input = input_encode(entry)
        if encoded_input:

            for hash_type in self.hash_list:
                #TODO: Better way than just modulo?
                position = hash_wrapper(encoded_input, hash_type) % self.bitmap.size()
                
                if not self.bitmap.test(position):
                    return False

            return True

    #TODO: Make some bulk/parallel implementations of the same operations
    def bulk_insert(self, entries):
        return NotImplementedError

    def bulk_check_membership(self, entries):
        return NotImplementedError

def ingest_mock_dictionary(bloom_filter, dict_path, vocab=1000):
    '''
    Ingests a basic dictionary to mock a spellchecker/set checker
    '''
    with open(dict_path, 'r') as f:
        line = f.readline()
        word_count = 0

        while line and word_count < vocab:
            word = line.split()[0].strip()

            bloom_filter.insert(word)
            word_count += 1

            line = f.readline()

def query_loop(bloom_filter):
    '''
    Basic Python UI Loop to demo implementation
    '''

    saturation = bloom_filter.check_saturation()
    while(True):
        user_input_raw = input(f"\nEnter a word for bloom filter [{saturation:0.3f} Sat.]: ").split()

        if len(user_input_raw) > 1:
            print("No spaces allowed...")
            continue
        else:
            user_input = user_input_raw[0].strip()

        if bloom_filter.check_membership(user_input):
            print(f"{user_input} was in filter!")
        else:
            print(f"{user_input} was not in filter, added")
            bloom_filter.insert(user_input)

        saturation = bloom_filter.check_saturation()

if __name__ == "__main__":
    vocab_size = 500

    #bloomfield = bloomFilter(bitmap_length=100, num_hashes=3)
    bloomfield = bloomFilter.fromConstraints(max_elements=vocab_size*2)

    #Word Counts from https://norvig.com/ngrams/ MIT LICENSE
    ingest_mock_dictionary(bloomfield, "count_1w.txt", vocab_size)

    query_loop(bloomfield)