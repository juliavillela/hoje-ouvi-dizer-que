import re

from auto.collect.note_snippets import note_snippet_extractor


def helper_extract(text: str, start: re.Match | None, end: re.Match | None):
    if not start or not end:
        return None
    else:
        return text[start.span()[1] : end.span()[0]]


#  ---- test content extraction results
def test_random_string_returns_empty():
    content = "\nrandom content\n"
    expected = []
    matches = note_snippet_extractor.find_pairs(content)
    result = []

    for s, e in matches:
        result.append(helper_extract(content, s, e))

    assert expected == result


def test_clean_data_is_correctly_parsed():
    correct = "\n<< [[A]]\ntexto A\n-----\n<< [[B]]\ntexto B\n-----\n"
    expected = ["\ntexto A\n", "\ntexto B\n"]

    matches = note_snippet_extractor.find_pairs(correct)
    result = []

    for s, e in matches:
        result.append(helper_extract(correct, s, e))

    assert expected == result


def test_missing_end_marker_is_correctly_parsed():
    missing_end_in_middle = "\n<< [[A]]\ntexto A\n<< [[B]]\ntexto B\n-----\n"
    expected = [None, "\ntexto B\n"]

    matches = note_snippet_extractor.find_pairs(missing_end_in_middle)
    result = []
    for s, e in matches:
        result.append(helper_extract(missing_end_in_middle, s, e))

    assert expected == result


def test_trailling_end_marker_is_correctly_parsed():
    trailling_end_before_start = (
        "\n-----\n<< [[A]]\ntexto A\n-----\n<< [[B]]\ntexto B\n-----\n"
    )
    expected = ["\ntexto A\n", "\ntexto B\n"]

    matches = note_snippet_extractor.find_pairs(trailling_end_before_start)

    result = []

    for s, e in matches:
        result.append(helper_extract(trailling_end_before_start, s, e))

    assert expected == result
