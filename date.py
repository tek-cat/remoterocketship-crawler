from datetime import datetime, timedelta
import re

def parse_timestamp(timestamp):
    """Parse the ISO format timestamp into a datetime object."""
    return datetime.fromisoformat(timestamp)

def handle_yesterday(offset_str, timestamp):
    """Handle the 'yesterday' offset."""
    if offset_str == "yesterday":
        return timestamp - timedelta(days=1)
    return None

def handle_month_day(offset_str, timestamp):
    """Handle offsets in the format 'February 24' or 'November 21, 2023'."""
    # Check for "Month Day, Year" format
    month_day_year_match = re.match(r'([a-zA-Z]+)\s+(\d+),\s+(\d{4})', offset_str)
    if month_day_year_match:
        month_str = month_day_year_match.group(1)
        day = int(month_day_year_match.group(2))
        year = int(month_day_year_match.group(3))

        # Convert month name to month number
        month = datetime.strptime(month_str, '%B').month

        # Create a new date with the specified year
        return datetime(year=year, month=month, day=day)

    # Check for "Month Day" format
    month_day_match = re.match(r'([a-zA-Z]+)\s+(\d+)', offset_str)
    if month_day_match:
        month_str = month_day_match.group(1)
        day = int(month_day_match.group(2))

        # Convert month name to month number
        month = datetime.strptime(month_str, '%B').month

        # Create a new date with the current year
        return datetime(year=timestamp.year, month=month, day=day)

    return None

def handle_days_hours(offset_str, timestamp):
    """Handle offsets in the format 'X days ago' or 'X hours ago'."""
    match = re.match(r'(\d+)\s+(days?|hours?)\s+ago', offset_str)
    if not match:
        raise ValueError("Invalid offset string format")

    # Extract the number and the unit
    quantity = int(match.group(1))
    unit = match.group(2)

    # Determine the timedelta to subtract
    if 'day' in unit:
        delta = timedelta(days=quantity)
    elif 'hour' in unit:
        delta = timedelta(hours=quantity)
    else:
        raise ValueError("Unsupported time unit")

    return timestamp - delta

def parse(offset_str, timestamp):
    """Main function to add an offset to a given timestamp."""
    timestamp = parse_timestamp(timestamp)
    offset_str = offset_str.lower()

    # Check for "yesterday"
    new_timestamp = handle_yesterday(offset_str, timestamp)
    if new_timestamp is not None:
        return new_timestamp

    # Check for "February 24" or "November 21, 2023" format
    new_timestamp = handle_month_day(offset_str, timestamp)
    if new_timestamp is not None:
        return new_timestamp

    # Handle days and hours
    return handle_days_hours(offset_str, timestamp)
