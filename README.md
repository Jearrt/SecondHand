# SecondHand ⌚ — An extra hand in ensuring watch accuracy
![alt text](images/banner.jpeg)

**SecondHand** — A CLI tool that tracks, calculates and reports the daily rate (s/d) of mechanical watches to help collectors determine when a service is due.

## What It Does
Mechanical watches are rated by their daily rate i.e. the number of seconds they gain or lose per day (s/d). Over time, a watch that was running at +2 s/d may begin drifting to +8 s/d, signalling to its owner that a service is likely due. SecondHand lets you log time checks for each watch in your collection, then automatically calculates the daily rate between checks and surfaces key metrics. Such metrics include average daily rate, best day's rate and worst day's rate over any time frame you'd like.

## Why It's Useful
Most collectors rely on gut feel or manufacturer-recommended service intervals that rarely account for actual usage and condition. SecondHand replaces the guesswork with data. By consistently logging time checks, you build a concrete picture of how each watch's accuracy evolves over time, letting you make an informed and data-backed decision on when to send a watch in for servicing rather than servicing it on a fixed schedule unnecessarily.

## Demo
Below is a sample output from the generate accuracy report function using all-time data for W001. The average daily rate, least accurate day, and most accurate day are all formatted in a single, clean table.

![alt text](images/table.png)

A sample output from the list collection details function can be found below. The full details about each watch in the current collection are shown in a similarly formatted table. 

![alt text](images/collection.png)

**Note**: If you have not logged in time checks or want to test out the program for fun, you can download the datasets `watch_data.csv` and `time_checks.csv` from the repository.

## Installation
```
pip3 install -r requirements.txt
```

## Usage
```
python3 project.py   # macOS/Linux
python project.py    # Windows
```

## How It Works
**Overall workflow**: *select action → provide inputs → read/write CSV → compute metrics → print formatted table*

### Main Menu
Upon running the program, you are presented with a menu of six possible actions. Enter the corresponding number to proceed, then follow the prompts and input the required details separated by a comma and a space (e.g. `W001, 01-01-2025, 01-03-2025`).

```
=== Watch Accuracy Checker ===
1. Add new watch
2. Log time check
3. Calculate daily rate
4. Generate accuracy report
5. List collection details
6. Exit
Your choice:
```

### add_watch
Registers a new watch into `watch_data.csv` with its brand, model, custom watch ID and movement reference. Duplicate models and duplicate watch IDs are both rejected before writing.

### log_time_check
Records a time check into `time_checks.csv` by comparing the watch's displayed time against a reference time on a given date. The drift in seconds and the daily rate relative to the previous check are computed and stored automatically. Logging two checks on the same date or backdating a check are both rejected.

### calculate_daily_rate
Reads all time checks for a given watch within a user-specified date range and returns the average daily rate, least accurate day and most accurate day across that period.

### generate_report
This function is identical to `calculate_daily_rate` but uses fixed time frames such as weekly, monthly, yearly, or all-time instead of a custom date range.

## Limitations

### Single-Entry Input Format
All inputs are entered as a single comma-separated line per prompt. While this keeps the interface simple, it also means a formatting mistake in any one field invalidates the entire input. Future iterations could prompt for each field individually to reduce friction.

### Watch Re-Syncing Invalidates History
The daily rate calculation relies on the cumulative drift between consecutive time checks. If a watch is re-synced to the correct time at any point, all subsequent daily rate calculations will be incorrect as the baseline resets. The current workaround is to clear the watch's entries manually from `time_checks.csv` after re-syncing.

### generate_report and date.today()
The `generate_report` function computes lookback windows relative to today's date. This makes it straightforward to use in practice but difficult to unit test reliably, which is why it is intentionally excluded from `test_project.py`.

## Tech Stack
Python, CSV, tabulate, pytest