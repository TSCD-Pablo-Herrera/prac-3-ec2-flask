from flask import Flask, jsonify, request

app = Flask(__name__)

COEF, INTERCEPT = 2.5, 10.0

@app.get("/")
def index():
    return "Hello World!"

@app.get("/health")
def health():
    return jsonify(status="ok"), 200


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
    app.run(host="0.0.0.0", port=5000)
