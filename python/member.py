import utils


# Find member
def find_member(member_id):
    return utils.find_record_by_id(utils.MEMBERS_FILE, member_id, utils.MEMBER_FIELDS)


# Find class
def find_class(class_id):
    return utils.find_record_by_id(utils.CLASSES_FILE, class_id, utils.CLASS_FIELDS)


# Member menu
def member_menu():
    while True:
        print("\n======================================")
        print("             MEMBER MENU")
        print("======================================")
        print("1. View Available Classes")
        print("2. View Class Details")
        print("3. Request Booking")
        print("4. Join Waitlist")
        print("5. Cancel Booking")
        print("6. View Booking History")
        print("7. View Payment History")
        print("8. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_available_classes()
        elif choice == "2":
            view_class_details()
        elif choice == "3":
            request_booking()
        elif choice == "4":
            join_waitlist()
        elif choice == "5":
            cancel_booking()
        elif choice == "6":
            view_booking_history()
        elif choice == "7":
            view_payment_history()
        elif choice == "8":
            print("Logging out...")
            break
        else:
            print("Invalid choice. Please select 1 to 8.")


# View available classes
def view_available_classes():
    print("\n======================================")
    print("        AVAILABLE CLASSES")
    print("======================================")

    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    rows = []

    for fields in classes:
        if fields[utils.CLS_STATUS] != utils.STATUS_ACTIVE:
            continue

        if not utils.is_future_datetime(fields[utils.CLS_DATE], fields[utils.CLS_START]):
            continue

        capacity = utils.safe_int(fields[utils.CLS_CAPACITY])
        confirmed = utils.count_confirmed_bookings(fields[utils.CLS_ID], bookings)
        available = max(capacity - confirmed, 0) if capacity is not None else "N/A"

        rows.append([
            fields[utils.CLS_ID], fields[utils.CLS_NAME], fields[utils.CLS_INSTRUCTOR],
            fields[utils.CLS_VENUE], fields[utils.CLS_DIFFICULTY], fields[utils.CLS_DATE],
            fields[utils.CLS_START], fields[utils.CLS_END], fields[utils.CLS_CAPACITY], available
        ])

    headers = ["Class ID", "Class Name", "Instructor", "Venue", "Difficulty", "Date", "Start", "End", "Capacity", "Available"]
    utils.print_table(headers, rows, empty_message="No available classes found.")


# View class details
def view_class_details():
    print("\n======================================")
    print("         CLASS DETAILS")
    print("======================================")

    class_id = input("Enter Class ID: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    class_record = find_class(class_id)

    if class_record is None:
        print("Class not found.")
        return

    headers = list(utils.CLASS_HEADERS)
    values = list(class_record)

    # Add the live availability to the card for active classes
    if class_record[utils.CLS_STATUS] == utils.STATUS_ACTIVE:
        capacity = utils.safe_int(class_record[utils.CLS_CAPACITY])

        if capacity is not None:
            bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
            confirmed = utils.count_confirmed_bookings(class_id, bookings)
            headers.append("Available Slots")
            values.append(max(capacity - confirmed, 0))

    print()
    utils.print_record(headers, values)


# Shared checks for Request Booking and Join Waitlist
def _validate_member_and_class(member_id, class_id):
    member = find_member(member_id)

    if member is None:
        print("Member ID not found.")
        return None, None

    if member[utils.MEM_STATUS] != utils.STATUS_ACTIVE:
        print("Member account is not active.")
        return None, None

    class_record = find_class(class_id)

    if class_record is None:
        print("Class ID not found.")
        return None, None

    if class_record[utils.CLS_STATUS] != utils.STATUS_ACTIVE:
        print("This class is not available.")
        return None, None

    if not utils.is_future_datetime(class_record[utils.CLS_DATE], class_record[utils.CLS_START]):
        print("This class has already started.")
        return None, None

    return member, class_record


# Shared save step for Request Booking and Join Waitlist
def _save_new_booking(member_id, class_id, status, waitlist_position, description):
    booking_id = utils.generate_id(utils.BOOKINGS_FILE, "B")

    new_booking = utils.join_record([
        booking_id, member_id, class_id, utils.get_current_date(),
        status, utils.ATTENDANCE_NA, waitlist_position
    ])

    if not utils.append_to_file(utils.BOOKINGS_FILE, new_booking):
        return None

    utils.log_activity("Booking", booking_id, member_id, description)
    return booking_id


# Request booking
def request_booking():
    print("\n======================================")
    print("          REQUEST BOOKING")
    print("======================================")

    member_id = input("Enter Member ID: ").strip()
    class_id = input("Enter Class ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if not class_id:
        print("Class ID cannot be empty.")
        return

    member, class_record = _validate_member_and_class(member_id, class_id)

    if member is None:
        return

    capacity = utils.safe_int(class_record[utils.CLS_CAPACITY])

    if capacity is None or capacity <= 0:
        print("Class capacity is invalid.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    if utils.has_existing_booking(member_id, class_id, bookings):
        print("Member already has a booking for this class.")
        return

    confirmed_count = utils.count_confirmed_bookings(class_id, bookings)

    if confirmed_count < capacity:
        status = utils.BOOKING_CONFIRMED
        waitlist_position = "0"
        print("Class has available slots.")
        print("Booking confirmed.")
        description = "Booking created"
    else:
        status = utils.BOOKING_WAITLISTED
        waitlist_position = str(utils.get_highest_waitlist_position(class_id, bookings) + 1)
        print("Class is full.")
        print("Member added to waitlist.")
        print("Waitlist Position:", waitlist_position)
        description = "Added to waitlist"

    booking_id = _save_new_booking(member_id, class_id, status, waitlist_position, description)

    if booking_id:
        print("Booking ID:", booking_id)


# Join waitlist
def join_waitlist():
    print("\n======================================")
    print("           JOIN WAITLIST")
    print("======================================")

    member_id = input("Enter Member ID: ").strip()
    class_id = input("Enter Class ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if not class_id:
        print("Class ID cannot be empty.")
        return

    member, class_record = _validate_member_and_class(member_id, class_id)

    if member is None:
        return

    capacity = utils.safe_int(class_record[utils.CLS_CAPACITY])

    if capacity is None or capacity <= 0:
        print("Class capacity is invalid.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    if utils.has_existing_booking(member_id, class_id, bookings):
        print("Member already has a booking for this class.")
        return

    confirmed_count = utils.count_confirmed_bookings(class_id, bookings)

    if confirmed_count < capacity:
        print("Class still has available slots.")
        print("Please use Request Booking instead.")
        return

    waitlist_position = str(utils.get_highest_waitlist_position(class_id, bookings) + 1)
    booking_id = _save_new_booking(
        member_id, class_id, utils.BOOKING_WAITLISTED, waitlist_position, "Added to waitlist"
    )

    if booking_id:
        print("Member added to waitlist.")
        print("Booking ID:", booking_id)
        print("Waitlist Position:", waitlist_position)


# Cancel booking
def cancel_booking():
    print("\n======================================")
    print("           CANCEL BOOKING")
    print("======================================")

    member_id = input("Enter Member ID: ").strip()
    booking_id = input("Enter Booking ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if not booking_id:
        print("Booking ID cannot be empty.")
        return

    if find_member(member_id) is None:
        print("Member ID not found.")
        return

    lines = utils.read_file(utils.BOOKINGS_FILE)

    if not lines:
        print("No bookings found.")
        return

    index = utils.find_line_index(lines, utils.BK_ID, booking_id, utils.BOOKING_FIELDS)

    if index == -1:
        print("Booking ID not found.")
        return

    fields = utils.split_record(lines[index])

    if fields[utils.BK_MEMBER] != member_id:
        print("You can only cancel your own booking.")
        return

    current_status = fields[utils.BK_STATUS]

    if current_status == utils.BOOKING_CANCELLED:
        print("Booking is already cancelled.")
        return

    if current_status == utils.BOOKING_COMPLETED:
        print("Completed booking cannot be cancelled.")
        return

    class_id = fields[utils.BK_CLASS]
    old_waitlist_position = utils.safe_int(fields[utils.BK_WAITLIST])

    fields[utils.BK_STATUS] = utils.BOOKING_CANCELLED
    fields[utils.BK_ATTENDANCE] = utils.ATTENDANCE_NA
    fields[utils.BK_WAITLIST] = "0"
    lines[index] = utils.join_record(fields)

    if current_status == utils.BOOKING_WAITLISTED and old_waitlist_position is not None:
        lines = utils.apply_waitlist_shift(lines, class_id, old_waitlist_position)

    if not utils.write_file(utils.BOOKINGS_FILE, lines):
        return

    utils.log_activity("Booking", booking_id, member_id, "Booking cancelled")
    print("Booking cancelled successfully.")

    if current_status == utils.BOOKING_CONFIRMED:
        promoted = utils.promote_from_waitlist(class_id)

        if promoted:
            print("A waitlisted member has been promoted.")
            print("Member ID:", promoted[utils.BK_MEMBER])


# View booking history
def view_booking_history():
    print("\n======================================")
    print("          BOOKING HISTORY")
    print("======================================")

    member_id = input("Enter Member ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if find_member(member_id) is None:
        print("Member ID not found.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    class_names = {record[utils.CLS_ID]: record[utils.CLS_NAME] for record in classes}

    rows = [
        [
            b[utils.BK_ID], class_names.get(b[utils.BK_CLASS], "Unknown"), b[utils.BK_CLASS],
            b[utils.BK_DATE], b[utils.BK_STATUS], b[utils.BK_ATTENDANCE], b[utils.BK_WAITLIST]
        ]
        for b in bookings if b[utils.BK_MEMBER] == member_id
    ]

    headers = ["Booking ID", "Class", "Class ID", "Booking Date", "Status", "Attendance", "Waitlist Pos"]
    utils.print_table(headers, rows, empty_message="No booking history found.")


# View payment history
def view_payment_history():
    print("\n======================================")
    print("          PAYMENT HISTORY")
    print("======================================")

    member_id = input("Enter Member ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if find_member(member_id) is None:
        print("Member ID not found.")
        return

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    rows = [p for p in payments if p[utils.PAY_MEMBER] == member_id]

    utils.print_table(utils.PAYMENT_HEADERS, rows, empty_message="No payment records found.")


if __name__ == "__main__":
    member_menu()