HistoryTrackerApp - Flask example

How to run:
1. Create virtualenv
   python -m venv venv
   venv\Scripts\activate   (Windows) or source venv/bin/activate (mac/linux)
2. Install requirements:
   pip install flask werkzeug
3. Run:
   python app.py
4. Open http://127.0.0.1:5000/

Uploaded profile photos are saved in static/uploads/
Database (database.db) will be created automatically.
Change secret_key and disable debug in production.
