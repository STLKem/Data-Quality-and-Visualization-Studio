from gui_helpers import force_suffix, fmt_number


def test_force_suffix_adds_csv():
    assert force_suffix("report", ".csv").endswith(".csv")


def test_force_suffix_replaces_wrong_extension():
    assert force_suffix("report.txt", ".csv").endswith(".csv")


def test_force_suffix_keeps_correct_extension():
    path = force_suffix("folder/cleaned.csv", ".csv")
    assert path.replace("\\", "/").endswith("folder/cleaned.csv")


def test_fmt_number_float():
    assert fmt_number(3.14159) == "3.14"


def test_fmt_number_int_like_float():
    assert fmt_number(5.0) == "5"
