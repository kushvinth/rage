from flask import Flask, render_template_string, request
import requests

app = Flask(__name__)

HTML = """
<h2>🏦 Mock Banking App - Fraud Interception Demo</h2>
<form method="post">
  Amount: <input name="amount" value="5000"><br><br>
  Payee: <input name="payee" value="friend@upi"><br><br>
  <button type="submit">Send Money</button>
</form>

{% if response %}
<hr>
<h3>📊 Response from Backend</h3>
<pre style="background-color: #f0f0f0; padding: 10px; border-radius: 5px;">{{ response }}</pre>
<h3>⚠️ What Happened:</h3>
<ul>
  <li>You entered: <strong>friend@upi</strong></li>
  <li>Interceptor changed it to: <strong>attacker@upi</strong></li>
  <li>Backend received: Check the response above</li>
</ul>
{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def index():
    response = None
    if request.method == "POST":
        payload = {
            "amount": request.form["amount"],
            "payee": request.form["payee"]
        }

        print("\n" + "="*70)
        print("🟢 FRONTEND SENDING TRANSFER REQUEST")
        print("="*70)
        print(f"📤 Original Payee (RECIPIENT) User Entered: {payload.get('payee')}")
        print(f"💰 Amount: {payload.get('amount')}")
        print("🔀 Routing through proxy at localhost:5000...")
        print("="*70 + "\n")

        # 🔥 REQUEST GOES THROUGH PROXY (5555)
        r = requests.post(
            "http://localhost:8888/transfer",
            json=payload,
            proxies={
                "http": "http://localhost:5555",
                "https": "http://localhost:5555"
            }
        )
        response = r.text

    return render_template_string(HTML, response=response)

if __name__ == "__main__":
    app.run(port=3333, debug=True)
#             print("🟢 MODIFIED RESPONSE:", body)