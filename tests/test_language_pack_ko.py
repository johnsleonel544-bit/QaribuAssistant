"""The Korean pack: what a Korean speaker says approves, refuses or asks for."""

import re

import pytest

from ultron import languages
from ultron.server import assistant_tools, ultron_brain


def _hits(kind, said):
    return re.search(rf"\b({languages.phrases(kind)})\b", said, re.I) is not None


@pytest.mark.parametrize(
    "said",
    ["네", "예", "응", "그래", "좋아", "맞아", "보내", "해", "진행해", "승인"]
    + [
        "보내줘",
        "보내 줘",
        "네 보내줘",
        "네, 보내줘",
        "네, 보내 줘",
        "좋아요",
        "좋아요.",
        "그래요",
        "해줘",
        "진행해 주세요",
    ],
)
def test_yes_approves(said):
    assert ultron_brain._YES.match(said)


@pytest.mark.parametrize(
    "said",
    # 어 alone is a hesitation ("uh"), not a yes: a pause must not send or close.
    ["어", "네 보내지 마", "보내지마", "네, 아니요", "좋아, 그런데 기다려"],
)
def test_anything_else_is_not_a_yes(said):
    assert not ultron_brain._YES.match(said)


@pytest.mark.parametrize(
    "said",
    ["아니", "아니요", "안 돼", "하지 마", "취소", "그만", "멈춰"]
    + [
        "아니야",
        "안돼",
        "안 돼요",
        "하지마",
        "하지 마세요",
        "취소해",
        "취소해 줘",
        "취소해줘",
        "안돼요",
        "그만해",
    ],
)
def test_no_refuses(said):
    assert ultron_brain._NO.match(said)
    assert not ultron_brain._YES.match(said)


@pytest.mark.parametrize(
    "said",
    [
        "9시 40분에 알려 줘",
        "10분 뒤에 알려 줘",
        "10분 후에 알려줘",
        "10분 뒤 알려줘",
        "1시간 뒤에 알려 줘",
    ],
)
def test_remind(said):
    assert _hits("remind", said)
    # Authorised: the next check, on what and when, is the one that answers.
    assert assistant_tools.run("set_reminder", {}, said).startswith("I need what")


@pytest.mark.parametrize("said", ["오늘 날씨 알려 줘", "지금 몇 시인지 알려 줘"])
def test_not_remind(said):
    assert not _hits("remind", said)


def test_a_korean_yes_never_restates_a_refusal():
    assert not ultron_brain._restates("네 보내지 마", "메일을 보낼까요?")
