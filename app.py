from flask import Flask, render_template, request, redirect, url_for, session, flash
from web3 import Web3
import json
import hashlib

app = Flask(__name__)
app.secret_key = "super_secret_key"  # Login yaad rakhne ke liye zaroori hai

# 1. Blockchain Connection
w3 = Web3(Web3.HTTPProvider("http://127.0.0.1:7545"))

# Contract Load karna
with open("contract_data.json", "r") as f:
    data = json.load(f)
    contract_address = data["contract_address"]
    contract_abi = data["abi"]

contract = w3.eth.contract(address=contract_address, abi=contract_abi)

# ---------------------------------------------------------
# APNI DETAILS YAHAN DOBARA PASTE KAREIN
# ---------------------------------------------------------
my_address = "0x76bbd416dFF3de865eb73b5Bb22748dF35e22383"
private_key = "0xc5a983732dc7c6cd7d67a31f49591220e08994078a57c1e52094dd8e0c0b4770"
# ---------------------------------------------------------

def calculate_hash(file_bytes):
    sha256_hash = hashlib.sha256()
    sha256_hash.update(file_bytes)
    return sha256_hash.hexdigest()

# --- ROUTE 1: HOME PAGE (Public - For Students & Companies) ---
@app.route("/", methods=["GET", "POST"])
def home():
    message = ""
    status = ""
    if request.method == "POST":
        file = request.files["file"]
        if file:
            file_bytes = file.read()
            file_hash = calculate_hash(file_bytes)
            # Blockchain par check karo
            is_verified = contract.functions.verifyHash(file_hash).call()
            if is_verified:
                message = "✅ VERIFIED: Yeh Document Asli hai aur University dwara approved hai."
                status = "success"
            else:
                message = "❌ FAKE / NOT FOUND: Yeh Document record mein nahi mila."
                status = "danger"
    return render_template("index.html", message=message, status=status)

# --- ROUTE 2: LOGIN PAGE (For University Only) ---
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        
        # Hardcoded Username/Password (Real life mein ye database mein hota hai)
        if username == "admin" and password == "admin123":
            session["user"] = "University Admin"
            return redirect(url_for("dashboard"))
        else:
            flash("Galat Password! Dobara try karein.")
            
    return render_template("login.html")

# --- ROUTE 3: DASHBOARD (Upload Page - Secure) ---
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:  # Agar login nahi kiya to bahar nikalo
        return redirect(url_for("login"))
    
    message = ""
    if request.method == "POST":
        file = request.files["file"]
        if file:
            try:
                file_bytes = file.read()
                file_hash = calculate_hash(file_bytes)
                
                # Blockchain par Upload karo
                nonce = w3.eth.get_transaction_count(my_address)
                txn = contract.functions.addHash(file_hash).build_transaction({
                    "chainId": 1337,
                    "from": my_address,
                    "nonce": nonce
                })
                signed_txn = w3.eth.account.sign_transaction(txn, private_key=private_key)
                w3.eth.send_raw_transaction(signed_txn.raw_transaction)
                
                message = f"Success! Document Registered. Hash: {file_hash}"
            except Exception as e:
                message = f"Error: {str(e)}"
                
    return render_template("dashboard.html", message=message)

# --- ROUTE 4: LOGOUT ---
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)