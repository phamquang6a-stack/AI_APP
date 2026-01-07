from flask import Flask, render_template
from api.assistant import assistant_api
from api.sales import sales_api
from api.owner import owner_api
from app import create_app

app = create_app()
app = Flask(__name__)

# register API
app.register_blueprint(assistant_api, url_prefix="/api/assistant")
app.register_blueprint(sales_api, url_prefix="/api/sales")
app.register_blueprint(owner_api, url_prefix="/api/owner")

@app.route("/")
def home():
    return render_template("assistant.html")

@app.route("/assistant")
def assistant():
    return render_template("assistant.html")

@app.route("/sales")
def sales():
    return render_template("sales.html")

@app.route("/owner")
def owner():
    return render_template("owner.html")

if __name__ == "__main__":
    print("🚀 AI SALES APP ĐANG CHẠY...")
    app.run(host="0.0.0.0", port=5000)
