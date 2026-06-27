from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def workspace_root() -> Path:
    return Path(__file__).resolve().parents[2]


@pytest.fixture(scope="session")
def backend_project_root(workspace_root) -> Path:
    return workspace_root / "automated-invoice-processing" / "invoice-ai-backend" / "invoice_agent"


@pytest.fixture(scope="session")
def pygrp5_project_root(workspace_root) -> Path:
    return workspace_root / "py_grp_5_Invoice_Processing_Agent"
