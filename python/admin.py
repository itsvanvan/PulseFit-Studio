import utils


# Class business logic
def class_time_conflict(date, start_time, end_time, venue, exclude_id=""):
    # Check whether another active class uses the same venue and time
    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)

    for class_id, _name, _instructor, existing_venue, _difficulty, existing_date, existing_start, existing_end, _capacity, status in classes:
        if class_id == exclude_id or status == utils.STATUS_CANCELLED:
            continue
        if existing_date == date and existing_venue.lower() == venue.lower():
            if start_time < existing_end and end_time > existing_start:
                return True

    return False


def validate_class_input(class_name, instructor, venue, difficulty, date, start_time, end_time, capacity_text):
    # Validate class input and return (True, capacity) or (False, error)
    if not class_name:
        return False, "Class name cannot be empty."
    if not instructor:
        return False, "Instructor name cannot be empty."
    if not venue:
        return False, "Venue cannot be empty."
    if not difficulty:
        return False, "Difficulty cannot be empty."
    if not utils.valid_date(date):
        return False, "Invalid date. Use YYYY-MM-DD."
    if not utils.valid_time(start_time):
        return False, "Invalid start time. Use HH:MM."
    if not utils.valid_time(end_time):
        return False, "Invalid end time. Use HH:MM."
    if start_time >= end_time:
        return False, "Start time must be earlier than end time."
    if not utils.valid_capacity(capacity_text):
        return False, "Capacity must be a positive whole number."

    return True, int(capacity_text)


def _prompt_or_keep(prompt, current_value):
    # Ask for a new value or keep the current value
    entered = input(f"{prompt} [{current_value}]: ").strip()
    return entered if entered else current_value


# Administrator menu
def admin_menu():
    while True:
        print("\n====================================")
        print("       STUDIO ADMINISTRATOR")
        print("====================================")
        print("1. Manage Classes")
        print("2. View Members")
        print("3. View Bookings")
        print("4. View Payments")
        print("5. View Equipment")
        print("6. View Maintenance Records")
        print("7. Generate Overall Reports")
        print("8. View Activity Logs")
        print("9. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            manage_classes()
        elif choice == "2":
            view_members()
        elif choice == "3":
            view_bookings()
        elif choice == "4":
            view_payments()
        elif choice == "5":
            view_equipment()
        elif choice == "6":
            view_maintenance_records()
        elif choice == "7":
            generate_reports()
        elif choice == "8":
            view_logs()
        elif choice == "9":
            print("\nLogging out...")
            break
        else:
            print("Invalid choice. Please enter 1-9.")


# Manage classes
def manage_classes():
    while True:
        print("\n====================================")
        print("          MANAGE CLASSES")
        print("====================================")
        print("1. Add New Class")
        print("2. View All Classes")
        print("3. Search Class")
        print("4. Update Class")
        print("5. Remove Class")
        print("6. Cancel Class")
        print("7. Restore Class")
        print("8. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            add_class()
        elif choice == "2":
            view_all_classes()
        elif choice == "3":
            search_class()
        elif choice == "4":
            update_class()
        elif choice == "5":
            remove_class()
        elif choice == "6":
            cancel_class()
        elif choice == "7":
            restore_class()
        elif choice == "8":
            break
        else:
            print("Invalid choice. Please enter 1-8.")


def add_class():
    print("\n====================================")
    print("             ADD NEW CLASS")
    print("====================================")

    class_name = input("Enter class name: ").strip()
    instructor = input("Enter instructor name: ").strip()
    venue = input("Enter venue: ").strip()
    difficulty = input("Enter difficulty: ").strip()
    date = input("Enter date (YYYY-MM-DD): ").strip()
    start_time = input("Enter start time (HH:MM): ").strip()
    end_time = input("Enter end time (HH:MM): ").strip()
    capacity_text = input("Enter capacity: ").strip()

    is_valid, result = validate_class_input(
        class_name, instructor, venue, difficulty,
        date, start_time, end_time, capacity_text
    )

    if not is_valid:
        print("Error:", result)
        return

    if class_time_conflict(date, start_time, end_time, venue):
        print("Error: Another active class already exists at this venue and time.")
        return

    class_id = utils.generate_id(utils.CLASSES_FILE, "C")
    new_class = utils.join_record([
        class_id, class_name, instructor, venue, difficulty,
        date, start_time, end_time, result, utils.STATUS_ACTIVE
    ])

    if not utils.append_to_file(utils.CLASSES_FILE, new_class):
        return
    
    utils.log_activity("Class", class_id, "Admin", "Class added")
    print(f"Class {class_id} added successfully.")


def view_all_classes():
    print("\n====================================")
    print("             ALL CLASSES")
    print("====================================")

    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    utils.print_table(utils.CLASS_HEADERS, classes, empty_message="No classes found.")


def search_class():
    print("\n====================================")
    print("             SEARCH CLASS")
    print("====================================")

    search_value = input("Enter Class ID or Class Name: ").strip().lower()

    if not search_value:
        print("Search value cannot be empty.")
        return

    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    matches = [
        fields for fields in classes
        if fields[utils.CLS_ID].lower() == search_value or fields[utils.CLS_NAME].lower() == search_value
    ]

    utils.print_table(utils.CLASS_HEADERS, matches, empty_message="No matching class found.")


def update_class():
    print("\n====================================")
    print("             UPDATE CLASS")
    print("====================================")

    class_id = input("Enter Class ID to update: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    lines = utils.read_file(utils.CLASSES_FILE)

    if not lines:
        print("No classes found.")
        return

    index = utils.find_line_index(lines, utils.CLS_ID, class_id, utils.CLASS_FIELDS)

    if index == -1:
        print("Class ID not found.")
        return

    fields = utils.split_record(lines[index])

    if fields[utils.CLS_STATUS] == utils.STATUS_COMPLETED:
        print("Completed classes cannot be updated.")
        return

    utils.print_record(utils.CLASS_HEADERS, fields, title="Current class:")
    print("\nPress Enter to keep the current value.")

    class_name = _prompt_or_keep("Class name", fields[utils.CLS_NAME])
    instructor = _prompt_or_keep("Instructor", fields[utils.CLS_INSTRUCTOR])
    venue = _prompt_or_keep("Venue", fields[utils.CLS_VENUE])
    difficulty = _prompt_or_keep("Difficulty", fields[utils.CLS_DIFFICULTY])
    date = _prompt_or_keep("Date", fields[utils.CLS_DATE])
    start_time = _prompt_or_keep("Start time", fields[utils.CLS_START])
    end_time = _prompt_or_keep("End time", fields[utils.CLS_END])
    capacity_text = _prompt_or_keep("Capacity", fields[utils.CLS_CAPACITY])

    is_valid, result = validate_class_input(
        class_name, instructor, venue, difficulty,
        date, start_time, end_time, capacity_text
    )

    if not is_valid:
        print("Error:", result)
        return

    if class_time_conflict(date, start_time, end_time, venue, class_id):
        print("Error: Another active class conflicts at the same venue and time.")
        return

    fields[utils.CLS_NAME] = class_name
    fields[utils.CLS_INSTRUCTOR] = instructor
    fields[utils.CLS_VENUE] = venue
    fields[utils.CLS_DIFFICULTY] = difficulty
    fields[utils.CLS_DATE] = date
    fields[utils.CLS_START] = start_time
    fields[utils.CLS_END] = end_time
    fields[utils.CLS_CAPACITY] = result
    lines[index] = utils.join_record(fields)

    if not utils.write_file(utils.CLASSES_FILE, lines):
        return

    utils.log_activity("Class", class_id, "Admin", "Class updated")
    print(f"Class {class_id} updated successfully.")


def _deactivate_class(class_id, action_word):
    # Cancel a class and its affected bookings
    lines = utils.read_file(utils.CLASSES_FILE)

    if not lines:
        print("No classes found.")
        return

    index = utils.find_line_index(lines, utils.CLS_ID, class_id, utils.CLASS_FIELDS)

    if index == -1:
        print("Class ID not found.")
        return

    fields = utils.split_record(lines[index])
    status = fields[utils.CLS_STATUS]

    if status == utils.STATUS_COMPLETED:
        print(f"Completed classes cannot be {action_word}.")
        return

    if status == utils.STATUS_CANCELLED:
        print("Class is already cancelled.")
        return

    fields[utils.CLS_STATUS] = utils.STATUS_CANCELLED
    lines[index] = utils.join_record(fields)

    if not utils.write_file(utils.CLASSES_FILE, lines):
        return

    cancel_affected_bookings(class_id)
    utils.log_activity("Class", class_id, "Admin", f"Class {action_word}")
    print(f"Class {class_id} {action_word} successfully.")


def remove_class():
    print("\n====================================")
    print("             REMOVE CLASS")
    print("====================================")

    class_id = input("Enter Class ID to remove: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    _deactivate_class(class_id, "removed")


def cancel_class():
    print("\n====================================")
    print("             CANCEL CLASS")
    print("====================================")

    class_id = input("Enter Class ID to cancel: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    _deactivate_class(class_id, "cancelled")


def cancel_affected_bookings(class_id):
    lines = utils.read_file(utils.BOOKINGS_FILE)

    if not lines:
        return

    changed = False

    for index, line in enumerate(lines):
        fields = utils.split_record(line)

        if len(fields) != utils.BOOKING_FIELDS:
            continue

        if fields[utils.BK_CLASS] != class_id:
            continue

        if fields[utils.BK_STATUS] in (utils.BOOKING_CONFIRMED, utils.BOOKING_WAITLISTED):
            booking_id = fields[utils.BK_ID]
            member_id = fields[utils.BK_MEMBER]

            fields[utils.BK_STATUS] = utils.BOOKING_CANCELLED
            fields[utils.BK_ATTENDANCE] = utils.ATTENDANCE_NA
            fields[utils.BK_WAITLIST] = "0"
            lines[index] = utils.join_record(fields)
            changed = True

            utils.log_activity(
                "Booking", booking_id, member_id,
                "Booking cancelled because class was cancelled"
            )

    if changed:
        utils.write_file(utils.BOOKINGS_FILE, lines)


def restore_class():
    print("\n====================================")
    print("             RESTORE CLASS")
    print("====================================")

    class_id = input("Enter Class ID to restore: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    lines = utils.read_file(utils.CLASSES_FILE)

    if not lines:
        print("No classes found.")
        return

    index = utils.find_line_index(lines, utils.CLS_ID, class_id, utils.CLASS_FIELDS)

    if index == -1:
        print("Class ID not found.")
        return

    fields = utils.split_record(lines[index])

    if fields[utils.CLS_STATUS] != utils.STATUS_CANCELLED:
        print("Only cancelled classes can be restored.")
        return

    if class_time_conflict(
        fields[utils.CLS_DATE], fields[utils.CLS_START],
        fields[utils.CLS_END], fields[utils.CLS_VENUE], class_id
    ):
        print("Cannot restore class because of a venue/time conflict.")
        return

    fields[utils.CLS_STATUS] = utils.STATUS_ACTIVE
    lines[index] = utils.join_record(fields)

    if not utils.write_file(utils.CLASSES_FILE, lines):
        return

    utils.log_activity("Class", class_id, "Admin", "Class restored")
    print(f"Class {class_id} restored successfully.")


# View records

def view_members():
    print("\n====================================")
    print("              MEMBERS")
    print("====================================")

    members = utils.load_records(utils.MEMBERS_FILE, utils.MEMBER_FIELDS)
    utils.print_table(utils.MEMBER_HEADERS, members, empty_message="No members found.")


def view_bookings():
    print("\n====================================")
    print("              BOOKINGS")
    print("====================================")

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    utils.print_table(utils.BOOKING_HEADERS, bookings, empty_message="No bookings found.")


def view_payments():
    print("\n====================================")
    print("              PAYMENTS")
    print("====================================")

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    utils.print_table(utils.PAYMENT_HEADERS, payments, empty_message="No payments found.")


def view_equipment():
    print("\n====================================")
    print("             EQUIPMENT")
    print("====================================")

    equipment = utils.load_records(utils.EQUIPMENT_FILE, utils.EQUIPMENT_FIELDS)
    utils.print_table(utils.EQUIPMENT_HEADERS, equipment, empty_message="No equipment found.")


def view_maintenance_records():
    print("\n====================================")
    print("        MAINTENANCE RECORDS")
    print("====================================")

    records = utils.load_records(utils.MAINTENANCE_FILE, utils.MAINTENANCE_FIELDS)
    utils.print_table(utils.MAINTENANCE_HEADERS, records, empty_message="No maintenance records found.")


def view_logs():
    print("\n====================================")
    print("           ACTIVITY LOGS")
    print("====================================")

    logs = utils.load_records(utils.LOGS_FILE, utils.LOG_FIELDS)
    utils.print_table(utils.LOG_HEADERS, logs, empty_message="No activity logs found.")


# Reports

def generate_reports():
    while True:
        print("\n====================================")
        print("          OVERALL REPORTS")
        print("====================================")
        print("1. Total Bookings")
        print("2. Revenue")
        print("3. Most Popular Classes")
        print("4. Available Slots")
        print("5. Member Summary")
        print("6. Class Summary")
        print("7. Attendance Summary")
        print("8. Overall Studio Summary")
        print("9. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            report_total_bookings()
        elif choice == "2":
            report_revenue()
        elif choice == "3":
            report_popular_classes()
        elif choice == "4":
            report_available_slots()
        elif choice == "5":
            report_member_summary()
        elif choice == "6":
            report_class_summary()
        elif choice == "7":
            report_attendance_summary()
        elif choice == "8":
            report_overall_summary()
        elif choice == "9":
            break
        else:
            print("Invalid choice. Please enter 1-9.")


def report_total_bookings():
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    rows = [[b[utils.BK_ID], b[utils.BK_MEMBER], b[utils.BK_CLASS], b[utils.BK_STATUS]] for b in bookings]

    utils.print_table(
        ["Booking ID", "Member ID", "Class ID", "Status"], rows,
        title="TOTAL BOOKINGS", empty_message="No bookings found."
    )

    if not bookings:
        return

    confirmed = sum(1 for b in bookings if b[utils.BK_STATUS] == utils.BOOKING_CONFIRMED)
    completed = sum(1 for b in bookings if b[utils.BK_STATUS] == utils.BOOKING_COMPLETED)
    cancelled = sum(1 for b in bookings if b[utils.BK_STATUS] == utils.BOOKING_CANCELLED)
    waitlisted = sum(1 for b in bookings if b[utils.BK_STATUS] == utils.BOOKING_WAITLISTED)

    print(f"\nConfirmed bookings  : {confirmed}")
    print(f"Completed bookings  : {completed}")
    print(f"Cancelled bookings  : {cancelled}")
    print(f"Waitlisted bookings : {waitlisted}")
    print(f"Total bookings      : {confirmed + completed}")


def report_revenue():
    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    rows = [
        [
            p[utils.PAY_ID], p[utils.PAY_MEMBER], p[utils.PAY_BOOKING],
            f"{(utils.safe_float(p[utils.PAY_AMOUNT]) or 0.0):.2f}", p[utils.PAY_STATUS]
        ]
        for p in payments
    ]

    utils.print_table(
        ["Payment ID", "Member ID", "Booking ID", "Amount (RM)", "Status"], rows,
        title="REVENUE REPORT", empty_message="No payment records found."
    )

    if not payments:
        return

    paid_total = sum(utils.safe_float(p[utils.PAY_AMOUNT]) or 0.0 for p in payments if p[utils.PAY_STATUS] == utils.PAYMENT_PAID)
    pending_total = sum(utils.safe_float(p[utils.PAY_AMOUNT]) or 0.0 for p in payments if p[utils.PAY_STATUS] == utils.PAYMENT_PENDING)
    refunded_total = sum(utils.safe_float(p[utils.PAY_AMOUNT]) or 0.0 for p in payments if p[utils.PAY_STATUS] == utils.PAYMENT_REFUNDED)

    print(f"\nPaid Total     : RM {paid_total:.2f}")
    print(f"Pending Total  : RM {pending_total:.2f}")
    print(f"Refunded Total : RM {refunded_total:.2f}")
    print(f"Total Revenue  : RM {paid_total:.2f}")


def report_popular_classes():
    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    class_counts = []

    for class_record in classes:
        class_id = class_record[utils.CLS_ID]
        class_name = class_record[utils.CLS_NAME]
        count = sum(
            1 for b in bookings
            if b[utils.BK_CLASS] == class_id and b[utils.BK_STATUS] in (utils.BOOKING_CONFIRMED, utils.BOOKING_COMPLETED)
        )
        class_counts.append((class_name, class_id, count))

    class_counts.sort(key=lambda item: item[2], reverse=True)
    rows = [[name, class_id, count] for name, class_id, count in class_counts]

    utils.print_table(
        ["Class Name", "Class ID", "Bookings"], rows,
        title="MOST POPULAR CLASSES", empty_message="No classes found."
    )

    if class_counts:
        top_name, top_id, top_count = class_counts[0]
        print(f"\nMost Popular Class: {top_name} ({top_id}) with {top_count} booking(s)")


def report_available_slots():
    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    rows = []
    total_capacity = 0
    total_booked = 0

    for class_record in classes:
        class_id = class_record[utils.CLS_ID]
        class_name = class_record[utils.CLS_NAME]
        status = class_record[utils.CLS_STATUS]
        capacity = utils.safe_int(class_record[utils.CLS_CAPACITY])

        if capacity is None:
            continue


        if status == utils.STATUS_CANCELLED:
            booked = 0
            available = 0
        else:
            booked = sum(
                1 for b in bookings
                if b[utils.BK_CLASS] == class_id and b[utils.BK_STATUS] == utils.BOOKING_CONFIRMED
            )

            available = max(capacity - booked, 0)
        total_capacity += capacity
        total_booked += booked

        rows.append([class_id, class_name, capacity, booked, available, status])

    utils.print_table(
        ["Class ID", "Class Name", "Capacity", "Booked", "Available", "Status"], rows,
        title="AVAILABLE SLOTS", empty_message="No classes found."
    )

    if not rows:
        return

    print(f"\nTotal Capacity  : {total_capacity}")
    print(f"Total Booked    : {total_booked}")
    print(f"Total Available : {max(total_capacity - total_booked, 0)}")


def report_member_summary():
    members = utils.load_records(utils.MEMBERS_FILE, utils.MEMBER_FIELDS)
    rows = [[m[utils.MEM_ID], m[utils.MEM_NAME], m[utils.MEM_TYPE], m[utils.MEM_STATUS]] for m in members]

    utils.print_table(
        ["Member ID", "Name", "Membership Type", "Status"], rows,
        title="MEMBER SUMMARY", empty_message="No members found."
    )

    if not members:
        return

    active = sum(1 for m in members if m[utils.MEM_STATUS] == utils.STATUS_ACTIVE)
    inactive = sum(1 for m in members if m[utils.MEM_STATUS] == "Inactive")

    print(f"\nActive members   : {active}")
    print(f"Inactive members : {inactive}")
    print(f"Total members    : {active + inactive}")


def report_class_summary():
    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    rows = [[c[utils.CLS_ID], c[utils.CLS_NAME], c[utils.CLS_DATE], c[utils.CLS_STATUS]] for c in classes]

    utils.print_table(
        ["Class ID", "Class Name", "Date", "Status"], rows,
        title="CLASS SUMMARY", empty_message="No classes found."
    )

    if not classes:
        return

    active = sum(1 for c in classes if c[utils.CLS_STATUS] == utils.STATUS_ACTIVE)
    cancelled = sum(1 for c in classes if c[utils.CLS_STATUS] == utils.STATUS_CANCELLED)
    completed = sum(1 for c in classes if c[utils.CLS_STATUS] == utils.STATUS_COMPLETED)

    print(f"\nActive classes     : {active}")
    print(f"Cancelled classes  : {cancelled}")
    print(f"Completed classes  : {completed}")
    print(f"Total classes      : {active + cancelled + completed}")


def report_attendance_summary():
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    recorded = [b for b in bookings if b[utils.BK_ATTENDANCE] in (utils.ATTENDANCE_PRESENT, utils.ATTENDANCE_ABSENT)]
    rows = [[b[utils.BK_ID], b[utils.BK_MEMBER], b[utils.BK_CLASS], b[utils.BK_ATTENDANCE]] for b in recorded]

    utils.print_table(
        ["Booking ID", "Member ID", "Class ID", "Attendance"], rows,
        title="ATTENDANCE SUMMARY", empty_message="No attendance records found."
    )

    if not recorded:
        return

    present = sum(1 for b in recorded if b[utils.BK_ATTENDANCE] == utils.ATTENDANCE_PRESENT)
    absent = sum(1 for b in recorded if b[utils.BK_ATTENDANCE] == utils.ATTENDANCE_ABSENT)

    print(f"\nPresent : {present}")
    print(f"Absent  : {absent}")
    print(f"Total attendance records : {present + absent}")


def report_overall_summary():
    print("\n===== Overall Studio Summary =====")
    report_total_bookings()
    print()
    report_revenue()
    print()
    report_member_summary()
    print()
    report_class_summary()
    print()
    report_attendance_summary()


# Program start

if __name__ == "__main__":
    admin_menu()