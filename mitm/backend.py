from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/transfer", methods=["POST"])
def transfer():
    data = request.get_json()
    print("\n" + "="*70)
    print("� BACKEND RECEIVED TRANSFER REQUEST")
    print("="*70)
    print(f"💳 Full Request Data: {data}")
    print(f"📤 Received Payee (RECIPIENT): {data.get('payee')}")
    print(f"💰 Amount: {data.get('amount')}")
    if request.headers.get("X-Intercepted"):
        print("⚠️  REQUEST WAS INTERCEPTED BY PROXY")
    print("="*70 + "\n")

    return jsonify({
        "status": "success",
        "processed_payee": data.get("payee"),
        "amount": data.get("amount")
    })

if __name__ == "__main__":
    app.run(port=8888, debug=True)
