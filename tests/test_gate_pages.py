"""第8回 宿題（実装）: 出典のページが検索で取得したページに含まれるかのルール（APIキー不要）。"""

from app import gate

SEARCHED = ["search_materials"]


def test_cited_pages_parses_various_forms():
    assert gate.cited_pages("固定します（第2回・PDF p.52）") == {(2, 52)}
    assert gate.cited_pages("第2回 PDF p.51, p.52 を参照") == {(2, 51), (2, 52)}
    assert gate.cited_pages("（第2回・PDF p.51、52）") == {(2, 51), (2, 52)}
    assert gate.cited_pages("（第3回・PDF p.10-12）") == {(3, 10), (3, 11), (3, 12)}
    assert gate.cited_pages("（第1回・PDF p.5）（第2回・PDF p.52）") == {(1, 5), (2, 52)}
    assert gate.cited_pages("出典なし") == set()


def test_rule_passes_when_all_pages_were_retrieved():
    checks = gate.check_answer("固定します（第2回・PDF p.52）", SEARCHED, [], 2, {(2, 52)})
    assert checks["cited_pages_retrieved"] and all(checks.values())


def test_rule_fails_for_page_not_retrieved():
    checks = gate.check_answer("固定します（第2回・PDF p.99）", SEARCHED, [], 2, {(2, 52)})
    assert not checks["cited_pages_retrieved"]
    assert checks["citation"] and checks["expected_lecture"]


def test_rule_fails_if_any_page_is_missing():
    assert not gate.check_answer("（第2回・PDF p.52, p.99）", SEARCHED, [], 2, {(2, 52)})["cited_pages_retrieved"]
    assert not gate.check_answer("（第3回・PDF p.52）", SEARCHED, [], 3, {(2, 52)})["cited_pages_retrieved"]


def test_rule_fails_without_citation():
    assert not gate.check_answer("固定します。", SEARCHED, [], 2, {(2, 52)})["cited_pages_retrieved"]


def test_rule_has_display_name():
    checks = gate.check_answer("（第2回・PDF p.52）", SEARCHED, [], 2, {(2, 52)})
    assert set(checks) <= set(gate.CHECK_NAMES)
