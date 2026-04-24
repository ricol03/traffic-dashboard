# Project Setup Guide (Django + PostgreSQL)

This guide provides the necessary steps to set up the development environment, configure Django, and connect it to a PostgreSQL database instance.

## Prerequisites

Before starting, ensure you have the following tools installed on your system:

1.  **Python 3** - Recommended version 3.9+
2.  **pip** - Python's package installer.
3.  **PostgreSQL** - The PostgreSQL server must be running and accessible.

## Step-by-Step Setup

### Step 1: Create and Activate Virtual Environment

It is crucial to use a virtual environment to isolate your project dependencies.

```bash
# 1. Navigate into the root directory of your project
cd path/to/your/project_root

# 2. Create the virtual environment (named '.venv' here)
python3 -m venv .venv

# 3. Activate the environment
source .venv/bin/activate  # On Linux/macOS
# .\venv\Scripts\activate   # On Windows (PowerShell)
```

### Step 2: Install Dependencies

Install the project's necessary dependencies, located in the requirements.txt file.

```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables (`.env`)

Create a file named `.env` in your project root directory to securely store your database credentials and secret key. Refer to the following example or .env.example for how to create it.

**.env**
```env
# Django Secret Key (Generate this using 'django-admin check --secret-key')
DJANGO_SECRET_KEY='random_key' 

# Database Configuration
DB_NAME=my_project_db         # Name of the database you created in Postgres
DB_USER=postgres              # Your PostgreSQL username
DB_PASSWORD=mypassword        # The password for your DB user
DB_HOST=localhost             # Or the hostname of your database server
DB_PORT=5432                  # Default PostgreSQL port
```

### Step 4: Run Migrations and Start Server

Before running the server, you must tell Django to create the necessary tables in the PostgreSQL database.

1.  **Run Migrations:** These commands applies all model changes and creates the schema in Postgres.
    ```bash
    python manage.py makemigrations
    python manage.py migrate
    ```

2.  **Create Superuser (Admin):** Create an administrator account for your site management.
    ```bash
    python manage.py createsuperuser
    # Follow prompts to set username, email, and password
    ```

3.  **Run the Server:** You are now ready!
    ```bash
    python manage.py runserver
    ```

**Success!** Your Django application should be running at `http://127.0.0.1:8000/`.

## Importing data

Although possible to manually create multiple entries on the database through the endpoints, we can speed up the process with a premade .csv file. To import data from a .csv file, we run the following command:
```bash
python manage.py import_data path/to/your/file.csv
```

The script assumes a specific structure in the file, namely: `ID,Long_start,Lat_start,Long_end,Lat_end,Length,Speed`

## Testing & Quality Assurance

Django projects rely heavily on testing to ensure features work correctly and that refactoring doesn't break existing logic. We use `pytest` for this purpose.

### Running Unit Tests

Since we are using Django, we recommend the specialized library **`pytest-django`**, which handles setting up the database environment (transactions, fixtures) automatically for our tests.

**Execute All Tests:** Run `pytest` from your project root directory to execute all tests found in any module that contains a test function.


### Code Coverage Analysis

To ensure we are testing enough of our codebase, we use `coverage` in conjunction with pytest to measure how much code is exercised by our tests.

1.  **Install Coverage:** If not already installed:
    ```bash
    pip install coverage
    ```
2.  **Run Test Coverage:** This runs the full test suite and generates a detailed report showing which lines of code were executed (and which were missed).
    ```bash
    coverage run -m pytest
    coverage report --show-missing 
    ```
    We can also do the following command to get an HTML version of the results, showing the percentage of features tested:
    ```bash
    coverage html
    ```

## Repository Structure
The repository is organized as follows:

```bash
├── app/                          # Directory containing main solution files
├── traffic_dashboard/            # Directory containing settings and other Django files
├── .env.example                  # Example .env file for reference
├── manage.py                     # Entry point for Django features and commands
├── pytest.ini                    # Configuration file for pytest
├── README.md                     # Repository overview and instructions (this file)
└── requirements.txt              # Package list file for pip

```
