"""第6回 宿題（実装）: make_quiz の範囲チェック。"""

import json

import pytest

import app.mcp_server as srv
from app.mcp_server import make_quiz


def test_quiz_for_existing_lecture():
    data = json.loads(make_quiz(2))
    assert data["lecture"] == 2
    assert data["question"] and data["answer"]


@pytest.mark.parametrize("lecture", [0, -1, 99])
def test_out_of_range_returns_message(lecture):
    msg = make_quiz(lecture)
    assert f"第{lecture}回はこの講座の範囲外" in msg
    assert "第1回" in msg


def test_lecture_without_terms_returns_message():
    missing = [n for n in range(1, max(srv._quiz_lectures())) if n not in srv._quiz_lectures()]
    if not missing:
        pytest.skip("用語のない回がない")
    assert "まだ登録されていない" in make_quiz(missing[0])


def test_raise_mode(monkeypatch):
    monkeypatch.setattr(srv, "RAISE_ON_OUT_OF_RANGE", True)
    with pytest.raises(ValueError, match="範囲外"):
        make_quiz(99)
