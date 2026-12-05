from datetime import datetime
import os


# Data folder
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "data"))

# Data files
CLASSES_FILE = os.path.join(DATA_DIR, "classes.txt")
MEMBERS_FILE = os.path.join(DATA_DIR, "members.txt")
BOOKINGS_FILE = os.path.join(DATA_DIR, "bookings.txt")
PAYMENTS_FILE = os.path.join(DATA_DIR, "payments.txt")
EQUIPMENT_FILE = os.path.join(DATA_DIR, "equipment.txt")
MAINTENANCE_FILE = os.path.join(DATA_DIR, "maintenance.txt")
LOGS_FILE = os.path.join(DATA_DIR, "logs.txt")
USERS_FILE = os.path.join(DATA_DIR, "users.txt")


# Record field counts
CLASS_FIELDS = 10
MEMBER_FIELDS = 6
BOOKING_FIELDS = 7
PAYMENT_FIELDS = 7
EQUIPMENT_FIELDS = 5
MAINTENANCE_FIELDS = 6
USER_FIELDS = 4
LOG_FIELDS = 5


# Class field positions
CLS_ID, CLS_NAME, CLS_INSTRUCTOR, CLS_VENUE, CLS_DIFFICULTY, CLS_DATE, CLS_START, CLS_END, CLS_CAPACITY, CLS_STATUS = range(10)

# Booking field positions
BK_ID, BK_MEMBER, BK_CLASS, BK_DATE, BK_STATUS, BK_ATTENDANCE, BK_WAITLIST = range(7)

# Member field positions
MEM_ID, MEM_NAME, MEM_PHONE, MEM_EMAIL, MEM_TYPE, MEM_STATUS = range(6)

# Payment field positions
PAY_ID, PAY_MEMBER, PAY_BOOKING, PAY_AMOUNT, PAY_DATE, PAY_METHOD, PAY_STATUS = range(7)

# Equipment field positions
EQ_ID, EQ_NAME, EQ_LOCATION, EQ_CONDITION, EQ_STATUS = range(5)

# Maintenance field positions
MT_ID, MT_EQUIPMENT, MT_DATE, MT_TYPE, MT_DESCRIPTION, MT_STATUS = range(6)

# User account field positions
USR_USERNAME, USR_PASSWORD, USR_ROLE, USR_STATUS = range(4)


# Status values
STATUS_ACTIVE = "Active"
STATUS_CANCELLED = "Cancelled"
STATUS_COMPLETED = "Completed"

BOOKING_CONFIRMED = "Confirmed"
BOOKING_WAITLISTED = "Waitlisted"
BOOKING_CANCELLED = "Cancelled"
BOOKING_COMPLETED = "Completed"

ATTENDANCE_PRESENT = "Present"
ATTENDANCE_ABSENT = "Absent"
ATTENDANCE_NA = "N/A"

PAYMENT_PAID = "Paid"
PAYMENT_PENDING = "Pending"
PAYMENT_REFUNDED = "Refunded"

EQUIP_STATUS_AVAILABLE = "Available"
EQUIP_STATUS_MAINTENANCE = "Maintenance"
EQUIP_STATUS_UNAVAILABLE = "Unavailable"

MAINT_STATUS_PENDING = "Pending"
MAINT_STATUS_IN_PROGRESS = "In Progress"
MAINT_STATUS_COMPLETED = "Completed"


# Table headers, used with print_table()/print_record() so every view
# and report shares the same column layout for a given record type
CLASS_HEADERS = ["Class ID", "Class Name", "Instructor", "Venue", "Difficulty", "Date", "Start", "End", "Capacity", "Status"]
MEMBER_HEADERS = ["Member ID", "Name", "Phone", "Email", "Membership Type", "Status"]
BOOKING_HEADERS = ["Booking ID", "Member ID", "Class ID", "Booking Date", "Status", "Attendance", "Waitlist Pos"]
PAYMENT_HEADERS = ["Payment ID", "Member ID", "Booking ID", "Amount (RM)", "Payment Date", "Method", "Status"]
EQUIPMENT_HEADERS = ["Equipment ID", "Name", "Location", "Condition", "Status"]
MAINTENANCE_HEADERS = ["Maintenance ID", "Equipment ID", "Date", "Type", "Description", "Status"]
LOG_HEADERS = ["Date", "Action Type", "Record ID", "User ID", "Description"]


# File handling
def read_file(filename):
    """Read a text file and return non-empty lines."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return [line.strip() for line in file if line.strip()]
    except FileNotFoundError:
        print(f"Error: File not found - {filename}")
        return []
    except OSError as error:
        print(f"Error reading file: {error}")
        return []


def write_file(filename, lines):
    """Rewrite a text file with the supplied lines."""
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for line in lines:
                file.write(str(line).rstrip("\n") + "\n")
        return True
    except OSError as error:
        print(f"Error writing file: {error}")
        return False


def append_to_file(filename, line):
    """Append one line to a text file."""
    try:
        with open(filename, "a+", encoding="utf-8") as file:
            file.seek(0, 2)

            if file.tell() > 0:
                file.seek(file.tell() - 1)

                if file.read(1) != "\n":
                    file.write("\n")

            file.write(str(line).rstrip("\n") + "\n")

        return True

    except OSError as error:
        print(f"Error writing to file: {error}")
        return False


# Record handling
def split_record(line):
    """Split a pipe-delimited line into fields."""
    return [field.strip() for field in line.split("|")]


def join_record(record):
    """Join fields into a pipe-delimited line."""
    return "|".join(str(field) for field in record)


def find_record(records, record_id):
    """Find a record by its first field."""
    for record in records:
        if record and record[0].strip().lower() == record_id.strip().lower():
            return record

    return None


def find_line_index(lines, id_position, target_id, field_count):
    """Find the line index of a valid record by ID."""
    for index, line in enumerate(lines):
        fields = split_record(line)

        if (
            len(fields) == field_count
            and fields[id_position].strip().lower()
            == target_id.strip().lower()
        ):
            return index

    return -1


def load_records(filename, field_count):
    records = []

    header = [
        "classid", "memberid", "bookingid", "paymentid", 
        "equipmentid", "maintenanceid", "date", "username" 
        ]

    for index, line in enumerate(read_file(filename)):
        fields = split_record(line)

        if index == 0 and fields[0].strip().lower() in header:
            continue

        if len(fields) == field_count:
            records.append(fields)

    return records



def find_record_by_id(filename, record_id, field_count):
    """Find a record by ID."""
    return find_record(
        load_records(filename, field_count),
        record_id
    )


def find_records_by_field(filename, field_index, search_value, field_count):
    """Find all records matching a field value."""
    records = load_records(filename, field_count)

    return [
        record
        for record in records
        if record[field_index].strip().lower()
        == search_value.strip().lower()
    ]


# ID generation
def generate_id(filename, prefix):
    """Generate the next sequential ID."""
    highest_number = 0

    for line in read_file(filename):
        fields = split_record(line)

        if not fields:
            continue

        record_id = fields[0]

        if record_id.upper().startswith(prefix.upper()):
            number_part = record_id[len(prefix):]

            if number_part.isdigit():
                highest_number = max(
                    highest_number,
                    int(number_part)
                )

    return f"{prefix}{highest_number + 1:03d}"


# Date and time
def get_current_date():
    """Return today's date as YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")


def valid_date(date_text):
    """Check whether a date uses YYYY-MM-DD format."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def valid_time(time_text):
    """Check whether a time uses HH:MM format."""
    try:
        datetime.strptime(time_text, "%H:%M")
        # require two-digit hour so text comparison of times stays correct
        return len(time_text) == 5
    except ValueError:
        return False


def parse_date(date_text):
    """Convert a date-only string into a datetime object, or None."""
    try:
        return datetime.strptime(date_text, "%Y-%m-%d")
    except ValueError:
        return None


def parse_datetime(date_text, time_text):
    """Convert date and time strings into a datetime object."""
    try:
        return datetime.strptime(
            f"{date_text} {time_text}",
            "%Y-%m-%d %H:%M"
        )
    except ValueError:
        return None


def is_future_datetime(date_text, time_text):
    """Check whether a date and time are in the future."""
    class_datetime = parse_datetime(date_text, time_text)

    return (
        class_datetime is not None
        and class_datetime > datetime.now()
    )


# Validation
def valid_capacity(capacity_text):
    """Check whether capacity is a positive whole number."""
    try:
        return int(capacity_text) > 0
    except (ValueError, TypeError):
        return False


def safe_int(value):
    """Convert a value to int without raising an error."""
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def safe_float(value):
    """Convert a value to float without raising an error."""
    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def has_fields(record, number_of_fields):
    """Check whether a record has enough fields."""
    return len(record) >= number_of_fields


def valid_username(username):
    """Check a username is 4-20 characters, letters/numbers/underscore only."""
    if not 4 <= len(username) <= 20:
        return False

    for character in username:
        if not (character.isalnum() or character == "_"):
            return False

    return True


def valid_password(password):
    """Check a password is at least 6 characters with a letter and a digit."""
    if len(password) < 6:
        return False

    has_letter = any(character.isalpha() for character in password)
    has_digit = any(character.isdigit() for character in password)

    return has_letter and has_digit


# Display formatting
def print_table(headers, rows, title=None, empty_message="No records found."):
    """Print a bordered table. rows is a list of value lists matching headers."""
    if title:
        print(f"\n{title}")

    if not rows:
        print(empty_message)
        return

    widths = [
        max(len(str(headers[i])), *(len(str(row[i])) for row in rows))
        for i in range(len(headers))
    ]

    border = "+" + "+".join("-" * (width + 2) for width in widths) + "+"

    print(border)
    print("| " + " | ".join(str(headers[i]).ljust(widths[i]) for i in range(len(headers))) + " |")
    print(border)

    for row in rows:
        print("| " + " | ".join(str(row[i]).ljust(widths[i]) for i in range(len(row))) + " |")

    print(border)


def print_record(headers, record, title=None):
    """Print a single record as aligned 'label : value' lines."""
    if title:
        print(f"\n{title}")

    label_width = max(len(str(header)) for header in headers)

    for header, value in zip(headers, record):
        print(f"{str(header).ljust(label_width)} : {value}")


# Booking helpers - shared by Booking Officer and Member, since both
# roles create bookings and need the same capacity/waitlist rules
def count_confirmed_bookings(class_id, booking_records):
    """Count Confirmed bookings for a class."""
    count = 0

    for record in booking_records:
        if record[BK_CLASS] == class_id and record[BK_STATUS] == BOOKING_CONFIRMED:
            count += 1

    return count


def get_highest_waitlist_position(class_id, booking_records):
    """Return the highest current waitlist position for a class."""
    highest = 0

    for record in booking_records:
        if record[BK_CLASS] == class_id and record[BK_STATUS] == BOOKING_WAITLISTED:
            position = safe_int(record[BK_WAITLIST])

            if position is not None:
                highest = max(highest, position)

    return highest


def has_existing_booking(member_id, class_id, booking_records):
    """
    Check whether a member already has an active booking for a class.
    Per the business rules, Confirmed, Waitlisted and Completed all
    count as active; only Cancelled bookings don't block a new one.
    """
    for record in booking_records:
        if (
            record[BK_MEMBER] == member_id
            and record[BK_CLASS] == class_id
            and record[BK_STATUS] != BOOKING_CANCELLED
        ):
            return True

    return False


def shift_waitlist_positions(class_id, booking_records, removed_position):
    """Move every waitlisted position behind removed_position up by one."""
    for record in booking_records:
        if record[BK_CLASS] == class_id and record[BK_STATUS] == BOOKING_WAITLISTED:
            position = safe_int(record[BK_WAITLIST])

            if position is not None and position > removed_position:
                record[BK_WAITLIST] = str(position - 1)


def apply_waitlist_shift(lines, class_id, removed_position):
    """Shift waitlist positions and return the updated raw lines to write back."""
    records = [split_record(line) for line in lines]
    shift_waitlist_positions(class_id, records, removed_position)
    return [join_record(record) for record in records]


def promote_from_waitlist(class_id):
    
    booking_records = load_records(BOOKINGS_FILE, BOOKING_FIELDS)

    waitlisted = [
        (safe_int(record[BK_WAITLIST]), record)
        for record in booking_records
        if record[BK_CLASS] == class_id
        and record[BK_STATUS] == BOOKING_WAITLISTED
        and safe_int(record[BK_WAITLIST]) is not None
    ]

    if not waitlisted:
        return None

    waitlisted.sort(key=lambda item: item[0])
    promoted_position, promoted_record = waitlisted[0]

    promoted_record[BK_STATUS] = BOOKING_CONFIRMED
    promoted_record[BK_ATTENDANCE] = ATTENDANCE_NA
    promoted_record[BK_WAITLIST] = "0"

    shift_waitlist_positions(class_id, booking_records, promoted_position)

    updated_lines = [join_record(record) for record in booking_records]

    if not write_file(BOOKINGS_FILE, updated_lines):
        return None

    log_activity(
        "Booking", promoted_record[BK_ID], promoted_record[BK_MEMBER],
        "Booking promoted from waitlist"
    )

    return promoted_record


# Logging
def log_activity(action_type, record_id, user_id, description):
    """Append an activity entry to logs.txt."""
    log_line = join_record([
        get_current_date(),
        action_type,
        record_id,
        user_id,
        description
    ])

    return append_to_file(LOGS_FILE, log_line)