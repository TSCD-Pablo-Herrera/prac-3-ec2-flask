import os
from flask import Flask, jsonify, request

app = Flask(__name__)

HOST = os.environ.get("APP_HOST", "0.0.0.0")
PORT = int(os.environ.get("APP_PORT", "8080"))
COEF = float(os.environ.get("MODEL_COEF", "2.5"))
INTERCEPT = float(os.environ.get("MODEL_INTERCEPT", "10.0"))
SERVICE_NAME = os.environ.get("SERVICE_NAME", "p3-api")


@app.get("/health")
def health():
    return jsonify(status="ok", service=SERVICE_NAME), 200


@app.get("/predict")
def predict():
    raw = request.args.get("x")
    if raw is None:
        return jsonify(error="Falta el parámetro 'x'"), 400
    try:
        x = float(raw)
    except ValueError:
        return jsonify(error="'x' debe ser numérico"), 400

    y = COEF * x + INTERCEPT
    return jsonify(x=x, prediction=y, model=f"y = {COEF}*x + {INTERCEPT}")


if __name__ == "__main__":
    app.run(host=HOST, port=PORT)
