# python3 secondhand.py

import sys
import csv
from tabulate import tabulate
from datetime import date, datetime, timedelta

class WatchNotFoundError(Exception):    # Raised when a watch_id does not exist in the database.
    pass

# ========== Main Function ========== #

def main():
    user_action = input("=== Watch Accuracy Checker ===\n"
                        "1. Add new watch\n"
                        "2. Log time check\n"
                        "3. Calculate daily rate\n"
                        "4. Generate accuracy report\n"
                        "5. List collection details\n"
                        "6. Exit\n"
                        "Your choice: "
                        ).strip()
    try:
        # Action 1: Adding a new watch ✅
        if user_action == "1":
            new_watch = input("\n=== Please state: ===\n"
                            "1. Brand\n"
                            "2. Model\n"
                            "3. Custom watch ID\n"
                            "4. Movement\n"
                            "Your Input: "
                            )
            brand, model, watch_id, movement = new_watch.split(", ")
            result = add_watch(brand.strip(), model.strip(), watch_id.strip(), movement.strip())
            print(result)

        # Action 2: Logging in time check ✅
        elif user_action == "2":
            user_action = input("\n=== Please state: ===\n"
                        "1. Watch ID\n"
                        "2. Time on the watch (HH:MM:SS)\n"
                        "3. Reference time (HH:MM:SS)\n"
                        "4. Date (DD-MM-YYYY)\n"
                        "Your Input: "
                        )
            watch_id, watch_time, reference_time, date = user_action.split(", ")
            result = log_time_check(watch_id.strip(), watch_time.strip(), reference_time.strip(), date.strip())
            print(result)

        # Action 3: Calculating the average daily rate for a specific period ✅
        elif user_action == "3":
            user_input = input("\n=== Please state: ===\n"
                                "1. Watch ID\n"
                                "2. Start date (DD-MM-YYYY)\n"
                                "3. End date (DD-MM-YYYY)\n"
                                "Your Input: "
                                )
            watch_id, start_date, end_date = user_input.split(", ")
            result = calculate_daily_rate(watch_id.strip(), start_date.strip(), end_date.strip())
            if isinstance(result, list):
                print(f"\n{tabulate(result, headers=["Average Daily Rate", "Least s/d", "Most s/d"], tablefmt="double_grid")}\n")
            else:
                print(f"\n{result}\n")

        # Action 4: Calculating average daily s/d over a week/month/year/all time ✅
        elif user_action == "4":
            user_input = input("\n=== Please state: ===\n"
                                "1. Watch ID\n"
                                "2. Report's period (weekly/monthly/yearly/all)\n"
                                "Your Input: "
                                )
            watch_id, period = user_input.split(", ")
            result = generate_report(watch_id.strip(), period.strip())
            if isinstance(result, list):
                print(f"\n{tabulate(result, headers=["Average Daily Rate", "Least s/d", "Most s/d"], tablefmt="double_grid")}\n")
            else:
                print(f"\n{result}\n")

        # Action 5: List all watches ✅
        elif user_action == "5":
            watches = load_all_watches_from_csv()
            table_data = [
                [watch["watch_id"], watch["brand"], watch["model"], watch["movement"]]
                for watch in watches
            ]   # Double [] as the first parameter in the tabulate() is a list of one list i.e. [[]]
            print(f"\n{tabulate(table_data, headers=["Watch ID", "Brand", "Model", "Movement"], tablefmt="double_grid")}\n")

        # Action 6: Exit
        else:
            sys.exit("Goodbye!")

    except ValueError:
        sys.exit(f"\nERROR: Please ensure that your input is correct! \nHint: Each input value is separated by a comma and a space.")

# ========== Individual Functions ========== #

# Action 1: Adding a new watch ✅
def add_watch(brand, model, watch_id, movement):
    watches = load_all_watches_from_csv()

    # Checking if the watch being added is already recorded
    for dict in watches:
        if model == dict["model"]:
            return f"{model} has already been added into the collection. Please choose another watch to add."
        if watch_id == dict["watch_id"]:
            return f"{watch_id} is already being used in the collection. Please choose another Watch ID."

    # Checking that all the details have been given
    if not all([brand, model, watch_id, movement]):    # all() iterates over the iterable passed into it and returns True if the elements in the list are truthy or the iterable is empty
        raise TypeError("Please give all the necessary details for the watch to be added.")

    # If the watch hasn't been added and all the details are given
    else:
        watch_data = {
            "brand": brand,
            "model": model,
            "watch_id": watch_id,
            "movement": movement
        }
        save_watch_to_csv(watch_data)
        return f"{brand} {model} has been added to the collection 😊"


# Action 2: Logging in time check ✅
def log_time_check(watch_id, watch_time, reference_time, date):
    watches = load_all_watches_from_csv()

    # Check that all the details are given
    if not all([watch_id, watch_time, reference_time, date]):
        raise TypeError("Please give all the necessary details for the time check to be added.")

    # Checking if the watch exists in the collection yet
    if watch_id not in [watch["watch_id"] for watch in watches]:
        raise WatchNotFoundError("This watch has not been added to the collection yet, please add the watch first.")

    # Trying to parse the user's inputs into datetime objects
    try:
        # Parse times
        watch_dt = datetime.strptime(f"{date} {watch_time}", "%d-%m-%Y %H:%M:%S")
        ref_dt = datetime.strptime(f"{date} {reference_time}", "%d-%m-%Y %H:%M:%S")

        # Calculate difference in seconds
        diff_seconds = int((watch_dt - ref_dt).total_seconds())

        # Calculate daily rate first
        previous_checks = load_checks_from_csv(watch_id)
        daily_rate = None # So that daily_rate defaults to None if it cannot be calculated below
        if previous_checks:
            last_check = previous_checks[-1]
            current_date = datetime.strptime(date, "%d-%m-%Y")
            last_date = datetime.strptime(last_check["date"], "%d-%m-%Y")

            # Number of full days passed
            days_passed = (current_date - last_date).days
            if days_passed == 0:
                return "You can't log time checks twice on the same day!"
            elif days_passed < 0:
                return "You can't go back in time to log a time check!"

            # Daily rate = change in drift / days
            seconds_drift = diff_seconds - float(last_check["diff_seconds"])
            daily_rate = seconds_drift / days_passed

        check_data = {
            "watch_id": watch_id,
            "watch_time": watch_time,
            "reference_time": reference_time,
            "date": date,
            "diff_seconds": diff_seconds,
            "daily_rate": daily_rate if daily_rate is not None else ""
        }
        save_time_check_to_csv(check_data)
        return f"{watch_id} time check has been logged 😊"

        # Note: If the user syncs their watch to the correct time again after the first time, all the data in the time_checks.csv has to be deleted as this function uses the diff in seconds drift between the day and the day prior and will not give the correct number if the watch is synced halfway.

    except ValueError:
        raise ValueError("Please ensure that the date and the time are in the right format.")


# Action 3: Calculating the average daily rate for a specific period ✅
def calculate_daily_rate(watch_id, start_date, end_date):
    # Checking validity of user's inputs
    try:
        dt_start_date = datetime.strptime(f"{start_date} 00:00:00", "%d-%m-%Y %H:%M:%S")
        dt_end_date = datetime.strptime(f"{end_date} 00:00:00", "%d-%m-%Y %H:%M:%S")
        time_diff = (dt_end_date - dt_start_date).days
        if time_diff < 1:
            return "The end date has to be later than the start date!"
    except ValueError:
        raise ValueError("Please check your date format/input the right date")

    watches = load_all_watches_from_csv()
    previous_checks = load_checks_from_csv(watch_id)
    if watch_id not in [watch["watch_id"] for watch in watches]:
        raise WatchNotFoundError("This watch does not exist in the collection.")

    filtered_checks = []

    for check in previous_checks:
        try:
            check_date = datetime.strptime(check["date"], "%d-%m-%Y")
        except ValueError:
            pass
        if dt_start_date.date() <= check_date.date() <= dt_end_date.date():
            if check["daily_rate"] and check["daily_rate"] != "":
                filtered_checks.append(float(check["daily_rate"]))
        else:
            continue

    # Calculations
    period_daily_rate = sum(filtered_checks) / len(filtered_checks)
    least_sd = min(filtered_checks, key=abs)
    most_sd = max(filtered_checks, key=abs)
    return [[f"{period_daily_rate:.2f}" if period_daily_rate < 0 else f"+ {period_daily_rate:.2f}",
             f"{least_sd:.2f}" if least_sd < 0 else f"+ {least_sd:.2f}",
             f"{most_sd:.2f}" if most_sd < 0 else f"+ {most_sd:.2f}"]]


# Action 4: Calculating average daily s/d over a week/month/year/all time ✅
def generate_report(watch_id, period="all"):

    # Basic check that the watch exists in the data base
    watches = load_all_watches_from_csv()
    if watch_id not in [watch["watch_id"] for watch in watches]:
        raise WatchNotFoundError("This watch does not exist in the collection.")

    today = date.today()    # Outputs a date object of the local date

    # Ensuring there is time check data for the specified watch
    previous_checks = load_checks_from_csv(watch_id)
    if not previous_checks:
        return "There is no data for the watch you requested."

    # Determining the cutoff date based on the period specified by the user
    if period not in ["weekly", "monthly", "yearly", "all"]:
        return "Please choose either weekly/monthly/yearly/all!"

    if period != "all":
        if period == "weekly":
            cutoff_date1 = (today - timedelta(days=7)).strftime("%d-%m-%Y") # String
            cutoff_date = datetime.strptime(cutoff_date1, "%d-%m-%Y")   # Datetime object

        elif period == "monthly":
            cutoff_date1 = (today - timedelta(days=30)).strftime("%d-%m-%Y")
            cutoff_date = datetime.strptime(cutoff_date1, "%d-%m-%Y")
        elif period == "yearly":
            cutoff_date1 = (today - timedelta(days=365)).strftime("%d-%m-%Y")
            cutoff_date = datetime.strptime(cutoff_date1, "%d-%m-%Y")
    else:
        first_check = previous_checks[0]
        cutoff_date = first_check["date"]

    # Note:
        # datetime.strptime is changing a string into a datetime object in the specified format and datetime must be infront since its converting into a datetime object
            # If want just the date need to attach .date() at the back
        # .strftime is changing a datetime object into a string formatted in the specified way

    # Filtering data
    filtered_checks = []
    for check in previous_checks:
        try:
            check_date = datetime.strptime(check["date"], "%d-%m-%Y")   # Gives a datetime object
        except ValueError:
            continue
        if cutoff_date.date() <= check_date.date() <= today:
            if check["daily_rate"] and check["daily_rate"] != "":
                filtered_checks.append(float(check["daily_rate"]))
        else:
            continue

    # Calculations
    avg_rate = sum(filtered_checks) / len(filtered_checks)
    least_sd = min(filtered_checks, key=abs)
    most_sd = max(filtered_checks, key=abs)
    return [[f"{avg_rate:.2f}" if avg_rate < 0 else f"+ {avg_rate:.2f}",
             f"{least_sd:.2f}" if least_sd < 0 else f"+ {least_sd:.2f}",
             f"{most_sd:.2f}" if most_sd < 0 else f"+ {most_sd:.2f}"]]


# ========== File I/O Functions ========== #

def load_all_watches_from_csv():
    watches = []
    try:
        with open("watch_data.csv", 'r') as file:
            reader = csv.DictReader(file)   # DictReader reads and gives back each line of the file as a dictionary
            watches = list(reader)   # Returning a list of dictionary
    except FileNotFoundError:
        with open("watch_data.csv", 'w') as file:
            writer = csv.DictWriter(file)
            writer.writerow(["brand","model","watch_id","movement"])

    return watches


def save_watch_to_csv(watch_data):
    with open("watch_data.csv", 'a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["brand","model","watch_id","movement"])
        writer.writerow(watch_data)


def load_checks_from_csv(watch_id):
    checks = []
    try:
        with open("time_checks.csv", 'r') as file:
            reader = csv.DictReader(file)   # DictReader reads and gives back each line of the file as a dictionary
            for row in reader:
                if watch_id == row["watch_id"]:
                    checks.append(row)
    except FileNotFoundError:
        with open("watch_data.csv", 'w') as file:
            writer = csv.DictWriter(file)
            writer.writerow(["watch_id","watch_time","reference_time","date","diff_seconds","daily_rate"])

    return checks


def save_time_check_to_csv(check_data):
    with open("time_checks.csv", 'a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=["watch_id", "watch_time", "reference_time", "date", "diff_seconds", "daily_rate"])
        writer.writerow(check_data) # Can write multiple rows using writer.writerows()


if __name__ == "__main__":
    main()
