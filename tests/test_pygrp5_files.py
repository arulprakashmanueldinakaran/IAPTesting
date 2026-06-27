import ast


def test_pygrp5_files_parse(pygrp5_project_root):
    files = ["app.py", "nodes.py", "vector_indexing.py"]
    for relative_path in files:
        path = pygrp5_project_root / relative_path
        assert path.exists(), f"Expected py_grp_5 file to exist: {path}"
        ast.parse(path.read_text(encoding="utf-8", errors="ignore"))


def test_pygrp5_decide_routing_function_exists(pygrp5_project_root):
    path = pygrp5_project_root / "app.py"
    assert path.exists(), f"Expected app.py to exist: {path}"
    tree = ast.parse(path.read_text())
    assert any(
        isinstance(node, ast.FunctionDef) and node.name == "decide_routing"
        for node in tree.body
    ), "Expected decide_routing function in app.py"


def test_pygrp5_decide_routing_contains_expected_route_names(pygrp5_project_root):
    path = pygrp5_project_root / "app.py"
    text = path.read_text(encoding="utf-8", errors="ignore")
    assert "decide_routing" in text, "Expected decide_routing function in app.py"
    tree = ast.parse(text)
    route_strings = {node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)}
    assert "respond" in route_strings, "Expected route name 'respond' in decide_routing"
    assert "human_review" in route_strings, "Expected route name 'human_review' in decide_routing"
