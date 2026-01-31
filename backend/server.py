from flask import Flask, jsonify
from flask_cors import CORS
from routes import api
from auth_routes import auth
import time

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Register API blueprints
app.register_blueprint(auth, url_prefix='/api/auth')
app.register_blueprint(api, url_prefix='/api')

@app.route("/")
def hello_world():
    return jsonify({
        "message": "MoodStudy API",
        "version": "1.0.0",
        "endpoints": {
            "mood": "/api/mood/detect",
            "tasks": "/api/tasks",
            "schedule": "/api/tasks/schedule",
            "procrastination": "/api/predict/procrastination"
        }
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
