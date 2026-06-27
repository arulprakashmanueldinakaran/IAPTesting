import ast


def test_backend_files_parse(backend_project_root):
    files = ["main.py", "agent/graph.py"]
    for relative_path in files:
        path = backend_project_root / relative_path
        assert path.exists(), f"Expected backend file to exist: {path}"
        ast.parse(path.read_text())


def test_backend_config_settings_class_exists(backend_project_root):
    path = backend_project_root / "config.py"
    assert path.exists(), f"Expected config file to exist: {path}"
    tree = ast.parse(path.read_text())
    assert any(
        isinstance(node, ast.ClassDef) and node.name == "Settings"
        for node in tree.body
    ), "Expected Settings class in config.py"


def test_backend_main_has_app_title(backend_project_root):
    path = backend_project_root / "main.py"
    assert path.exists(), f"Expected main.py to exist: {path}"
    tree = ast.parse(path.read_text())
    assert any(
        isinstance(node, ast.Constant) and node.value == "Automated Invoice Processing Agent API"
        for node in ast.walk(tree)
    ), "Expected FastAPI app title string in main.py"
