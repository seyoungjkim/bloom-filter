# README
## Setup
`pip install -r requirements.txt` should work.

## Approach
- `bloom_filter.py`:
  - Implements a Bloom filter as described in https://en.wikipedia.org/wiki/Bloom_filter. I relied on Wikipedia formulae to calculate the optimal number of hash functions and bits.
  - Hashes with Python's MurmurHash library using the Kirsch-Mitzenmacher approach.
- `main.py`:
  - Generates a data file with duplicates.
  - Tests de-duplicating the file data with Bloom filters with different false positive rates (10%, 1%, 0.01%).

## AI Usage
- Gemini search for generating Bloom filter hash functions explained the Kirsch-Mitzenmacher optimization and pointed me toward Python's MurmurHash library.
- Allowed Claude Code to create unit tests, which I then manually reviewed and revised.
- For testing large-scale dataset deduplication, I prompted Claude Code to write code 1) generates a .txt file with duplicates, 2) uses a Bloom filter to check for set membership in order to deduplicate items. I then refined this scripts to compare how Bloom filters compare against the built-in Python set data structure in terms of speed and number of dropped unique items.

## TODO
If I had more time, I would:
- Test on real-world datasets
- See how I might implement memory usage benchmarking
- Compare the performance of different hashing functions
- Be able to pass in false positive rate, capacity etc. as command-line arguments
- Add helper for add/contains in dedupe function
