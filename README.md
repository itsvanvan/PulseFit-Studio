# PulseFit Studio - Fitness Studio Class Booking System

## 1. Project Overview

PulseFit Studio is a Python-based Fitness Studio Class Booking System designed to support the daily operations of a boutique fitness studio. The system provides a command-line interface (CLI) for managing fitness classes, member registrations, class bookings, payments, equipment, and maintenance records.

The system uses text files to store and manage records, allowing information to be maintained between program executions without requiring a database.

This project demonstrates the application of fundamental Python programming concepts, including functions, conditional statements, loops, lists, input validation, file handling, and error handling.

## 2. Project Objectives

The main objectives of PulseFit Studio are to:

- Simplify fitness class and booking management.
- Maintain member, payment, equipment, and maintenance records.
- Validate user input and help prevent invalid or inconsistent data.
- Manage class capacity and waiting lists.
- Provide role-based access to system functions.
- Generate reports to support studio administration.
- Store records in text files for persistent data management.

## 3. Main Features

### Class Management
- Add, search, update, cancel, and restore fitness classes.
- Validate class details, dates, times, and capacity.
- Check for scheduling conflicts at the same venue.
- Prevent invalid modifications to completed classes.

### Member Management
- Register and maintain member records.
- View member information.
- Validate member details before saving records.

### Booking Management
- Create, view, cancel, and manage class bookings.
- Check class availability and capacity.
- Prevent duplicate bookings for the same member and class.
- Place members on a waiting list when a class reaches capacity.
- Support waiting-list promotion when a place becomes available.

### Payment Management
- Maintain payment records and payment statuses.
- View payment information.
- Support payment-related reporting.

### Equipment Management
- Maintain equipment records and equipment statuses.
- Track equipment availability and maintenance requirements.

### Maintenance Management
- Record equipment maintenance activities.
- Update maintenance records and their statuses.
- Maintain a record of maintenance activities.

### Reporting and Activity Logging
- Generate overall studio reports.
- Summarise booking and payment information.
- Identify popular classes and available class spaces.
- Record relevant system activities for monitoring purposes.

### Login and Access Control
- Authenticate users before providing access to system menus.
- Support role-based access for authorised system users.
- Validate login credentials and account status.
- Limit repeated unsuccessful login attempts.

## 4. User Roles

The system is designed to support the following user roles:

| Role | Main Responsibilities |
|---|---|
| Administrator | Manage classes, view records, generate overall reports, and review activity logs. |
| Booking Officer | Handle member registration and class booking operations. |
| Accountant | Manage and review payment records and related information. |
| Maintenance Personnel | Manage equipment and maintenance records. |

Each role accesses the functions relevant to its responsibilities through the system's menu interface.

## 5. Technologies Used

- Programming Language: Python
- Interface: Command-Line Interface (CLI)
- Data Storage: Text files (`.txt`)
- Development Environment: Visual Studio Code or another Python-compatible editor
- Version Control: Git and GitHub

The project is designed to use Python's built-in functionality without external libraries, object-oriented programming, or a database.

## 6. Project Structure

The project is organised into separate Python modules and a data directory to make the system easier to maintain.

PulseFit_Studio/
│
├── README.md
│
├── python/
│   ├── main.py
│   ├── login.py
│   ├── utils.py
│   ├── admin.py
│   ├── booking_officer.py
│   ├── member.py
│   ├── accountant.py
│   └── maintenance.py
│
└── data/
    ├── users.txt
    ├── classes.txt
    ├── members.txt
    ├── bookings.txt
    ├── payments.txt
    ├── equipment.txt
    ├── maintenance.txt
    └── logs.txt

Note: The structure above represents the intended project organisation. The actual files included in the repository may vary depending on the final implementation.

### Python Modules

- `main.py` – Entry point of the application and main menu navigation.
- `login.py` – Handles user authentication and login validation.
- `utils.py` – Provides shared functions for file handling, record processing, validation, ID generation, and activity logging.
- `admin.py` – Implements administrator functions.
- `booking_officer.py` – Handles member and booking operations.
- `member.py` – Provides member-related functions.
- `accountant.py` – Handles payment-related operations.
- `maintenance.py` – Manages equipment and maintenance operations.

### Data Files

The files in the `data/` directory store the records used by the system. These include user accounts, fitness classes, members, bookings, payments, equipment, maintenance activities, and activity logs.

## 7. System Requirements

To run the project, you need:

- A computer running macOS, Windows, or another operating system that supports Python.
- Python 3 installed.
- A terminal or command-line application.
- The PulseFit Studio project files.

No external Python packages or database server are required by the project design.

## 8. How to Run the Project

Follow these steps to start the application.

### Step 1: Download the Project

Clone the repository using Git:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

Alternatively, download the repository as a ZIP file from GitHub and extract it.

Replace `<YOUR_GITHUB_REPOSITORY_URL>` with the actual URL of your repository.

### Step 2: Open the Project Folder

Open the extracted `PulseFit_Studio` folder in Visual Studio Code or navigate to it using your terminal.

### Step 3: Run the Application

From the main `PulseFit_Studio` directory, execute:

```bash
python3 python/main.py
```

On systems where the Python command is `python`, use:

```bash
python python/main.py
```

### Step 4: Log In

When the application starts, follow the on-screen login prompts and enter the credentials for an authorised account configured in the project.

### Step 5: Navigate the System

After successful authentication, use the available menu options to access the functions assigned to your user role.

Follow the on-screen instructions to enter information, manage records, and return to the relevant menus.

## 9. Data Storage and Management

PulseFit Studio uses text files for persistent data storage. Records are read from and written to the relevant files using shared file-handling functions.

The system uses unique identifiers to distinguish records, while validation rules help maintain data consistency.

The project also includes status values for managing classes, bookings, payments, equipment, and maintenance activities.

Because the system relies on local text files, the data files must remain available in the expected directory for the application to operate correctly.

## 10. Important Notes

- Ensure that the required data files are present before running the application.
- Use authorised login credentials.
- Keep a backup of important data files before making changes.
- Do not upload real passwords, private member information, or other confidential data to a public repository.
- Sample data should be used for demonstrations and testing.
- Actual functionality depends on the features implemented in the final source code.

## 11. Learning Outcomes

This project provides practical experience in:

- Designing a modular Python application.
- Using functions to organise program logic.
- Applying conditional statements and loops.
- Validating user input and handling errors.
- Reading and writing text files.
- Managing records and unique identifiers.
- Implementing booking capacity and waiting-list rules.
- Organising source code using separate modules.
- Using GitHub for source-code storage and version control.

## 12. Project Status

PulseFit Studio is an academic software development project focused on applying fundamental Python programming concepts to a fitness studio management scenario.

The project is intended to demonstrate how a command-line application can organise studio operations through modular program design, input validation, and file-based record management.

## 13. Contributors

EI EI PHYO @itsvanvan
LEE XIN YU @xinnyuu17
DING KAI YAN @kyannnn07
