import pytest

from mazaj.teas import (
    Tea,
    TeaFileError,
    add_tea,
    get_tea,
    load_teas,
    load_user_teas,
    remove_tea,
    save_user_teas,
)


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


def test_add_tea_saves_it():
    tea = add_tea("mint", 3, 90)
    assert tea == Tea(name="mint", minutes=3, temperature=90)
    assert load_user_teas() == {"mint": tea}


def test_add_tea_default_temperature_is_100():
    assert add_tea("mint", 3).temperature == 100


def test_add_tea_cleans_up_the_name():
    assert add_tea("  Mint-Tea ", 3).name == "mint-tea"


def test_add_tea_keeps_other_user_teas():
    add_tea("mint", 3)
    add_tea("sage", 4)
    assert set(load_user_teas()) == {"mint", "sage"}


@pytest.mark.parametrize("name", ["", "mint tea", "نعناع", "mint_tea", "-mint", "mint-"])
def test_add_tea_rejects_bad_names(name):
    with pytest.raises(ValueError, match="English letters"):
        add_tea(name, 3)


@pytest.mark.parametrize("minutes", [0, -1])
def test_add_tea_rejects_bad_minutes(minutes):
    with pytest.raises(ValueError, match="Minutes"):
        add_tea("mint", minutes)


@pytest.mark.parametrize("temperature", [0, 101, -5])
def test_add_tea_rejects_bad_temperature(temperature):
    with pytest.raises(ValueError, match="Temperature"):
        add_tea("mint", 3, temperature)


def test_add_tea_does_not_save_when_invalid(user_teas_file):
    with pytest.raises(ValueError):
        add_tea("mint", 0)
    assert not user_teas_file.exists()


@pytest.mark.parametrize("content", ["not json", '[{"name": "mint"}]', '{"a": 1}'])
def test_broken_user_file_raises_tea_file_error(user_teas_file, content):
    user_teas_file.parent.mkdir(parents=True)
    user_teas_file.write_text(content)
    with pytest.raises(TeaFileError):
        load_user_teas()


def test_add_tea_saves_whole_minutes_as_int(user_teas_file):
    add_tea("mint", 4.0)
    assert '"minutes": 4,' in user_teas_file.read_text()


def test_remove_tea_deletes_it():
    add_tea("mint", 3)
    add_tea("sage", 4)
    assert remove_tea(" Mint ").name == "mint"
    assert set(load_user_teas()) == {"sage"}


def test_remove_override_brings_builtin_back():
    add_tea("karak", 7)
    remove_tea("karak")
    assert get_tea("karak") == Tea(name="karak", minutes=5, temperature=100)


def test_remove_builtin_tea_is_refused():
    with pytest.raises(ValueError, match="built-in"):
        remove_tea("black")
    assert get_tea("black") is not None


def test_remove_unknown_tea_is_refused():
    with pytest.raises(ValueError, match="No tea named coffee"):
        remove_tea("coffee")
