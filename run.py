from app.app import create_app  # points to app.py inside the app folder
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
