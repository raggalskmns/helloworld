# Baby Tracker CLI

A lightweight command-line application that helps you keep track of your baby's feeding times, diaper changes, and growth measurements. Data is stored locally in a JSON file so you can review and summarize your baby's routine.

## Features

- Record breast and bottle feeds with optional amount and notes.
- Track diaper changes by type (wet, dirty, mixed).
- Log growth measurements such as weight, length, and head circumference.
- List recorded events per category or view everything at once.
- Generate day-by-day summaries of feeding volume and diaper counts.

## Installation

The tracker depends only on the Python standard library. Ensure you have Python 3.9 or later installed and clone this repository.

```bash
python -m baby_tracker --help
```

If you want to see the tracker in action without entering your own data yet, run the demo command. It will generate a `baby_tracker_demo.json` file in the current directory and show example output.

```bash
python -m baby_tracker demo
```

## Usage

By default, data is saved to `~/.baby_tracker/data.json`. You can override the location with the `--data-file` option.

### Add a feeding session

```bash
python -m baby_tracker add-feed --time "2024-03-01 09:30" --amount 120 --side left --notes "Latched well"
```

If you omit `--time` the current time is used automatically.

### Record a diaper change

```bash
python -m baby_tracker add-diaper --time "2024-03-01 11:45" --type dirty --notes "Needed outfit change"
```

### Log a growth measurement

```bash
python -m baby_tracker add-growth --weight 6.1 --length 60.5 --head 40.2 --notes "2 month checkup"
```

### Review entries

List everything that has been recorded:

```bash
python -m baby_tracker list
```

List only feeds:

```bash
python -m baby_tracker list --category feeds
```

### View daily summary

```bash
python -m baby_tracker summary
```

This command aggregates feeds and diaper changes by day so you can quickly review daily totals.
