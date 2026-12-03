import os

from ngram_markov import DEFAULT_PATH, DEFAULT_URL, cache_path, clean_words, generate_story, make_markov_model


def test_model_probabilities():
    words = clean_words(['a b c a b d a b c'])
    model = make_markov_model(words, n_gram=2)
    # last state is truncated at the corpus end, as in the article
    assert model['a b'] == {'c a': 1 / 3, 'd a': 1 / 3, 'c': 1 / 3}
    for transitions in model.values():
        assert abs(sum(transitions.values()) - 1) < 1e-9


def test_generate_stops_at_dead_end():
    model = {'x': {'y': 1.0}}
    assert generate_story(model, limit=10, start='x') == 'x y'


def test_cache_path_per_url():
    assert cache_path(DEFAULT_URL) == DEFAULT_PATH
    a, b = cache_path('https://example.com/a.txt'), cache_path('https://example.com/../b.txt')
    assert a != b != DEFAULT_PATH
    assert os.path.dirname(b) == os.path.dirname(DEFAULT_PATH)
