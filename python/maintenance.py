import utils


def _set_equipment_status(equipment_id, new_status):
    lines = utils.read_file(utils.EQUIPMENT_FILE)
    index = utils.find_line_index(
        lines, utils.EQ_ID, equipment_id, utils.EQUIPMENT_FIELDS
    )

    if index == -1:
        return False

    fields = utils.split_record(lines[index])
    fields[utils.EQ_STATUS] = new_status
    lines[index] = utils.join_record(fields)

    return utils.write_file(utils.EQUIPMENT_FILE, lines)


def maintenance_menu():
    while True:
        print("\n======================================")
        print("          MAINTENANCE MENU")
        print("======================================")
        print("1. View Equipment")
        print("2. Search Equipment")
        print("3. Update Equipment Status")
        print("4. Add Maintenance Record")
        print("5. Update Maintenance Record")
        print("6. View Maintenance Records")
        print("7. Generate Maintenance Summary")
        print("8. Logout")

        choice = input("Enter your choice (1-8): ").strip()

        if choice == "1":
            view_equipment()
        elif choice == "2":
            search_equipment()
        elif choice == "3":
            update_equipment_status()
        elif choice == "4":
            add_maintenance_record()
        elif choice == "5":
            update_maintenance_record()
        elif choice == "6":
            view_maintenance_records()
        elif choice == "7":
            generate_maintenance_summary()
        elif choice == "8":
            print("\nLogging out...")
            return
        else:
            print("Invalid choice. Please select 1-8.")


def view_equipment():

    print("\n======================================")
    print("          VIEW EQUIPMENT")
    print("======================================")

    equipment = utils.load_records(
        utils.EQUIPMENT_FILE, utils.EQUIPMENT_FIELDS
    )

    utils.print_table(
        utils.EQUIPMENT_HEADERS,
        equipment,
        title="EQUIPMENT",
        empty_message="No equipment records found."
    )


def search_equipment():
    
    print("\n======================================")
    print("          SEARCH EQUIPMENT")
    print("======================================")
    
    search_value = input(
        "\nEnter Equipment ID or Equipment Name: "
    ).strip()

    if not search_value:
        print("Search value cannot be empty.")
        return

    equipment = utils.load_records(
        utils.EQUIPMENT_FILE, utils.EQUIPMENT_FIELDS
    )

    found = [
        record for record in equipment
        if (
            search_value.casefold() == record[utils.EQ_ID].casefold()
            or search_value.casefold() == record[utils.EQ_NAME].casefold()
        )
    ]

    if found:
        utils.print_table(
            utils.EQUIPMENT_HEADERS,
            found,
            title="SEARCH RESULTS"
        )
    else:
        print("Equipment not found.")


def update_equipment_status():

    print("\n======================================")
    print("          UPDATE EQUIPMENT STATUS")
    print("======================================")
       
    equipment_id = input("\nEnter Equipment ID: ").strip()

    if not equipment_id:
        print("Equipment ID cannot be empty.")
        return

    equipment = utils.find_record_by_id(
        utils.EQUIPMENT_FILE,
        equipment_id,
        utils.EQUIPMENT_FIELDS
    )

    if equipment is None:
        print("Equipment not found.")
        return

    utils.print_record(
        utils.EQUIPMENT_HEADERS,
        equipment,
        title="CURRENT EQUIPMENT"
    )

    print("\nAvailable Status Options:")
    print("1. Available")
    print("2. Maintenance")
    print("3. Unavailable")

    status_map = {
        "1": utils.EQUIP_STATUS_AVAILABLE,
        "2": utils.EQUIP_STATUS_MAINTENANCE,
        "3": utils.EQUIP_STATUS_UNAVAILABLE
    }

    choice = input("Enter the new status: ").strip()

    if choice not in status_map:
        print("Invalid equipment status.")
        return

    new_status = status_map[choice]

    if _set_equipment_status(equipment_id, new_status):
        utils.log_activity(
            "Equipment",
            equipment_id,
            "Maintenance Staff",
            "Equipment status updated"
        )
        print("Equipment status updated successfully.")


def add_maintenance_record():

    print("\n======================================")
    print("         ADD MAINTENANCE RECORD")
    print("======================================")
              
    equipment_id = input("\nEnter Equipment ID: ").strip()

    if not equipment_id:
        print("Equipment ID cannot be empty.")
        return

    equipment = utils.find_record_by_id(
        utils.EQUIPMENT_FILE,
        equipment_id,
        utils.EQUIPMENT_FIELDS
    )

    if equipment is None:
        print("Equipment not found.")
        return

    utils.print_record(
        utils.EQUIPMENT_HEADERS,
        equipment,
        title="EQUIPMENT"
    )

    date = input("Enter Date (YYYY-MM-DD): ").strip()

    if not utils.valid_date(date):
        print("Invalid date. Use YYYY-MM-DD.")
        return

    maintenance_type = input("Enter Maintenance Type: ").strip()

    if not maintenance_type:
        print("Maintenance type cannot be empty.")
        return

    description = input("Enter Description: ").strip()

    if not description:
        print("Description cannot be empty.")
        return

    print("\nMaintenance Status Options:")
    print("1. Pending")
    print("2. In Progress")
    print("3. Completed")

    status_map = {
        "1": utils.MAINT_STATUS_PENDING,
        "2": utils.MAINT_STATUS_IN_PROGRESS,
        "3": utils.MAINT_STATUS_COMPLETED
    }

    status_choice = input("Enter the status choice: ").strip()

    if status_choice not in status_map:
        print("Invalid maintenance status.")
        return

    status = status_map[status_choice]
    maintenance_id = utils.generate_id(
        utils.MAINTENANCE_FILE, "MT"
    )

    new_record = utils.join_record([
        maintenance_id,
        equipment_id,
        date,
        maintenance_type,
        description,
        status
    ])

    if not utils.append_to_file(
        utils.MAINTENANCE_FILE,
        new_record
    ):
        return

    if status == utils.MAINT_STATUS_IN_PROGRESS:
        _set_equipment_status(
            equipment_id,
            utils.EQUIP_STATUS_MAINTENANCE
        )
    elif status == utils.MAINT_STATUS_COMPLETED:
        _set_equipment_status(
            equipment_id,
            utils.EQUIP_STATUS_AVAILABLE
        )

    utils.log_activity(
        "Maintenance",
        maintenance_id,
        equipment_id,
        "Maintenance record added"
    )

    print("\nMaintenance record added successfully.")
    print("Maintenance ID:", maintenance_id)


def update_maintenance_record():

    print("\n======================================")
    print("       UPDATE MAINTENANCE RECORD")
    print("======================================")

    maintenance_id = input(
        "\nEnter Maintenance ID: "
    ).strip()

    if not maintenance_id:
        print("Maintenance ID cannot be empty.")
        return

    lines = utils.read_file(utils.MAINTENANCE_FILE)

    index = utils.find_line_index(
        lines,
        utils.MT_ID,
        maintenance_id,
        utils.MAINTENANCE_FIELDS
    )

    if index == -1:
        print("Maintenance record not found.")
        return

    fields = utils.split_record(lines[index])
    equipment_id = fields[utils.MT_EQUIPMENT]

    utils.print_record(
        utils.MAINTENANCE_HEADERS,
        fields,
        title="CURRENT MAINTENANCE RECORD"
    )

    new_date = input(
        "Enter Date (YYYY-MM-DD): "
    ).strip()

    if not utils.valid_date(new_date):
        print("Invalid date. Use YYYY-MM-DD.")
        return

    new_type = input(
        "Enter the new maintenance type: "
    ).strip()

    if not new_type:
        print("Maintenance type cannot be empty.")
        return

    new_description = input(
        "Enter the new description: "
    ).strip()

    if not new_description:
        print("Description cannot be empty.")
        return

    print("\nMaintenance Status Options:")
    print("1. Pending")
    print("2. In Progress")
    print("3. Completed")

    status_map = {
        "1": utils.MAINT_STATUS_PENDING,
        "2": utils.MAINT_STATUS_IN_PROGRESS,
        "3": utils.MAINT_STATUS_COMPLETED
    }

    status_choice = input("Enter the status: ").strip()

    if status_choice not in status_map:
        print("Invalid maintenance status.")
        return

    new_status = status_map[status_choice]

    fields[utils.MT_DATE] = new_date
    fields[utils.MT_TYPE] = new_type
    fields[utils.MT_DESCRIPTION] = new_description
    fields[utils.MT_STATUS] = new_status

    lines[index] = utils.join_record(fields)

    if not utils.write_file(
        utils.MAINTENANCE_FILE,
        lines
    ):
        return

    if new_status == utils.MAINT_STATUS_IN_PROGRESS:
        _set_equipment_status(
            equipment_id,
            utils.EQUIP_STATUS_MAINTENANCE
        )
    elif new_status == utils.MAINT_STATUS_COMPLETED:
        _set_equipment_status(
            equipment_id,
            utils.EQUIP_STATUS_AVAILABLE
        )

    utils.log_activity(
        "Maintenance",
        maintenance_id,
        equipment_id,
        "Maintenance record updated"
    )

    print("Maintenance record updated successfully.")


def view_maintenance_records():

    print("\n======================================")
    print("        VIEW MAINTENANCE RECORD")
    print("======================================")

    records = utils.load_records(
        utils.MAINTENANCE_FILE,
        utils.MAINTENANCE_FIELDS
    )

    utils.print_table(
        utils.MAINTENANCE_HEADERS,
        records,
        title="MAINTENANCE RECORDS",
        empty_message="No maintenance records found."
    )


def generate_maintenance_summary():

    print("\n======================================")
    print("     GENERATE MAINTENANCE SUMMARY")
    print("======================================")

    records = utils.load_records(
        utils.MAINTENANCE_FILE,
        utils.MAINTENANCE_FIELDS
    )

    if not records:
        print("\nNo maintenance records found.")
        return

    rows = [
        [
            record[utils.MT_ID],
            record[utils.MT_EQUIPMENT],
            record[utils.MT_DATE],
            record[utils.MT_TYPE],
            record[utils.MT_STATUS]
        ]
        for record in records
    ]

    utils.print_table(
        ["Maintenance ID", "Equipment ID", "Date", "Type", "Status"],
        rows,
        title="MAINTENANCE SUMMARY"
    )

    completed = sum(
        1 for record in records
        if record[utils.MT_STATUS] == utils.MAINT_STATUS_COMPLETED
    )

    pending = sum(
        1 for record in records
        if record[utils.MT_STATUS] == utils.MAINT_STATUS_PENDING
    )

    in_progress = sum(
        1 for record in records
        if record[utils.MT_STATUS] == utils.MAINT_STATUS_IN_PROGRESS
    )

    print(f"\nTotal Maintenance Records : {len(records)}")
    print(f"Maintenance Completed     : {completed}")
    print(f"Maintenance Pending       : {pending}")
    print(f"Maintenance In Progress   : {in_progress}")


if __name__ == "__main__":
    maintenance_menu()
