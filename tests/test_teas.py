from mazaj.teas import Tea, get_tea, load_teas, load_user_teas, save_user_teas


def test_load_teas_has_all_builtin_teas():
    teas = load_teas()
    assert set(teas) == {"black", "green", "karak"}


def test_builtin_tea_values():
    teas = load_teas()
    assert teas["black"] == Tea(name="black", minutes=4, temperature=100)
    assert teas["green"] == Tea(name="green", minutes=3, temperature=80)
    assert teas["karak"] == Tea(name="karak", minutes=5, temperature=100)


def test_get_tea_ignores_case_and_spaces():
    assert get_tea("  Karak ") == get_tea("karak")


def test_get_tea_unknown_returns_none():
    assert get_tea("coffee") is None


def test_no_user_file_means_no_user_teas(user_teas_file):
    assert not user_teas_file.exists()
    assert load_user_teas() == {}


def test_save_creates_folder_and_loads_back(user_teas_file):
    mint = Tea(name="mint", minutes=3, temperature=90)
    save_user_teas({"mint": mint})
    assert user_teas_file.exists()
    assert load_user_teas() == {"mint": mint}


def test_user_teas_are_added_to_builtin_teas():
    save_user_teas({"mint": Tea(name="mint", minutes=3, temperature=90)})
    assert set(load_teas()) == {"black", "green", "karak", "mint"}


def test_user_tea_overrides_builtin_tea():
    strong_karak = Tea(name="karak", minutes=7, temperature=100)
    save_user_teas({"karak": strong_karak})
    assert get_tea("karak") == strong_karak
