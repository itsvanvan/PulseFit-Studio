import login
import admin
import booking_officer
import member
import accountant
import maintenance


def open_role_menu(username, role):
    """Open the menu that matches the logged-in user's role."""

    if role == "Administrator":
        admin.admin_menu()

    elif role == "BookingOfficer":
        booking_officer.booking_officer_menu()

    elif role == "Member":
        member.member_menu()

    elif role == "Accountant":
        accountant.accountant_menu()

    elif role == "Maintenance":
        maintenance.maintenance_menu()

    else:
        print("\nError: Unknown user role.")


def goodbye_message():
    print("\n" + "=" * 55)
    print("         GOODBYE FROM PULSEFIT!    ")
    print("=" * 55)
    print("   Thank you for using PulseFit Studio System.")
    print("                 See you again! ")
    print("=" * 55)



if __name__ == "__main__":
    session = login.login()

    if session is not None:
        username, role = session
        open_role_menu(username, role)
        goodbye_message()