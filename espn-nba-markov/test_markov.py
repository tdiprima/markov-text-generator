import pytest

import markov
from markov import build_model, ensure_nltk_data, generate_sentence, transform_article


def run_main(monkeypatch, *args):
    monkeypatch.setattr('sys.argv', ['markov.py', *map(str, args)])
    markov.main()


def test_transform_placeholders():
    out = transform_article('He paid $12.50 for 3 tickets, scoring 4.5 points.')
    assert 'PRICE' in out and 'INTEGER' in out and 'FLOAT' in out


@pytest.mark.parametrize('text, expected', [
    ('$20', 'PRICE'),
    ('$12.50', 'PRICE'),
    ('$1,200.50', 'PRICE'),
    ('$1,200,000.', 'PRICE .'),
    ('$20, 30', 'PRICE INTEGER'),
    ('$1,2000', 'PRICE INTEGER'),
])
def test_transform_prices(text, expected):
    assert transform_article(text).split() == expected.split()


def test_generate():
    ensure_nltk_data()
    states = build_model('The cat sat. The dog ran. The cat ran.')
    assert states['<start>'] == ['the', 'the', 'the']
    sentence = generate_sentence(states, 10)
    assert sentence.startswith('The ') and sentence.endswith('.')


@pytest.mark.parametrize('text', ['---', ',,,', '.'])
def test_no_usable_words(monkeypatch, capsys, tmp_path, text):
    path = tmp_path / 'corpus.txt'
    path.write_text(text)
    with pytest.raises(SystemExit):
        run_main(monkeypatch, '--file', path)
    assert 'No usable words' in capsys.readouterr().err


@pytest.mark.parametrize('flag, value', [('--max-words', 0), ('--sentences', -1)])
def test_rejects_out_of_range(monkeypatch, capsys, flag, value):
    with pytest.raises(SystemExit):
        run_main(monkeypatch, '--file', 'unused', flag, value)
    assert 'must be at least' in capsys.readouterr().err


def test_tokenizer_download_failure(monkeypatch, capsys):
    def missing(resource):
        raise LookupError(resource)
    monkeypatch.setattr(markov.nltk.data, 'find', missing)
    monkeypatch.setattr(markov.nltk, 'download', lambda *args, **kwargs: False)
    with pytest.raises(SystemExit):
        run_main(monkeypatch, '--file', 'unused')
    assert 'nltk.downloader punkt_tab' in capsys.readouterr().err
