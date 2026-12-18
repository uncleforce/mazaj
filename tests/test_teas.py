from mazaj.teas import Tea, get_tea, load_teas


def test_load_teas_has_all_builtin_teas():
    teas = load_teas()
    assert set(teas) == {"black", "green", "white", "karak"}


def test_builtin_tea_values():
    teas = load_teas()
    assert teas["black"] == Tea(name="black", minutes=4, temperature=100)
    assert teas["green"] == Tea(name="green", minutes=3, temperature=80)
    assert teas["white"] == Tea(name="white", minutes=4, temperature=85)
    assert teas["karak"] == Tea(name="karak", minutes=5, temperature=100)


def test_get_tea_ignores_case_and_spaces():
    assert get_tea("  Karak ") == get_tea("karak")


def test_get_tea_unknown_returns_none():
    assert get_tea("coffee") is None
