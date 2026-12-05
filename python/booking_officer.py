import utils


# Find member
def find_member(member_id):
    return utils.find_record_by_id(utils.MEMBERS_FILE, member_id, utils.MEMBER_FIELDS)


# Find class
def find_class(class_id):
    return utils.find_record_by_id(utils.CLASSES_FILE, class_id, utils.CLASS_FIELDS)


# Find booking
def find_booking(booking_id):
    return utils.find_record_by_id(utils.BOOKINGS_FILE, booking_id, utils.BOOKING_FIELDS)


# Booking officer menu
def booking_officer_menu():
    while True:
        print("\n====================================")
        print("          BOOKING OFFICER")
        print("====================================")
        print("1. Register Member")
        print("2. View Members")
        print("3. View Bookings")
        print("4. Make Booking")
        print("5. Cancel Booking")
        print("6. Reschedule Booking")
        print("7. Manage Waitlist")
        print("8. Record Attendance")
        print("9. View Attendance History")
        print("10. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            register_member()
        elif choice == "2":
            view_members()
        elif choice == "3":
            view_bookings()
        elif choice == "4":
            make_booking()
        elif choice == "5":
            cancel_booking()
        elif choice == "6":
            reschedule_booking()
        elif choice == "7":
            manage_waitlist()
        elif choice == "8":
            record_attendance()
        elif choice == "9":
            view_attendance_history()
        elif choice == "10":
            print("\nLogging out...")
            break
        else:
            print("Invalid choice. Please enter 1-10.")


# Register member
def register_member():
    print("\n====================================")
    print("           REGISTER MEMBER")
    print("====================================")

    name = input("Enter member name: ").strip()
    phone = input("Enter phone number: ").strip()
    email = input("Enter email: ").strip()
    membership_type = input("Enter membership type: ").strip()

    if not name:
        print("Member name cannot be empty.")
        return

    if not phone:
        print("Phone number cannot be empty.")
        return

    if not email:
        print("Email cannot be empty.")
        return

    if not membership_type:
        print("Membership type cannot be empty.")
        return

    members = utils.load_records(utils.MEMBERS_FILE, utils.MEMBER_FIELDS)

    # Check duplicate phone or email
    for member in members:
        if member[utils.MEM_PHONE] == phone:
            print("A member with this phone number already exists.")
            return

        if member[utils.MEM_EMAIL].lower() == email.lower():
            print("A member with this email already exists.")
            return

    member_id = utils.generate_id(utils.MEMBERS_FILE, "M")

    new_member = utils.join_record([
        member_id, name, phone, email, membership_type, utils.STATUS_ACTIVE
    ])

    if not utils.append_to_file(utils.MEMBERS_FILE, new_member):
        return

    utils.log_activity("Member", member_id, "BookingOfficer", "Member registered")
    print(f"Member {member_id} registered successfully.")


# View members
def view_members():
    print("\n====================================")
    print("              MEMBERS")
    print("====================================")

    members = utils.load_records(utils.MEMBERS_FILE, utils.MEMBER_FIELDS)
    utils.print_table(utils.MEMBER_HEADERS, members, empty_message="No members found.")


# View bookings
def view_bookings():
    print("\n====================================")
    print("              BOOKINGS")
    print("====================================")

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    utils.print_table(utils.BOOKING_HEADERS, bookings, empty_message="No bookings found.")


# Make booking
def make_booking():
    print("\n====================================")
    print("             MAKE BOOKING")
    print("====================================")

    member_id = input("Enter Member ID: ").strip()
    class_id = input("Enter Class ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if not class_id:
        print("Class ID cannot be empty.")
        return

    # Check member
    member = find_member(member_id)

    if member is None:
        print("Member ID not found.")
        return

    if member[utils.MEM_STATUS] != utils.STATUS_ACTIVE:
        print("Member is not active.")
        return

    # Check class
    class_record = find_class(class_id)

    if class_record is None:
        print("Class ID not found.")
        return

    if class_record[utils.CLS_STATUS] != utils.STATUS_ACTIVE:
        print("Class is not active.")
        return

    class_name = class_record[utils.CLS_NAME]
    class_date = class_record[utils.CLS_DATE]
    start_time = class_record[utils.CLS_START]
    capacity = utils.safe_int(class_record[utils.CLS_CAPACITY])

    if capacity is None or capacity <= 0:
        print("Invalid class capacity.")
        return

    if utils.parse_datetime(class_date, start_time) is None:
        print("Invalid class date or time.")
        return

    if not utils.is_future_datetime(class_date, start_time):
        print("Cannot book a class that has already started.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    # Check duplicate booking
    if utils.has_existing_booking(member_id, class_id, bookings):
        print("Member already has an active booking for this class.")
        return

    confirmed_count = utils.count_confirmed_bookings(class_id, bookings)

    # booking_officer.py, make_booking()
    booking_id = utils.generate_id(utils.BOOKINGS_FILE, "B")

    if confirmed_count < capacity:
        booking_status = utils.BOOKING_CONFIRMED
        waitlist_position = "0"
        print(f"Class available: {class_name}")
    else:
        booking_status = utils.BOOKING_WAITLISTED
        waitlist_position = str(utils.get_highest_waitlist_position(class_id, bookings) + 1)
        print(f"Class is full. Member will be waitlisted at position {waitlist_position}.")

    new_booking = utils.join_record([
        booking_id, member_id, class_id, utils.get_current_date(),
        booking_status, utils.ATTENDANCE_NA, waitlist_position
    ])

    if not utils.append_to_file(utils.BOOKINGS_FILE, new_booking):
        return
    
    utils.log_activity("Booking", booking_id, member_id, "Booking created")

    print(f"Booking {booking_id} created successfully.")
    print(f"Class: {class_name}")
    print(f"Status: {booking_status}")

    if booking_status == utils.BOOKING_WAITLISTED:
        print(f"Waitlist position: {waitlist_position}")


# Cancel booking
def cancel_booking(optional_booking_id=""):
    print("\n====================================")
    print("            CANCEL BOOKING")
    print("====================================")

    booking_id = optional_booking_id or input("Enter Booking ID: ").strip()

    if not booking_id:
        print("Booking ID cannot be empty.")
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
    current_status = fields[utils.BK_STATUS]
    class_id = fields[utils.BK_CLASS]
    member_id = fields[utils.BK_MEMBER]
    old_waitlist_position = utils.safe_int(fields[utils.BK_WAITLIST])

    if current_status == utils.BOOKING_CANCELLED:
        print("Booking is already cancelled.")
        return

    if current_status == utils.BOOKING_COMPLETED:
        print("Completed bookings cannot be cancelled.")
        return

    # Update booking
    fields[utils.BK_STATUS] = utils.BOOKING_CANCELLED
    fields[utils.BK_ATTENDANCE] = utils.ATTENDANCE_NA
    fields[utils.BK_WAITLIST] = "0"
    lines[index] = utils.join_record(fields)

    # Cancelling a Waitlisted booking frees no seat, but the members
    # behind it in line need to move up one position
    if current_status == utils.BOOKING_WAITLISTED and old_waitlist_position is not None:
        lines = utils.apply_waitlist_shift(lines, class_id, old_waitlist_position)

    if not utils.write_file(utils.BOOKINGS_FILE, lines):
        return

    utils.log_activity("Booking", booking_id, member_id, "Booking cancelled")

    # Cancelling a Confirmed booking frees a seat - promote the member
    # with the lowest waitlist position, if any
    if current_status == utils.BOOKING_CONFIRMED:
        promoted = utils.promote_from_waitlist(class_id)

        if promoted:
            print(f"Booking {promoted[utils.BK_ID]} was promoted from the waitlist.")

    print(f"Booking {booking_id} cancelled successfully.")


# Reschedule booking
def reschedule_booking():
    print("\n====================================")
    print("          RESCHEDULE BOOKING")
    print("====================================")

    booking_id = input("Enter Booking ID: ").strip()

    if not booking_id:
        print("Booking ID cannot be empty.")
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
    current_status = fields[utils.BK_STATUS]
    member_id = fields[utils.BK_MEMBER]
    old_class_id = fields[utils.BK_CLASS]
    old_waitlist_position = utils.safe_int(fields[utils.BK_WAITLIST])

    if current_status == utils.BOOKING_CANCELLED:
        print("Cancelled bookings cannot be rescheduled.")
        return

    if current_status == utils.BOOKING_COMPLETED:
        print("Completed bookings cannot be rescheduled.")
        return

    # Check member
    member = find_member(member_id)

    if member is None:
        print("Member ID not found.")
        return

    if member[utils.MEM_STATUS] != utils.STATUS_ACTIVE:
        print("Member is not active.")
        return

    new_class_id = input("Enter new Class ID: ").strip()

    if not new_class_id:
        print("Class ID cannot be empty.")
        return

    if new_class_id == old_class_id:
        print("New class must be different from the current class.")
        return

    # Check new class
    new_class = find_class(new_class_id)

    if new_class is None:
        print("New Class ID not found.")
        return

    if new_class[utils.CLS_STATUS] != utils.STATUS_ACTIVE:
        print("New class is not active.")
        return

    new_class_date = new_class[utils.CLS_DATE]
    new_class_start = new_class[utils.CLS_START]
    new_capacity = utils.safe_int(new_class[utils.CLS_CAPACITY])

    if new_capacity is None or new_capacity <= 0:
        print("Invalid class capacity.")
        return

    if not utils.is_future_datetime(new_class_date, new_class_start):
        print("Cannot reschedule to a class that has already started.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    # Check duplicate booking
    for record in bookings:
        if record[utils.BK_ID] == booking_id:
            continue

        if (
            record[utils.BK_MEMBER] == member_id
            and record[utils.BK_CLASS] == new_class_id
            and record[utils.BK_STATUS] != utils.BOOKING_CANCELLED
        ):
            print("Member already has an active booking for the new class.")
            return

    confirmed_count = utils.count_confirmed_bookings(new_class_id, bookings)

    if confirmed_count < new_capacity:
        new_status = utils.BOOKING_CONFIRMED
        new_waitlist_position = "0"
    else:
        new_status = utils.BOOKING_WAITLISTED
        new_waitlist_position = str(utils.get_highest_waitlist_position(new_class_id, bookings) + 1)

    fields[utils.BK_CLASS] = new_class_id
    fields[utils.BK_STATUS] = new_status
    fields[utils.BK_ATTENDANCE] = utils.ATTENDANCE_NA
    fields[utils.BK_WAITLIST] = new_waitlist_position
    lines[index] = utils.join_record(fields)

    # The booking has already moved off old_class_id above, so shifting
    # its old waitlist now only affects the members still behind it
    if current_status == utils.BOOKING_WAITLISTED and old_waitlist_position is not None:
        lines = utils.apply_waitlist_shift(lines, old_class_id, old_waitlist_position)

    if not utils.write_file(utils.BOOKINGS_FILE, lines):
        return

    utils.log_activity(
        "Booking", booking_id, member_id, f"Booking rescheduled to class {new_class_id}"
    )

    print(f"Booking {booking_id} rescheduled successfully.")
    print(f"New class: {new_class_id}")
    print(f"Status: {new_status}")

    if new_status == utils.BOOKING_WAITLISTED:
        print(f"Waitlist position: {new_waitlist_position}")


# Manage waitlist
def manage_waitlist():
    print("\n====================================")
    print("           MANAGE WAITLIST")
    print("====================================")

    class_id = input("Enter Class ID: ").strip()

    if not class_id:
        print("Class ID cannot be empty.")
        return

    if find_class(class_id) is None:
        print("Class ID not found.")
        return

    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    waitlisted = [
        (utils.safe_int(record[utils.BK_WAITLIST]), record)
        for record in bookings
        if record[utils.BK_CLASS] == class_id
        and record[utils.BK_STATUS] == utils.BOOKING_WAITLISTED
        and utils.safe_int(record[utils.BK_WAITLIST]) is not None
    ]

    waitlisted.sort(key=lambda item: item[0])
    rows = [[position, record[utils.BK_ID], record[utils.BK_MEMBER]] for position, record in waitlisted]

    utils.print_table(
        ["Position", "Booking ID", "Member ID"], rows,
        title="WAITLIST", empty_message="No members are currently waitlisted for this class."
    )


# Record attendance
def record_attendance():
    print("\n====================================")
    print("          RECORD ATTENDANCE")
    print("====================================")

    booking_id = input("Enter Booking ID: ").strip()

    if not booking_id:
        print("Booking ID cannot be empty.")
        return

    booking = find_booking(booking_id)

    if booking is None:
        print("Booking ID not found.")
        return

    if booking[utils.BK_STATUS] != utils.BOOKING_CONFIRMED:
        print("Attendance can only be recorded for confirmed bookings.")
        return

    print("\n1. Present")
    print("2. Absent")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        attendance = utils.ATTENDANCE_PRESENT
    elif choice == "2":
        attendance = utils.ATTENDANCE_ABSENT
    else:
        print("Invalid choice. Please enter 1 or 2.")
        return

    lines = utils.read_file(utils.BOOKINGS_FILE)
    index = utils.find_line_index(lines, utils.BK_ID, booking_id, utils.BOOKING_FIELDS)

    if index == -1:
        print("Booking ID not found.")
        return

    fields = utils.split_record(lines[index])
    fields[utils.BK_ATTENDANCE] = attendance
    lines[index] = utils.join_record(fields)

    if not utils.write_file(utils.BOOKINGS_FILE, lines):
        return

    utils.log_activity(
        "Attendance", booking_id, booking[utils.BK_MEMBER],
        f"Attendance recorded as {attendance}"
    )

    print(f"Attendance for booking {booking_id} recorded as {attendance}.")


# View attendance history
def view_attendance_history():
    print("\n====================================")
    print("        ATTENDANCE HISTORY")
    print("====================================")

    member_id = input("Enter Member ID: ").strip()

    if not member_id:
        print("Member ID cannot be empty.")
        return

    if find_member(member_id) is None:
        print("Member ID not found.")
        return

    classes = utils.load_records(utils.CLASSES_FILE, utils.CLASS_FIELDS)
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)
    class_names = {c[utils.CLS_ID]: c[utils.CLS_NAME] for c in classes}

    rows = [
        [
            b[utils.BK_ID], class_names.get(b[utils.BK_CLASS], "Unknown"),
            b[utils.BK_DATE], b[utils.BK_STATUS], b[utils.BK_ATTENDANCE]
        ]
        for b in bookings if b[utils.BK_MEMBER] == member_id
    ]

    utils.print_table(
        ["Booking ID", "Class", "Date", "Status", "Attendance"], rows,
        empty_message="No attendance history found."
    )


if __name__ == "__main__":
    booking_officer_menu()