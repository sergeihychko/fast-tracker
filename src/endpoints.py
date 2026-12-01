from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import database_driver
from configparser import ConfigParser
import requests
import logging
import functools
from typing import Callable, Any

app = Flask(__name__)
CORS(app)

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s"
)
logger = logging.getLogger("endpoints")

# Define the database file path
db_path = "../data/fast-tracker.db"
# Check if the file exists before attempting to delete
# TODO remove after initial testing
if os.path.exists(db_path):
    os.remove(db_path)
    print(f"Database '{db_path}' has been deleted.")
else:
    print(f"Database '{db_path}' does not exist.")
database_driver.init()
database_driver.create_user()
database_driver.create_test_days()


# Common error handling decorator for view functions
def safe_api_call(fn: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            logger.debug("Calling endpoint: %s", fn.__name__)
            return fn(*args, **kwargs)
        except requests.exceptions.RequestException as e:
            logger.exception("HTTP request error in %s", fn.__name__)
            return jsonify({'error': str(e)}), 502
        except ValueError as e:
            logger.exception("Invalid input in %s", fn.__name__)
            return jsonify({'error': str(e)}), 400
        except Exception as e:
            logger.exception("Unexpected error in %s", fn.__name__)
            return jsonify({'error': 'internal server error'}), 500
    return wrapper


# Request logging (optional)
@app.before_request
def log_request_info():
    logger.info("Incoming request: %s %s from %s", request.method, request.path, request.remote_addr)

#Routes
@app.route('/ft/login/', methods=['POST'])
@safe_api_call
def post_ft_login():
    username = request.args.get('username')
    password = request.args.get('password')
    if not username or not password:
        raise ValueError("Both 'username' and 'password' query parameters are required")
    user_id = database_driver.check_login(username, password)
    print(f"User ID: {user_id}")
    return jsonify(user_id), 200

@app.route('/ft/test/', methods=['GET'])
@safe_api_call
def get_ft_test():
    test_string = "this is the fitness tracker test response"
    print(f"Test GET call: {test_string}")
    return jsonify(test_string), 200

if __name__ == '__main__':
    app.run(debug=True)