from flask import Flask, render_template, request, redirect, session, send_file
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os, cv2, uuid

app = Flask(__name__)
app.secret_key = "secret123"

# ================= DATABASE =================
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True)
    password = db.Column(db.String(200))

with app.app_context():
    db.create_all()

# ================= FILE STORAGE =================
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def is_logged_in():
    return 'user' in session

# ================= AUTH =================

@app.route('/')
def login_page():
    return render_template("login.html")

@app.route('/register_page')
def register_page():
    return render_template("register.html")

@app.route('/register', methods=['POST'])
def register():
    u = request.form['username']
    p = request.form['password']

    if not u or not p:
        return render_template("register.html", error="Fill all fields")

    if User.query.filter_by(username=u).first():
        return render_template("register.html", error="User already exists")

    hashed = generate_password_hash(p)
    db.session.add(User(username=u, password=hashed))
    db.session.commit()

    return redirect('/')

@app.route('/login', methods=['POST'])
def login():
    u = request.form['username']
    p = request.form['password']

    user = User.query.filter_by(username=u).first()

    if user and check_password_hash(user.password, p):
        session['user'] = u
        return redirect('/home')

    return render_template("login.html", error="Invalid Credentials")

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

# ================= PAGES =================

@app.route('/home')
def home():
    if not is_logged_in():
        return redirect('/')
    return render_template("index.html")

@app.route('/encode_page')
def encode_page():
    if not is_logged_in():
        return redirect('/')
    return render_template("encode.html")

@app.route('/decode_page')
def decode_page():
    if not is_logged_in():
        return redirect('/')
    return render_template("decode.html")

# ================= STEGANOGRAPHY =================

def encode_image(path, msg, pwd):
    img = cv2.imread(path)

    if img is None:
        return None

    if len(msg) > 1000:
        return None

    data = pwd + "::" + msg + "#####"
    binary = ''.join(format(ord(i), '08b') for i in data)

    idx = 0
    for row in img:
        for pixel in row:
            for i in range(3):
                if idx < len(binary):
                    pixel[i] = int(format(pixel[i], '08b')[:-1] + binary[idx], 2)
                    idx += 1

    filename = str(uuid.uuid4()) + ".png"
    out = os.path.join(UPLOAD_FOLDER, filename)

    cv2.imwrite(out, img)
    return out

def decode_image(path):
    img = cv2.imread(path)

    if img is None:
        return "", "Invalid Image"

    binary = ""

    for row in img:
        for pixel in row:
            for i in range(3):
                binary += format(pixel[i], '08b')[-1]

    chars = [binary[i:i+8] for i in range(0, len(binary), 8)]
    text = ""

    for c in chars:
        text += chr(int(c, 2))
        if text.endswith("#####"):
            break

    text = text[:-5]

    try:
        pwd, msg = text.split("::")
    except:
        return "", "Error decoding"

    return pwd, msg

# ================= ACTIONS =================

@app.route('/encode', methods=['POST'])
def encode():
    if not is_logged_in():
        return redirect('/')

    img = request.files.get('image')
    msg = request.form.get('message')
    pwd = request.form.get('password')

    if not img or img.filename == "":
        return render_template("encode.html", error="No image selected")

    if not msg or not pwd:
        return render_template("encode.html", error="Fill all fields")

    filename = str(uuid.uuid4()) + ".png"
    path = os.path.join(UPLOAD_FOLDER, filename)
    img.save(path)

    out = encode_image(path, msg, pwd)

    if not out:
        return render_template("encode.html", error="Encoding failed")

    return send_file(out, as_attachment=True)

@app.route('/decode', methods=['POST'])
def decode():
    if not is_logged_in():
        return redirect('/')

    img = request.files.get('image')
    pwd = request.form.get('password')

    # VALIDATIONS
    if not img or img.filename == "":
        return render_template("decode.html", error="No image selected")

    if not pwd:
        return render_template("decode.html", error="Enter password")

    filename = str(uuid.uuid4()) + ".png"
    path = os.path.join(UPLOAD_FOLDER, filename)
    img.save(path)

    stored_pwd, msg = decode_image(path)

    if stored_pwd == "":
        return render_template("decode.html", error="Invalid or corrupted image")

    if pwd != stored_pwd:
        return render_template("decode.html", error="Wrong Password")

    return render_template("result.html", message=msg)

# ================= RUN =================

if __name__ == "__main__":
    app.run(debug=True)