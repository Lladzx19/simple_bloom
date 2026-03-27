'''
Basic sample set of tests
Very Basic set of functionality tests. Plenty more to add

#TODO: Input/Output type testing
#TODO: Test hashing mechanisms

'''
from bloom import bloomFilter

#TODO: Example test of constraints, many more free variables to test for.
def test_from_constraints_hash_invariance():
    vocab_size = 100
    bloomfield = bloomFilter.fromConstraints(max_elements=vocab_size*2)
    bloomfield_2 = bloomFilter.fromConstraints(max_elements=vocab_size)

    num_hashes_1 = len(bloomfield.hash_list)
    num_hashes_2 = len(bloomfield_2.hash_list)
    
    #Number of Hashes is invariant to max elements, only to bits_per_entry
    assert(num_hashes_1 == num_hashes_2)

def test_hash_limiter_windows():
    bloomfield = bloomFilter(bitmap_length=100, num_hashes=500)

    #Ensure hashes capped at 12 
    #TODO: Exact number varies by platform
    assert(len(bloomfield.hash_list) < 13)

def test_insertion():
    bloomfield = bloomFilter(bitmap_length=100, num_hashes=3)
    bloomfield.insert("test_word")

    #False Negative not Possible with Bloom Filter
    assert(bloomfield.check_membership("test_word") == True)

def test_saturation():
    bloomfield = bloomFilter(bitmap_length=100, num_hashes=3)
    pre_insert_saturation = bloomfield.check_saturation()

    bloomfield.insert("test_word")
    post_insert_saturation = bloomfield.check_saturation()

    #First Insertion must raise filter saturation
    assert(pre_insert_saturation < post_insert_saturation)

if __name__ == "__main__":
    test_from_constraints_hash_invariance()
    test_hash_limiter_windows()
    test_insertion()
    test_saturation()