import pacman


def test_package_has_version() -> None:
    assert pacman.__version__.count(".") == 2
