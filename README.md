# Inpatient Management System

A web-based application for managing hospital inpatients, built using Python 3.8 and standard packages only.

## Features

- **Patient Management**: Add, edit, and discharge patients
- **Progress Tracking**: Visual progress bars showing days since admission and surgery
- **Doctor Organization**: Patients are grouped by their assigned doctors
- **Modern UI**: Clean, responsive design with smooth animations
- **Real-time Updates**: Changes are reflected immediately in the interface
- **Authentication**: Secure login system with session management
- **Print Reports**: Generate printable patient reports by doctor

## Requirements

- Python 3.8 or higher
- No external dependencies required (uses only standard library)

## How to Run

1. **Start the server**:
   ```bash
   python server.py
   ```

2. **Open your browser** and go to:
   ```
   http://localhost:8504
   ```

3. **Login** with the default credentials:
   - Username: `2466`
   - Password: `886`

4. **Stop the server** by pressing `Ctrl+C` in the terminal

## Usage

### Adding Patients
1. Click the "+ Add Patient" button
2. Fill in the patient information:
   - Name
   - Age
   - Diagnosis
   - Bed Number
   - Admission Date
   - Surgery Dates (optional, up to 3 surgeries)
   - Doctor
   - Notes (optional)
   - Allergies (optional)
3. Click "Save Patient"

### Viewing Progress
- Patients are automatically grouped by doctor
- Each patient shows:
  - Days since admission
  - Days since last surgery
  - Visual markers for allergies and surgery status
  - Progress information

### Editing Patients
1. Click "Edit" button on any patient row
2. Modify the information as needed
3. Click "Save Patient"

### Discharging Patients
1. Click "Discharge" button on any patient row
2. Confirm the discharge action
3. Patient will be removed from active list

### Printing Reports
1. Click "Print" button
2. Select a specific doctor or "All Doctors"
3. Click "Print Report" to open a printable version

## Data Storage

The application uses SQLite database (`patients.db`) to store patient information. The database is automatically created when you first run the application.

## Technical Details

- **Backend**: Python `http.server` with custom request handler
- **Frontend**: HTML5, CSS3, and vanilla JavaScript
- **Database**: SQLite with automatic schema creation
- **API**: RESTful endpoints for CRUD operations
- **UI**: Modern, responsive design with CSS Grid and Flexbox
- **Authentication**: Session-based authentication with secure cookies

## File Structure

```
inpatientManagement/
├── server.py          # Main entry point - starts the web server
├── database.py        # Database operations and PatientManager class
├── auth.py           # Authentication and session management
├── handlers.py       # HTTP request handler and HTML generation
├── patients.db       # SQLite database (created automatically)
└── README.md         # This file
```

## API Endpoints

- `GET /` - Main application page
- `GET /login` - Login page
- `POST /login` - Authenticate user
- `GET /logout` - Logout user
- `GET /api/patients` - Get all active patients
- `GET /api/patients/{id}` - Get specific patient
- `POST /api/patients` - Add new patient
- `PUT /api/patients/{id}` - Update patient
- `POST /api/patients/{id}/discharge` - Discharge patient
- `GET /api/doctors` - Get list of doctors
- `GET /print` - Generate printable patient report

## Module Architecture

### `server.py`
- Entry point for the application
- Initializes database and starts HTTP server
- Minimal code focused on server startup

### `database.py`
- Database initialization and schema management
- `PatientManager` class for all database operations
- Handles CRUD operations for patients

### `auth.py`
- Session management and authentication
- Password hashing and session ID generation
- Authentication middleware functions

### `handlers.py`
- HTTP request handling (`InpatientHandler` class)
- HTML page generation (login, main, print pages)
- API endpoint implementations
- Form processing and data validation

## Browser Compatibility

The application works in all modern browsers that support:
- ES6 JavaScript features
- CSS Grid and Flexbox
- Fetch API
- HTML5 form elements

## Security Features

- Session-based authentication
- Secure password handling
- HTTP-only cookies for session management
- Input validation and sanitization
- SQL injection prevention through parameterized queries

## Performance Features

- Efficient database queries with proper indexing
- Minimal JavaScript for fast page loads
- Responsive design for mobile devices
- Optimized CSS with modern layout techniques

## Development

The codebase is designed for easy maintenance and extension:

- **Modular structure** - Each component is in its own file
- **Separation of concerns** - Database, auth, and UI logic are separate
- **Extensible design** - Easy to add new features or modify existing ones
- **Clean code** - Well-documented and organized

## Troubleshooting

### Common Issues

1. **Blank page after login**: Check browser console for JavaScript errors
2. **Database errors**: Ensure write permissions in the project directory
3. **Port conflicts**: Change the port in `server.py` if 8504 is in use

### Debug Mode

To see detailed error messages, check the terminal where the server is running for any Python exceptions or error logs.

## License

This project is created for educational and practical use. Feel free to modify and extend as needed. 