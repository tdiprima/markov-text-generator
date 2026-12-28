import os
from types import SimpleNamespace

import pytest

import ngram_markov
from ngram_markov import (
    DEFAULT_PATH, DEFAULT_URL, cache_path, clean_words, download_novel, generate_story, make_markov_model,
)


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


def fake_response(monkeypatch, text):
    response = SimpleNamespace(text=text, raise_for_status=lambda: None)
    monkeypatch.setattr(ngram_markov.requests, 'get', lambda url, timeout: response)


def test_download_publishes_complete_file(monkeypatch, tmp_path):
    fake_response(monkeypatch, 'whole novel')
    path = tmp_path / 'corpus.txt'
    download_novel('https://example.com', str(path))
    assert path.read_text(encoding='utf-8') == 'whole novel'
    assert list(tmp_path.iterdir()) == [path]


# '\ud800' cannot be encoded as UTF-8, so the write itself fails
@pytest.mark.parametrize('text', ['', ' \n', 'x' * 100_000 + '\ud800'])
def test_failed_download_leaves_no_files(monkeypatch, tmp_path, text):
    fake_response(monkeypatch, text)
    with pytest.raises(ValueError):
        download_novel('https://example.com', str(tmp_path / 'corpus.txt'))
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('flag, value', [('--n-gram', '0'), ('--n-gram', '-5'), ('--limit', '-1')])
def test_rejects_out_of_range(monkeypatch, capsys, flag, value):
    monkeypatch.setattr('sys.argv', ['ngram_markov.py', '--file', 'unused', flag, value])
    with pytest.raises(SystemExit):
        ngram_markov.main()
    assert 'must be at least' in capsys.readouterr().err
