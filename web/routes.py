from flask import render_template, request, jsonify
from logic.customer_state import (
    get_all_customers,
    set_customer_mode,
    get_messages
)

def register_dashboard(app):

    @app.route("/dashboard")
    def dashboard():
        customers = get_all_customers()
        return render_template("dashboard.html", customers=customers)

    @app.route("/api/messages/<user_id>")
    def api_messages(user_id):
        return jsonify(get_messages(user_id))

    @app.route("/api/mode", methods=["POST"])
    def api_mode():
        data = request.json
        set_customer_mode(data["user_id"], data["mode"])
        return {"ok": True}
