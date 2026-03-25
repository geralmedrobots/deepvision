"""
Smoke tests for DeepVision biovision package.
These tests must run without a display or physical camera.
"""
import importlib
import sys


def test_package_importable():
    """The biovision package must be importable without a display."""
    spec = importlib.util.find_spec("biovision")
    assert spec is not None, "biovision package not found"


def test_file_repository_importable():
    """FileRepository can be imported without hardware."""
    from biovision.file_repository import FileRepository
    assert FileRepository is not None


def test_file_repository_get_pu_hexdigest():
    """get_pu_hexdigest must return a non-empty string."""
    from biovision.file_repository import FileRepository
    result = FileRepository.get_pu_hexdigest("12345678")
    assert isinstance(result, str)
    assert len(result) > 0


def test_python_version():
    """Ensure we are running on Python 3.12+."""
    assert sys.version_info >= (3, 12), f"Expected Python ≥ 3.12, got {sys.version}"
