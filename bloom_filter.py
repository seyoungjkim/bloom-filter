import math
import mmh3

class BloomFilter:
    def __init__(self, target_capacity: int, false_positive_rate: float = 0.01, hash_seed: int = 0) -> None:
        # See ://en.wikipedia.org/wiki/Bloom_filter#Optimal_number_of_hash_functions
        # Let epsilon = false_positive_rate, n = target_capacity, k = optimal # of hash functions, m = optional # of bits
        # k = -ln(epsilon) / ln(2)
        # m = -nln(epsilon) / ln(2)^2
        self.num_hash_functions = math.ceil(-math.log(false_positive_rate) / math.log(2))
        self.num_bits = math.ceil(-target_capacity * math.log(false_positive_rate) / math.log(2) ** 2)

        # Initialize byte array, which we can use as a bit array
        self.bit_array = bytearray(math.ceil(self.num_bits / 8))

        # Optional. Allows client to set an alternate seed for the hash function.
        self.hash_seed = hash_seed

    # Generate the bit positions through hashing.
    def _calculate_hashed_bits(self, value: str) -> list[int]:
        encoded_value = value.encode("utf-8")
        h1, h2 = mmh3.hash64(encoded_value, seed=self.hash_seed, signed=False)

        # See Kirsch-Mitzenmacher method: https://www.eecs.harvard.edu/~michaelm/postscripts/tr-02-05.pdf
        # To generate the i-th hash, we can combine 2 hashes:
        # g_i(x) = (h_1(x) + ih_2(x)) % m
        return [(h1 + i * h2) % self.num_bits for i in range(self.num_hash_functions)]

    # Add value to the set.
    def add(self, value: str) -> None:
        for pos in self._calculate_hashed_bits(value):
            # index into correct byte and bitwise OR
            self.bit_array[pos // 8] |= 1 << (pos % 8)

    # Check if set contains value. This function may return false positives, but never false negatives.
    def contains(self, value: str) -> bool:
        return all(
            self.bit_array[pos // 8] & (1 << (pos % 8))
            for pos in self._calculate_hashed_bits(value)
        )


# De-duplicates data with a Bloom filter. Since this is probabilistic, it's possible some items will
# be dropped entirely. Default false positive rate for the Bloom filter is 0.01%.
def deduplicate_dataset(data: list[str], false_positive_rate = 0.0001) -> list[str]:
    bf = BloomFilter(len(data), false_positive_rate)
    deduped_data = []
    for item in data:
        if not bf.contains(item):
            deduped_data.append(item)
        bf.add(item)
    return deduped_data
