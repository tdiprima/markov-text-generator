from ngram_markov import clean_words, generate_story, make_markov_model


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
