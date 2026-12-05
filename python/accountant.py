import utils


def find_booking_and_member(booking_id):
    # Look up a booking and its member, and check the member is active
    booking = utils.find_record_by_id(utils.BOOKINGS_FILE, booking_id, utils.BOOKING_FIELDS)

    if booking is None:
        print("Booking not found.")
        return None, None

    member_id = booking[utils.BK_MEMBER]
    member = utils.find_record_by_id(utils.MEMBERS_FILE, member_id, utils.MEMBER_FIELDS)

    if member is None:
        print("Member not found.")
        return None, None

    if member[utils.MEM_STATUS] != utils.STATUS_ACTIVE:
        print("Member is inactive.")
        return None, None

    return booking, member_id


def validate_payment(booking_id, amount_text, payment_status, payment_date, payment_method):
    # Validate payment input and return (True, payment_fields) or (False, None)
    booking, member_id = find_booking_and_member(booking_id)

    if booking is None:
        return False, None

    booking_status = booking[utils.BK_STATUS]

    if booking_status == utils.BOOKING_CANCELLED:
        print("Cannot record a new payment for a cancelled booking.")
        return False, None

    if booking_status == utils.BOOKING_COMPLETED:
        print("Cannot record a new payment for a completed booking.")
        return False, None

    amount = utils.safe_float(amount_text)

    if amount is None or amount <= 0:
        print("Amount must be a valid number greater than 0.")
        return False, None

    if payment_status == utils.PAYMENT_PAID:
        if not utils.valid_date(payment_date):
            print("Invalid payment date. Use YYYY-MM-DD.")
            return False, None

        if not payment_method:
            print("Payment method cannot be empty.")
            return False, None
    else:
        payment_date = "N/A"
        payment_method = "N/A"

    return True, [member_id, booking_id, amount, payment_date, payment_method, payment_status]


def record_payment():
    print("\n========== RECORD PAYMENT ==========")

    booking_id = input("Enter Booking ID: ").strip()

    if not booking_id:
        print("Booking ID cannot be empty.")
        return

    amount_text = input("Enter Amount: ").strip()

    print("\nPayment Status:")
    print("1. Paid")
    print("2. Pending")

    status_choice = input("Select Payment Status: ").strip().lower()

    # accept both menu numbers and status names
    if status_choice in ("1", "paid"):
        payment_status = utils.PAYMENT_PAID
        payment_date = input("Enter Payment Date (YYYY-MM-DD): ").strip()
        payment_method = input("Enter Payment Method: ").strip()
    elif status_choice in ("2", "pending"):
        payment_status = utils.PAYMENT_PENDING
        payment_date = "N/A"
        payment_method = "N/A"
    else:
        print("Invalid payment status. Please enter 1/Paid or 2/Pending.")
        return

    is_valid, payment_fields = validate_payment(
        booking_id, amount_text, payment_status, payment_date, payment_method
    )

    if not is_valid:
        return

    member_id, booking_id, amount, payment_date, payment_method, payment_status = payment_fields

    # Prevent more than one active payment record for the same booking
    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)

    for payment in payments:
        if payment[utils.PAY_BOOKING] == booking_id and payment[utils.PAY_STATUS] != utils.PAYMENT_REFUNDED:
            print("A payment record already exists for this booking.")
            return

    payment_id = utils.generate_id(utils.PAYMENTS_FILE, "P")

    new_payment = utils.join_record([
        payment_id, member_id, booking_id, f"{amount:.2f}", payment_date, payment_method, payment_status
    ])

    if not utils.append_to_file(utils.PAYMENTS_FILE, new_payment):
        return
    
    utils.log_activity("Payment", payment_id, member_id, "Payment recorded")

    print("Payment recorded successfully.")
    print("Payment ID:", payment_id)


def update_payment():
    print("\n========== UPDATE PAYMENT ==========")

    payment_id = input("Enter Payment ID: ").strip()

    if not payment_id:
        print("Payment ID cannot be empty.")
        return

    lines = utils.read_file(utils.PAYMENTS_FILE)

    if not lines:
        print("No payment records found.")
        return

    index = utils.find_line_index(lines, utils.PAY_ID, payment_id, utils.PAYMENT_FIELDS)

    if index == -1:
        print("Payment not found.")
        return

    fields = utils.split_record(lines[index])
    member_id = fields[utils.PAY_MEMBER]
    booking_id = fields[utils.PAY_BOOKING]
    payment_status = fields[utils.PAY_STATUS]

    print()
    utils.print_record(
        ["Member ID", "Booking ID", "Current Payment Status"],
        [member_id, booking_id, payment_status]
    )

    if payment_status == utils.PAYMENT_PENDING:
        print("\n1. Mark Payment as Paid")
        print("2. Cancel")

        choice = input("Enter your choice: ").strip()

        if choice != "1":
            print("Update cancelled.")
            return

        payment_date = input("Enter Payment Date (YYYY-MM-DD): ").strip()
        payment_method = input("Enter Payment Method: ").strip()

        if not utils.valid_date(payment_date):
            print("Invalid payment date. Use YYYY-MM-DD.")
            return

        if not payment_method:
            print("Payment method cannot be empty.")
            return

        fields[utils.PAY_DATE] = payment_date
        fields[utils.PAY_METHOD] = payment_method
        fields[utils.PAY_STATUS] = utils.PAYMENT_PAID
        description = "Payment updated to Paid"

    elif payment_status == utils.PAYMENT_PAID:
        booking = utils.find_record_by_id(utils.BOOKINGS_FILE, booking_id, utils.BOOKING_FIELDS)

        if booking is None:
            print("Booking not found.")
            return

        if booking[utils.BK_STATUS] != utils.BOOKING_CANCELLED:
            print("Only payments for cancelled bookings can be refunded.")
            return

        print("\n1. Refund Payment")
        print("2. Cancel")

        choice = input("Enter your choice: ").strip()

        if choice != "1":
            print("Update cancelled.")
            return

        fields[utils.PAY_STATUS] = utils.PAYMENT_REFUNDED
        description = "Payment refunded"

    elif payment_status == utils.PAYMENT_REFUNDED:
        print("Payment has already been refunded.")
        return

    else:
        print("Invalid payment status.")
        return

    lines[index] = utils.join_record(fields)

    if not utils.write_file(utils.PAYMENTS_FILE, lines):
        return

    utils.log_activity("Payment", payment_id, member_id, description)
    print("Payment updated successfully.")


def view_payments(status=None):
    print("\n========== PAYMENTS ==========")

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)

    if status:
        payments = [p for p in payments if p[utils.PAY_STATUS] == status]
        utils.print_table(
            utils.PAYMENT_HEADERS, payments,
            empty_message=f"No {status.lower()} payment records found."
        )
        return

    utils.print_table(utils.PAYMENT_HEADERS, payments, empty_message="No payment records found.")


def view_payments_menu():
    while True:
        print("\n========== VIEW PAYMENTS ==========")
        print("1. View All")
        print("2. View Paid")
        print("3. View Pending")
        print("4. View Refunded")
        print("5. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            view_payments()
        elif choice == "2":
            view_payments(utils.PAYMENT_PAID)
        elif choice == "3":
            view_payments(utils.PAYMENT_PENDING)
        elif choice == "4":
            view_payments(utils.PAYMENT_REFUNDED)
        elif choice == "5":
            return
        else:
            print("Invalid choice. Please select 1-5.")


def search_payment():
    while True:
        print("\n========== SEARCH PAYMENT ==========")
        print("1. Search by Payment ID")
        print("2. Search by Member ID")
        print("3. Search by Booking ID")
        print("4. Back")

        choice = input("Enter your choice: ").strip()
        field_map = {"1": utils.PAY_ID, "2": utils.PAY_MEMBER, "3": utils.PAY_BOOKING}

        if choice == "4":
            return

        if choice not in field_map:
            print("Invalid choice. Please select 1-4.")
            continue

        search_value = input("Enter value to search: ").strip()

        if not search_value:
            print("Search value cannot be empty.")
            continue

        matches = utils.find_records_by_field(
            utils.PAYMENTS_FILE, field_map[choice], search_value, utils.PAYMENT_FIELDS
        )

        utils.print_table(utils.PAYMENT_HEADERS, matches, empty_message="Payment record not found.")


def income_summary():
    print("\n========== INCOME SUMMARY ==========")

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    paid_payments = [p for p in payments if p[utils.PAY_STATUS] == utils.PAYMENT_PAID]

    utils.print_table(utils.PAYMENT_HEADERS, paid_payments, empty_message="No paid payment records found.")

    if not paid_payments:
        return

    total_revenue = sum(utils.safe_float(p[utils.PAY_AMOUNT]) or 0 for p in paid_payments)
    print(f"\nTotal Revenue: RM{total_revenue:.2f}")


def outstanding_payment_report():
    print("\n===== OUTSTANDING PAYMENT REPORT =====")

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    bookings = utils.load_records(utils.BOOKINGS_FILE, utils.BOOKING_FIELDS)

    booking_statuses = {b[utils.BK_ID]: b[utils.BK_STATUS] for b in bookings}

    outstanding = [
        payment for payment in payments
        if payment[utils.PAY_STATUS] == utils.PAYMENT_PENDING
        and booking_statuses.get(payment[utils.PAY_BOOKING]) == utils.BOOKING_CONFIRMED
    ]

    utils.print_table(utils.PAYMENT_HEADERS, outstanding, empty_message="No outstanding payments found.")

    if not outstanding:
        return

    total = sum(utils.safe_float(payment[utils.PAY_AMOUNT]) or 0 for payment in outstanding)
    print(f"\nTotal Outstanding Amount: RM{total:.2f}")


def generate_monthly_financial_summary():
    print("\n===== MONTHLY FINANCIAL SUMMARY =====")

    try:
        month = int(input("Enter month (1-12): ").strip())
        year = int(input("Enter year: ").strip())
    except ValueError:
        print("Invalid month or year.")
        return

    if not 1 <= month <= 12:
        print("Invalid month.")
        return

    if not 1 <= year <= 9999:
        print("Invalid year.")
        return

    payments = utils.load_records(utils.PAYMENTS_FILE, utils.PAYMENT_FIELDS)
    totals = {utils.PAYMENT_PAID: 0.0, utils.PAYMENT_PENDING: 0.0, utils.PAYMENT_REFUNDED: 0.0}
    month_payments = []

    for payment in payments:
        parsed_date = utils.parse_date(payment[utils.PAY_DATE])

        if parsed_date is None or parsed_date.month != month or parsed_date.year != year:
            continue

        month_payments.append(payment)
        status = payment[utils.PAY_STATUS]

        if status in totals:
            amount = utils.safe_float(payment[utils.PAY_AMOUNT])

            if amount is not None:
                totals[status] += amount

    month_name = utils.parse_date(f"{year:04d}-{month:02d}-01").strftime("%B")
    print(f"\nFinancial Period: {month_name} {year}")

    utils.print_table(
        utils.PAYMENT_HEADERS, month_payments,
        empty_message="No payment records found for this period."
    )

    if not month_payments:
        return

    totals_rows = [
        [utils.PAYMENT_PAID, f"RM{totals[utils.PAYMENT_PAID]:.2f}"],
        [utils.PAYMENT_PENDING, f"RM{totals[utils.PAYMENT_PENDING]:.2f}"],
        [utils.PAYMENT_REFUNDED, f"RM{totals[utils.PAYMENT_REFUNDED]:.2f}"]
    ]

    utils.print_table(["Payment Status", "Amount (RM)"], totals_rows, title="Totals for this period:")


def financial_reports_menu():
    while True:
        print("\n======= FINANCIAL REPORTS =======")
        print("1. Income Summary")
        print("2. Outstanding Payment Report")
        print("3. Monthly Financial Summary")
        print("4. Back to Main Menu")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            income_summary()
        elif choice == "2":
            outstanding_payment_report()
        elif choice == "3":
            generate_monthly_financial_summary()
        elif choice == "4":
            return
        else:
            print("Invalid choice. Please select 1-4.")


def manage_payments_menu():
    while True:
        print("\n========== MANAGE PAYMENTS ==========")
        print("1. Record Payment")
        print("2. Update Payment")
        print("3. View Payments")
        print("4. Search Payment")
        print("5. Back")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            record_payment()
        elif choice == "2":
            update_payment()
        elif choice == "3":
            view_payments_menu()
        elif choice == "4":
            search_payment()
        elif choice == "5":
            return
        else:
            print("Invalid choice. Please select 1-5.")


def accountant_menu():
    while True:
        print()
        print("======================================")
        print("         ACCOUNTANT MENU")
        print("======================================")
        print("1. Manage Payments")
        print("2. Financial Reports")
        print("3. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == "1":
            manage_payments_menu()
        elif choice == "2":
            financial_reports_menu()
        elif choice == "3":
            print("\nLogging out...")
            return
        else:
            print("Invalid choice. Please select 1-3.")


if __name__ == "__main__":
    accountant_menu()