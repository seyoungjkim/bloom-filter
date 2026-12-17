from bloom_filter import BloomFilter, deduplicate_dataset


class TestBloomFilterInit:
    def test_computes_num_hash_functions(self):
        bf = BloomFilter(1000, 0.01)
        expected_k = 7
        assert bf.num_hash_functions == expected_k

    def test_computes_num_bits(self):
        bf = BloomFilter(1000, 0.01)
        expected_m = 9586
        assert bf.num_bits == expected_m

    def test_bit_array_starts_empty(self):
        bf = BloomFilter(100)
        assert all(b == 0 for b in bf.bit_array)

    def test_larger_capacity_more_bits(self):
        bf_small = BloomFilter(100)
        bf_large = BloomFilter(10000)
        assert bf_large.num_bits > bf_small.num_bits

    def test_stricter_false_pos_rate_more_bits_and_hashes(self):
        bf_loose = BloomFilter(1000, 0.1)
        bf_strict = BloomFilter(1000, 0.001)
        assert bf_strict.num_bits > bf_loose.num_bits
        assert bf_strict.num_hash_functions > bf_loose.num_hash_functions


class TestBloomFilterCalculateHashedBits:
    def test_hash_is_deterministic(self):
        bf = BloomFilter(100)
        assert bf._calculate_hashed_bits("abc") == bf._calculate_hashed_bits("abc")

    def test_different_values_different_hashes(self):
        bf = BloomFilter(1000)
        assert bf._calculate_hashed_bits("abc") != bf._calculate_hashed_bits("xyz")

    def test_all_positions_within_bit_array(self):
        bf = BloomFilter(10)
        positions = bf._calculate_hashed_bits("this is a longer string than any other string i've created here")
        assert all(0 <= pos < bf.num_bits for pos in positions)


class TestBloomFilterContains:
    def test_contains_added_item(self):
        bf = BloomFilter(100)
        bf.add("hello")
        assert bf.contains("hello")

    def test_does_not_contain_absent_item(self):
        bf = BloomFilter(1000, 0.00001) # this test is technically flaky but has <0.001% chance of failing
        bf.add("hello")
        assert bf.contains("hello")
        assert not bf.contains("world")

    def test_multiple_adds_idempotent(self):
        bf = BloomFilter(100)
        bf.add("dup")
        bf.add("dup")
        assert bf.contains("dup")
    
    def test_empty_string(self):
        bf = BloomFilter(100)
        bf.add("")
        assert bf.contains("")

    def test_unicode_item(self):
        bf = BloomFilter(100)
        bf.add("안녕")
        assert bf.contains("안녕")

    def test_no_false_negatives(self):
        bf = BloomFilter(500)
        words = [f"word_{i}" for i in range(1000)]
        for w in words:
            bf.add(w)
        for w in words:
            assert bf.contains(w), f"False negative for {w}"

    def test_false_positive_rate_within_bounds(self):
        expected_capacity = 100
        given_false_positive_rate = 0.05
        bf = BloomFilter(expected_capacity, given_false_positive_rate)
        for i in range(expected_capacity):
            bf.add(f"item_{i}")
        # Check items that were never added
        num_false_positives = 0
        for i in range(expected_capacity, 2 * expected_capacity):
            if bf.contains(f"item_{i}"):
                num_false_positives += 1
        # Allow 3x tolerance to avoid flakiness
        assert 0 < (num_false_positives / expected_capacity) < given_false_positive_rate * 3


class TestDeduplicateDataset:
    def test_empty_list(self):
            assert deduplicate_dataset([]) == []

    def test_empty_string(self):
            data = ["", "hello", ""]
            assert deduplicate_dataset(data) == ["", "hello"]

    def test_no_duplicates_unchanged(self):
        data = ["a", "b", "c"]
        assert deduplicate_dataset(data) == ["a", "b", "c"]

    def test_all_duplicates_keeps_one(self):
        data = ["x", "x", "x"]
        assert deduplicate_dataset(data) == ["x"]

    def test_removes_duplicates(self):
        data = ["a", "b", "a", "c", "b"]
        assert deduplicate_dataset(data) == ["a", "b", "c"]

    def test_large_dataset_no_false_negatives(self):
        data = [f"item_{i}" for i in range(1000)] + [f"item_{i}" for i in range(1000)]
        result = deduplicate_dataset(data)
        assert len(result) == 1000
        assert result == [f"item_{i}" for i in range(1000)]
