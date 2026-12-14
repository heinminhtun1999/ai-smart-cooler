import datetime
import json
import time

from flask import Flask, render_template, request
import requests
import uuid
import hmac
import hashlib

import traceback

app = Flask(__name__, instance_relative_config=True)

app.config.from_mapping(
    SQLALCHEMY_DATABASE_URI='sqlite:///db.sqlite',
    TCN_URL='http://ysopenapi-tmp.ourvend.com',
    DEVICE_NO = 'FSF2607200001',
    ACCESS_KEY = 'ak_879523445645382',
    APP_SECRET = 'UtQ/VWuwkNVCCduVw5VCVrD8hceIVLm1RKM/FGXsx5E='
)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/unlock-door', methods=['POST'])
def unlock_door():

    endpoint = '/open/device/remote/unlock'

    door_no = request.form.get('door_no')

    order_no = f"{datetime.datetime.now()}-{str(uuid.uuid4().hex)}"

    body = {
        'OutOrderNo': order_no,
        'DeviceNo': app.config['DEVICE_NO'],
        'DoorNo': int(door_no)
    }

    url = app.config['TCN_URL'] + endpoint

    headers = {
        'X-Platform-Code': 'v8',
        'accessKey': app.config['ACCESS_KEY'],
        'timestamp': str(int(time.time() * 1000)),
        'requestId': uuid.uuid4().hex,
    }

    headers['sign'] = generate_signature(body, headers, endpoint)
    print(body)
    try:
        res = requests.post(url, json=body, headers=headers)
    except Exception as e:
        print(e)
        traceback.print_exc()
        return str(e)

    print(res.json(), res.status_code)

    return res.json()


@app.route('/devices')
def get_devices():
    endpoint = '/open/device/page'
    url = app.config['TCN_URL'] + endpoint

    body = {
        'Page': 1,
        'PageSize': 100
    }

    headers = {
        'X-Platform-Code': 'v8',
        'accessKey': app.config['ACCESS_KEY'],
        'timestamp': str(int(time.time() * 1000)),
        'requestId': uuid.uuid4().hex,
    }

    sign = generate_signature(body, headers, endpoint)

    headers['sign'] = sign

    print(headers, body)

    try:

        res = requests.post(url, json=body, headers=headers)

    except Exception as e:
        print(e)
        traceback.print_exc()
        return str(e)

    print(res.json(), res.status_code)

    return res.json()


def generate_signature(body, headers, endpoint):
    params = {
        **body,
        "X-Platform-Code": headers["X-Platform-Code"].lower(),
        "accessKey": headers["accessKey"],
        "timestamp": headers["timestamp"],
        "requestId": headers["requestId"],
        "method": "POST",
        "path": endpoint
    }

    # Sort parameter names in ascending ASCII order.
    signing_text = ""

    for key, value in sorted(params.items()):
        if key == "sign" or key == "" or value is None or value == "":
            continue

        signing_text += f"{key}{value}"

    digest = hmac.new(
        app.config["APP_SECRET"].encode("utf-8"),
        signing_text.encode("utf-8"),
        hashlib.sha256
    ).hexdigest().upper()

    return digest

@app.route('/callback', methods=['POST'])
def callback():

    body = request.json

    print(body)

    return 'Received'

if __name__ == '__main__':
    app.run(debug=True, port=80, host='0.0.0.0')
