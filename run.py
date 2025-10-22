# run.py
# This is the main entry point to start the server.

from app import create_app

# Create the Flask app instance using our factory function
app = create_app()

# This block ensures the code only runs when you execute `python run.py`
if __name__ == '__main__':
    # The app is started here.
    # Database creation/updates are now handled by the 'flask db upgrade' command.
    app.run(debug=True, host='0.0.0.0', port=5000)