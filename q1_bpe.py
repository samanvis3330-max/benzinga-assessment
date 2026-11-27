from collections import Counter, defaultdict
from heapq import heapify, heappop, heappush

def merge_pair(symbols, pair):
    merged = []
    i = 0

    while i < len(symbols):
        if i + 1 < len(symbols) and (symbols[i], symbols[i + 1]) == pair:
            merged.append(symbols[i] + symbols[i + 1])
            i += 2
        else:
            merged.append(symbols[i])
            i += 1

    return tuple(merged)


def encode(word, merges):
    symbols = tuple(word)

    for pair in merges:
        symbols = merge_pair(symbols, pair)

    return list(symbols)

def count_pairs(symbols):
    return Counter(zip(symbols, symbols[1:]))


def train(corpus, num_merges):
    words = [tuple(word) for word, _ in corpus]
    pair_counts = Counter()
    pair_words = defaultdict(set)

    for index, (_, frequency) in enumerate(corpus):
        for pair, occurrences in count_pairs(words[index]).items():
            pair_counts[pair] += occurrences * frequency
            pair_words[pair].add(index)

    heap = [(-count, pair) for pair, count in pair_counts.items() if count > 1]
    heapify(heap)
    merges = []

    while heap and len(merges) < num_merges:
        negative_count, pair = heappop(heap)
        if -negative_count != pair_counts[pair]:
            continue

        merges.append(pair)
        affected_words = list(pair_words[pair])
        changed_pairs = set()

        for index in affected_words:
            frequency = corpus[index][1]
            old_counts = count_pairs(words[index])
            words[index] = merge_pair(words[index], pair)
            new_counts = count_pairs(words[index])

            for neighbor in old_counts.keys() | new_counts.keys():
                difference = new_counts[neighbor] - old_counts[neighbor]
                if difference == 0:
                    continue

                pair_counts[neighbor] += difference * frequency
                changed_pairs.add(neighbor)

                if new_counts[neighbor]:
                    pair_words[neighbor].add(index)
                else:
                    pair_words[neighbor].discard(index)

        for changed_pair in changed_pairs:
            count = pair_counts[changed_pair]
            if count > 1:
                heappush(heap, (-count, changed_pair))

    return merges

if __name__ == "__main__":
    assert merge_pair(tuple("lowest"), ("e", "s")) == ("l", "o", "w", "es", "t")
    assert merge_pair(tuple("aaa"), ("a", "a")) == ("aa", "a")
    print("Both merge checks passed.")

    rules = [("e", "s"), ("es", "t"), ("l", "o"), ("lo", "w")]
    assert encode("lowest", rules) == ["low", "est"]
    assert encode("newer", rules) == ["n", "e", "w", "e", "r"]
    print("Both encoding checks passed.")

    corpus = [("low", 5), ("lower", 2), ("newest", 6), ("widest", 3)]
    learned_rules = train(corpus, 4)

    assert learned_rules == rules
    assert encode("lowest", learned_rules) == ["low", "est"]
    assert train([("ab", 1)], 5) == []

    print("Training checks passed.")

    