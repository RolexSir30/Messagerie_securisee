import os
import mysql.connector
import requests
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from dotenv import load_dotenv
from cryptography.fernet import Fernet
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.asymmetric.padding import MGF1, OAEP
from flask import Flask, render_template, request, session, redirect, url_for, abort
from flask_bcrypt import Bcrypt
from werkzeug.utils import secure_filename
import smtplib
from email.mime.text import MIMEText
from random import randint
import pytz
from datetime import datetime, timedelta
import mysql.connector
from flask import Flask, request, jsonify, flash
import re
from mysql.connector.errors import IntegrityError

load_dotenv()
app = Flask(__name__)
app.secret_key = os.urandom(24)
bcrypt = Bcrypt(app)
mydb = mysql.connector.connect(
    host=os.environ.get("DB_HOST"),
    user=os.environ.get("DB_USER"),
    password=os.environ.get("DB_PASS"),
    database="webapp"
    #host="localhost",
    #user="root",
    #password="JEEeshop2023",
    #database="webapp"
)

UPLOAD_FOLDER = 'static/profile_pictures'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

SITE_KEY = os.environ.get("SITE_KEY")
SECRET_KEY = os.environ.get("SECRET_KEY")
VERIFY_URL = 'https://www.google.com/recaptcha/api/siteverify'


def generate_rsa_key_pair():
    # Charge notre clé fernet
    fernet_key = load_fernet_key()
    fernet = Fernet(fernet_key)

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )

    # Serialise la clé privée sans l'encryption
    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )

    # Crypte la clé privé avec la clé fernet
    encrypted_private_key_pem = fernet.encrypt(private_key_pem)

    public_key = private_key.public_key()
    public_key_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )

    # On retourne la clé privée cryptée et la clé public sans encryption
    return encrypted_private_key_pem, public_key_pem

def decrypt_private_key(encrypted_private_key_pem):
    fernet_key = load_fernet_key()
    fernet = Fernet(fernet_key)
    decrypted_private_key_pem = fernet.decrypt(encrypted_private_key_pem)
    return decrypted_private_key_pem

def load_fernet_key():
    key = os.environ.get("FERNET_KEY")
    if not key:
        raise ValueError("Missing FERNET_KEY environment variable")
    return key.encode()

def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def bonjour():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if 'logged_in' in session:
        return redirect(url_for('home'))

    if request.method == "GET":
        return render_template("register.html")

    data = request.form
    cursor = mydb.cursor(buffered=True)

    # Vérification préalable de l'unicité de l'username, email et phone est retirée ici
    # pour démonstration de la gestion d'erreur de clé unique ci-dessous

    strong_regex = re.compile("^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9])(?=.*[!@#$%^&*])(?=.{8,})")
    if not strong_regex.match(data["password"]):
        flash(
            'Le mot de passe doit contenir au moins 8 caractères, incluant un chiffre, une lettre majuscule, une lettre minuscule et un caractère spécial.',
            'error')
        return render_template("register.html")

    hashed_password = bcrypt.generate_password_hash(data["password"]).decode('utf-8')
    private_key_pem, public_key_pem = generate_rsa_key_pair()  # Assurez-vous d'avoir cette fonction définie ailleurs

    try:
        cursor.execute(
            "INSERT INTO user(name, password, mail, phone, private_key, public_key) VALUES (%s, %s, %s, %s, %s, %s);",
            (data["username"], hashed_password, data["email"], data["phone"], private_key_pem, public_key_pem))
        mydb.commit()
        log_action(data["username"], "Account Creation", "", "")
    except IntegrityError as e:
        flash('This username, email, or phone number is already taken. Please choose another one.', 'error')
        return render_template("register.html")

    return redirect(url_for('login'))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html", site_key=SITE_KEY)
    secret_response = request.form['g-recaptcha-response']
    verify_response = requests.post(url=f'{VERIFY_URL}?secret={SECRET_KEY}&response={secret_response}').json()
    if verify_response['success'] == False or verify_response['score'] < 0.5:
        abort(401)
    data = request.form
    username = data['username']
    password = data['password']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT iduser, password, private_key, mail, last_verification_time FROM user WHERE name = %s",
                   (username,))
    user_data = cursor.fetchone()
    if user_data:
        real_password_hash = user_data['password']
        private_key_pem = user_data['private_key']
        user_email = user_data['mail']
        user_id = user_data['iduser']  # Récupérer l'ID de l'utilisateur depuis la base de données
        last_verification_time = user_data['last_verification_time']  # Récupérer le dernier temps de vérification

        # Vérifier si la dernière vérification a eu lieu il y a plus d'une heure
        if last_verification_time is None or datetime.now(pytz.utc) - last_verification_time.astimezone(pytz.utc) > timedelta(hours=2):
            if bcrypt.check_password_hash(real_password_hash, password):
                session['logged_in'] = True
                session['username'] = username
                session['private_key'] = private_key_pem
                session['user_id'] = user_id  # Définir la clé 'user_id' dans la session
                cursor2 = mydb.cursor(dictionary=True)
                cursor2.execute(
                    "SELECT profile_picture FROM user WHERE name = %s",(username,))
                pp = cursor2.fetchone()
                session['profile_picture'] = pp['profile_picture']
                # Générer et envoyer le code de vérification par e-mail
                verification_code = str(randint(100000, 999999))
                send_verification_email(user_email, verification_code)
                # Stocker le code de vérification dans la session
                session['verification_code'] = verification_code
                return render_template("verify_email.html")
            else:
                flash('Username or Password invalid', 'error')
                return redirect(url_for('login'))
        else:
            if bcrypt.check_password_hash(real_password_hash, password):
                # Si la dernière vérification a eu lieu il y a moins d'une heure, passer directement à l'inbox
                session['logged_in'] = True
                session['username'] = username
                session['private_key'] = private_key_pem
                session['user_id'] = user_id  # Définir la clé 'user_id' dans la session
                cursor3 = mydb.cursor(dictionary=True)
                cursor3.execute(
                    "SELECT profile_picture FROM user WHERE name = %s", (username,))
                pp = cursor3.fetchone()
                session['profile_picture'] = pp['profile_picture']
                log_action(username,"Connection", "","Approved Connection",)
                return redirect(url_for('inbox'))
            else:
                flash('Username or Password invalid', 'error')
                return redirect(url_for('login'))

    else:
        flash('Username or Password invalid', 'error')
        return redirect(url_for('login'))

def send_verification_email(recipient_email, verification_code):
    sender_email = 'oneoclockqimj@outlook.fr'
    smtp_server = 'smtp.office365.com'
    smtp_port = 587
    smtp_username = 'oneoclockqimj@outlook.fr'
    smtp_password = os.environ.get("SMTP_PASSWORD")

    msg = MIMEText(f"Verification code : {verification_code}")
    msg['Subject'] = 'Code de vérification'
    msg['From'] = sender_email
    msg['To'] = recipient_email

    try:
        with smtplib.SMTP(smtp_server, smtp_port) as server:
            server.starttls()
            server.login(smtp_username, smtp_password)
            server.sendmail(sender_email, recipient_email, msg.as_string())
    except Exception as e:
        print("Error sending verification email:", e)


@app.route("/verify_email", methods=["POST"])
def verify_email():
    entered_code = request.form['verification_code']
    if 'verification_code' in session:
        stored_code = session['verification_code']
        if entered_code == stored_code:
            session['logged_in'] = True
            del session['verification_code']  # Supprimer le code de vérification de la session
            username=session['username']
            cursor=mydb.cursor(dictionary=True)
            cursor.execute("UPDATE user SET last_verification_time = (NOW()) WHERE name = %s",
                           (username,))
            mydb.commit()
            log_action(username, "Connection","","Approved Connection")
            return redirect(url_for('inbox'))
    return render_template("verify_email.html", error="Code de vérification incorrect. Veuillez réessayer.")


def load_public_key(public_key_pem):
    if public_key_pem is None:
        return None
    return serialization.load_pem_public_key(public_key_pem.encode('utf-8'), backend=default_backend())

def encrypt_message_with_public_key(message, public_key):
    encrypted_message = public_key.encrypt(
        message.encode(),
        OAEP(
            mgf=MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return encrypted_message


def decrypt_message_with_private_key(encrypted_message_hex, key):
    encrypted_message = bytes.fromhex(encrypted_message_hex)
    try:
        decrypted_message = key.decrypt(
            encrypted_message,
            OAEP(
                mgf=MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return decrypted_message.decode()
    except Exception as e:
        print("Decryption error:", e)
        return None

# Génération de la signature
def sign_message(message, encrypted_private_key_pem):
    fernet_key = load_fernet_key()
    fernet = Fernet(fernet_key)
    decrypted_private_key_pem = fernet.decrypt(encrypted_private_key_pem)

    # Ensuite, charger la clé privée déchiffrée en tant qu'objet de clé privée
    private_key = serialization.load_pem_private_key(
        decrypted_private_key_pem,
        password=None,  # On pourrait ajouter un MDP pour la clé pv après
        backend=default_backend()
    )
    message = message.encode()
    signature = private_key.sign(
        message,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    return signature

# Vérification de la signature
def verify_signature(message, signature, public_key):
    pbkey_object = load_pem_public_key(public_key.encode(), backend=default_backend())
    #message = message.encode()
    try:
        pbkey_object.verify(
            signature,
            message.encode(),
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        return True
    except Exception as e:
        return False

@app.route("/send_message", methods=["GET", "POST"])
def send_message():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        data = request.form
        source = session['user_id']  # Accéder à l'ID de l'utilisateur dans la session
        username = session['username']
        destination_name = data['destination']
        topic = data['object']
        message = data['message']
        # CREATION DE LA SIGNATURE
        cursorpvkeysource = mydb.cursor(dictionary=True)
        cursorpvkeysource.execute("SELECT private_key FROM user WHERE name = %s", (username,))
        private_encrypted_key = cursorpvkeysource.fetchone()
        signature = sign_message(message, private_encrypted_key['private_key'])
        # FIN SIGNATURE
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("SELECT iduser, public_key FROM user WHERE name = %s", (destination_name,))
        destination_row = cursor.fetchone()
        if destination_row:
            destination_id = destination_row['iduser']
            destination_public_key_pem = destination_row['public_key']

            # Vérifier si la clé publique du destinataire est valide
            if destination_public_key_pem is None:
                error_message = f"La clé publique du destinataire '{destination_name}' est manquante."
                return render_template('send_message.html', error=error_message)

            # LOGS pour la table de copie
            destination_public_key = load_public_key(destination_public_key_pem)
            cursorSourcePBKEY = mydb.cursor(dictionary=True)
            cursorSourcePBKEY.execute("SELECT public_key FROM user WHERE name = %s", (session['username'],))
            source_public_key = cursorSourcePBKEY.fetchone()['public_key']
            source_PK = load_public_key(source_public_key)
            # Chiffrer le message avec la clé publique du destinataire
            encrypted_message = encrypt_message_with_public_key(message, destination_public_key)
            encrypted_logs = encrypt_message_with_public_key(message, source_PK)
            # Convertir le message chiffré en une chaîne hexadécimale
            encrypted_message_hex = encrypted_message.hex()
            encrypted_logs = encrypted_logs.hex()
            cursorLogs = mydb.cursor(dictionary=True)
            # Ajout dans la table de base
            cursor.execute(
                "INSERT INTO messages (source, source_name, destination, destination_name, date, object, message, signature) VALUES (%s, %s, %s, %s, (NOW()), %s, %s, %s)",
                (source, username, destination_id, destination_name, topic, encrypted_message_hex, signature))
            mydb.commit()
            message_id = cursor.lastrowid
            log_action(username, "Sent Message", message_id, destination_name)
            cursorLogs.execute(
                "INSERT INTO messages_logs (idmessages,source, source_name, destination, destination_name, date, object, message, signature) VALUES (%s,%s, %s, %s, %s, NOW(), %s, %s, %s)",
                (message_id, source, username, destination_id, destination_name, topic, encrypted_logs, signature))
            mydb.commit()
            return redirect(url_for('inbox'))

        else:
            error_message = f"User '{destination_name}' not found."
            return render_template('send_message.html', error=error_message)

    # Si la méthode n'est pas POST, afficher simplement le formulaire de nouveau message
    return render_template('send_message.html')


@app.route("/inbox", methods=["GET"])
def inbox():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    id_user = session.get('user_id')  # Récupérer l'ID de l'utilisateur depuis la session
    if id_user is None:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE destination = %s ORDER BY date DESC", (id_user,))
    messages = cursor.fetchall()

    return render_template('inbox.html', messages=messages)


@app.route("/message_details", methods=["POST"])
def message_details():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    message_id = request.form.get('message_id')
    if not message_id:
        return render_template('error.html', error='Message ID is missing')
    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE idmessages = %s", (message_id,))
    message = cursor.fetchone()
    if message:
        source_name = message['source_name']
        destination_name = message['destination_name']
        if destination_name == username:
            # Récupére la clé privée du destinataire
            cursor.execute("SELECT private_key FROM user WHERE name = %s", (destination_name,))
            # On récupère la clé privé chiffrée de la bdd
            encrypted_recipient_private_key_pem = cursor.fetchone()['private_key']
            # On décrypte la clé privé à l'aide de la fonction decrypt_private_key
            decrypted_private_key_pem = decrypt_private_key(encrypted_recipient_private_key_pem.encode('utf-8'))
            # On charge la clé privée décryptée pour l'utiliser
            private_key = serialization.load_pem_private_key(
                decrypted_private_key_pem,
                password=None,
                backend=default_backend()
            )
            decrypted_message = decrypt_message_with_private_key(message['message'], private_key)
            if decrypted_message:
                message['message'] = decrypted_message
                #Verification de la signature (Peut etre faisaible dans une nouvelle fonction ?)
                cursorSIGN = mydb.cursor(dictionary=True)
                cursorSIGN.execute("SELECT signature FROM messages WHERE idmessages = %s", (message_id,))
                signature = cursorSIGN.fetchone()['signature']
                # test
                cursorPBKEY = mydb.cursor(dictionary=True)
                cursorPBKEY.execute("SELECT public_key FROM user WHERE name = %s", (source_name,))
                pbkey = cursorPBKEY.fetchone()['public_key']
                if verify_signature(decrypted_message, signature, pbkey):
                    return render_template('message_details.html', message=message)
                else:
                    log_action(username,"Wrong signature",message_id,"Message altéré")
                    return render_template('danger.html')
            else:
                return render_template('error.html', error='Failed to decrypt message')
            #### CAS OU CE N'EST PAS LE DESTINATAIRE QUI REGARDE LE MESSAGE
        elif source_name == username:
            # C BIEN
            cursor.execute("SELECT private_key FROM user WHERE name = %s", (source_name,))
            # On récupère la clé privé crypté de la bdd
            encrypted_recipient_private_key_pem = cursor.fetchone()['private_key']
            # On décrypte la clé privé à l'aide de la fonction decrypt_private_key
            decrypted_private_key_pem = decrypt_private_key(encrypted_recipient_private_key_pem.encode('utf-8'))
            # On charge la clé privée décryptée pour l'utiliser
            private_key = serialization.load_pem_private_key(
                decrypted_private_key_pem,
                password=None,
                backend=default_backend()
            )
            cursorCopyMsg = mydb.cursor(dictionary=True)
            cursorCopyMsg.execute("SELECT message from messages_logs WHERE idmessages = %s", (message_id,))
            copy_msg = cursorCopyMsg.fetchone()['message']
            decrypted_message = decrypt_message_with_private_key(copy_msg, private_key)
            if decrypted_message:
                message['message'] = decrypted_message
                # Verification de la signature (Peut etre faisaible dans une nouvelle fonction ?)
                cursorSIGN = mydb.cursor(dictionary=True)
                cursorSIGN.execute("SELECT signature FROM messages WHERE idmessages = %s", (message_id,))
                signature = cursorSIGN.fetchone()['signature']
                cursorPBKEY = mydb.cursor(dictionary=True)
                cursorPBKEY.execute("SELECT public_key FROM user WHERE name = %s", (source_name,))
                pbkey = cursorPBKEY.fetchone()['public_key']
                if verify_signature(decrypted_message, signature, pbkey):
                    return render_template('message_details.html', message=message)
                else:
                    log_action(username, "Wrong signature", message_id, "Message altéré")
                    return render_template('danger.html')
            else:
                return render_template('error.html', error='Failed to decrypt message')
            return render_template('')

    else:
        return render_template('unauthorized.html')


@app.route("/sent_messages", methods=["GET", "POST"])
def sent_messages():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages_logs WHERE source_name = %s ORDER BY date DESC", (username,))
    sent_messages = cursor.fetchall()
    return render_template('sent_messages.html', sent_messages=sent_messages)

@app.route('/home')
def home():
    if 'logged_in' in session:
        username = session['username']
        return render_template('index.html', username=username)
    else:
        return redirect(url_for('login'))


@app.route('/logout', methods=["GET", "POST"])
def logout():
    log_action(session['username'],"Disconnection","","User Disconnected")
    session.pop('logged_in', None)
    session.pop('username', None)
    session.pop('private_key', None)
    session.pop('user_id', None)
    return redirect(url_for('login'))


@app.route("/filter_messages/<username>")
def filter_messages(username):
    if 'username' not in session:
        return redirect(url_for('login'))
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE source_name = %s AND destination_name = %s ORDER BY date DESC", (username, session['username']))
    filtered_messages = cursor.fetchall()

    return render_template('inbox.html', messages=filtered_messages)


@app.route("/filter_messages2/<username>")
def filter_messages2(username):
    if 'username' not in session:
        return redirect(url_for('login'))
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages_logs WHERE destination_name = %s and source_name = %s ORDER BY date DESC", (username, session['username']))
    filtered_messages2 = cursor.fetchall()
    return render_template('sent_messages.html', sent_messages=filtered_messages2)


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    if request.method == "POST":
        data = request.form
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("UPDATE user SET name=%s, mail=%s, phone=%s WHERE name=%s",
                       (data["username"], data["email"], data["phone"], session['username']))
        mydb.commit()
        cursor.close()
        session['username'] = data["username"]
        return redirect(url_for('profile'))
    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM user WHERE name = %s", (username,))
    user_info = cursor.fetchone()
    cursor.close()

    return render_template("profile.html", user=user_info)


@app.route("/edit_profile", methods=["GET", "POST"])
def edit_profile():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)

    if request.method == "POST":
        data = request.form

        if 'profile_picture' in request.files:
            file = request.files['profile_picture']

            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

                cursor.execute("UPDATE user SET name=%s, mail=%s, phone=%s, profile_picture=%s WHERE name=%s",
                               (data["username"], data["email"], data["phone"], filename, username))
        else:

            cursor.execute("UPDATE user SET name=%s, mail=%s, phone=%s WHERE name=%s",
                           (data["username"], data["email"], data["phone"], username))

        if data["new_password"]:
            hashed_password = bcrypt.generate_password_hash(data["new_password"]).decode('utf-8')
            cursor.execute("UPDATE user SET password=%s WHERE name=%s",
                           (hashed_password, username))

        if 'new_private_key' in data:
            private_key_pem, _ = generate_rsa_key_pair()
            cursor.execute("UPDATE user SET private_key=%s WHERE name=%s",
                           (private_key_pem, username))

        mydb.commit()
        session['username'] = data["username"]
        cursor3 = mydb.cursor(dictionary=True)
        cursor3.execute(
            "SELECT profile_picture FROM user WHERE name = %s", (username,))
        pp = cursor3.fetchone()
        session['profile_picture'] = pp['profile_picture']
        cursor.close()
        return redirect(url_for('profile'))

    cursor.execute("SELECT * FROM user WHERE name = %s", (username,))
    user_info = cursor.fetchone()
    cursor.close()
    log_action(username,"Profile Edited","","")
    return render_template("edit_profile.html", user=user_info)


from flask import request
from datetime import datetime
import mysql.connector


def log_action(user, action, action_id, details):
    cursor = mydb.cursor()
    # Préparation de la requête SQL selon la structure de votre table
    query = """INSERT INTO logs (user, action, id, details, date) 
               VALUES (%s, %s, %s, %s, %s)"""
    current_datetime = datetime.now().strftime('%Y-%m-%d %H:%M:%S')  # Format de la date et de l'heure conforme au type DATETIME SQL
    # Exécution de la requête
    cursor.execute(query, (user, action, action_id, details, current_datetime))
    # Valider la transaction
    mydb.commit()
    # Fermer le curseur
    cursor.close()



@app.route("/delete_multiple_messages", methods=["POST"])
def delete_multiple_messages():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    message_ids = request.form.getlist('message_ids')
    if message_ids:
        cursor = mydb.cursor(dictionary=True)
        query = "DELETE FROM messages WHERE idmessages IN ({})".format(','.join(['%s'] * len(message_ids)))
        cursor.execute(query, tuple(message_ids))
        mydb.commit()
        cursor.close()
        deleted = ', '.join(message_ids)
        log_action(session['username'], "Deleted Messages", deleted, "")
        flash('Deleted !', 'success')
    else:
        flash('Select one or more messages to delete', 'error')

    return redirect(url_for('inbox'))

@app.route("/delete_multiple_messages2", methods=["POST"])
def delete_multiple_messages2():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    message_ids = request.form.getlist('message_ids')
    if message_ids:
        cursor = mydb.cursor(dictionary=True)
        query = "DELETE FROM messages_logs WHERE idmessages IN ({})".format(','.join(['%s'] * len(message_ids)))
        cursor.execute(query, tuple(message_ids))
        mydb.commit()
        cursor.close()
        flash('Deleted !', 'success')
        deleted = ', '.join(message_ids)
        log_action(session['username'],"Deleted Messages",deleted,"")
    else:
        flash('Select one or more messages to delete', 'error')
    return redirect(url_for('sent_messages'))

if __name__ == '__main__':
    app.run(debug=True)
