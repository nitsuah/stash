import importlib

# Import the svg function from the correct module path
build_icons = importlib.import_module("agent.projects.MM.icon-pack.build_icons")
svg = build_icons.svg

def test_svg_with_stroke():
    result = svg(body="M3 11l9-8 9 8", stroke="red", w=3)
    expected = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="red" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">M3 11l9-8 9 8</svg>'
    assert result == expected

def test_svg_default():
    result = svg(body="M3 11l9-8 9 8")
    expected = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">M3 11l9-8 9 8</svg>'
    assert result == expected

def test_svg_empty():
    result = svg(body="")
    expected = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"></svg>'
    assert result == expected
