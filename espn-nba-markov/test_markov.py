from markov import build_model, ensure_nltk_data, generate_sentence, transform_article


def test_transform_placeholders():
    out = transform_article('He paid $12.50 for 3 tickets, scoring 4.5 points.')
    assert 'PRICE' in out and 'INTEGER' in out and 'FLOAT' in out


def test_generate():
    ensure_nltk_data()
    states = build_model('The cat sat. The dog ran. The cat ran.')
    assert states['<start>'] == ['the', 'the', 'the']
    sentence = generate_sentence(states, 10)
    assert sentence.startswith('The ') and sentence.endswith('.')
