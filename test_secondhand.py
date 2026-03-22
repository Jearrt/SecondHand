# pytest test_secondhand.py

import pytest
from unittest.mock import patch # Module that replaces a real fn with a fake one temporarily while running a test (so that it doesnt write into real files)
from secondhand import add_watch, log_time_check, calculate_daily_rate, WatchNotFoundError

def test_add_watch():
    # Testing for the correct number of input (JIC the initial try and except in main() does not catch it.)
    with pytest.raises(TypeError):
        add_watch("")
        add_watch("-")
        add_watch("-", "-")
        add_watch("-", "-", "-")
        add_watch("-", "-", "-", "-", "-")

    with patch("project.save_watch_to_csv") as mock_save:
        # This means inside the module named project, replace the function called save_watch_to_csv and mock_save is the fake replacement
        mock_save.return_value = None  # Prevents actual writing
        result = add_watch("Rolex", "GMT Master II Sprite", "W022", "3285")
        assert result == "Rolex GMT Master II Sprite has been added to the collection 😊"

    assert add_watch("Omega", "Speedmaster", "W002", "3861") == "Speedmaster has already been added into the collection. Please choose another watch to add." # Testing a repeated model
    assert add_watch("Rolex", "Submariner", "W001", "3235") == "Submariner has already been added into the collection. Please choose another watch to add." # Testing another repeated model


def test_log_time_check():
    # Testing for the correct number of input
    with pytest.raises(TypeError):
        log_time_check("")
        log_time_check("-")
        log_time_check("-", "-")
        log_time_check("-", "-", "-")
        log_time_check("-", "-", "-", "-", "-")

    # Testing that the Watch ID has been added already
    with pytest.raises(WatchNotFoundError):
        log_time_check("W030", "23:53:01", "23:53:06", "01-01-2026")

    # Testing that the date is in the correct format for datetime.strptime()
    with pytest.raises(ValueError):
        log_time_check("W001", "23:53:01", "23:53:06", "2026-01-01")  # Testing date formatting
        log_time_check("W001", "23:53:01", "23:53:06", "01-2026-01")  # Testing date formatting
        log_time_check("W001", "23:53:01", "23:53:06", "1 Jan 2026")  # Testing date formatting
        log_time_check("W001", "23:53:01", "23:53:06", "33-01-2026")  # Testing an invalid date
        log_time_check("W001", "24:53:01", "23:53:06", "01-01-2026")  # Testing invalid time
        log_time_check("W001", "23:63:01", "23:53:06", "01-01-2026")  # Testing invalid time
        log_time_check("W001", "23:53:61", "23:53:06", "01-01-2026")  # Testing invalid time
        log_time_check("W001", "23:53", "23:53:06", "01-01-2026")     # Testing invalid time

    # Testing a correct input by the user
    with patch("project.save_time_check_to_csv") as mock_save:
        mock_save.return_value = None
        result = log_time_check("W001", "23:53:01", "23:53:06", "01-01-2026")
        assert result == "W001 time check has been logged 😊"


def test_daily_rate():
    # Testing that the Watch ID has been added already
    with pytest.raises(WatchNotFoundError):
        calculate_daily_rate("W030", "01-01-2024", "01-01-2025")

    # Testing that the program catches if the start date is later than the end date
    assert calculate_daily_rate("W001", "02-01-2025", "01-01-2025") == "The end date has to be later than the start date!"

    # Testing the date format/validity of the user input
    with pytest.raises(ValueError):
        calculate_daily_rate("W001", "1 Jan 2025", "01-01-2025")

    # Testing the correctness of the calculations
    assert calculate_daily_rate("W001", "05-06-2024", "13-06-2024") == [["+ 0.89", "+ 0.00", "+ 2.00"]] # Testing that it adds the "+" for positive results
    assert calculate_daily_rate("W001", "12-11-2024", "19-11-2024") == [["+ 0.50", "-1.00", "+ 2.00"]] # Testing that it preserves the negative sign
