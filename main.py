<<<<<<< HEAD
from flask import Flask, render_template, request, session, redirect, url_for
from flask_bcrypt import Bcrypt
import mysql.connector
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = os.urandom(24)
bcrypt = Bcrypt(app)
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="cytech",
    database="projets2_schema"
)

UPLOAD_FOLDER = 'static/profile_pictures'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])


def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/")
def bonjour():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    data = request.form
    print("Données du formulaire d'inscription:", data)  # Débogage
    cursor = mydb.cursor()
    try:
        cursor.execute("SELECT * FROM user WHERE name=%s", (data["username"],))
        if cursor.fetchone():
            return render_template("index.html")

        cursor.execute("SELECT * FROM user WHERE mail=%s", (data["email"],))
        if cursor.fetchone():
            return render_template("index.html")

        cursor.execute("SELECT * FROM user WHERE phone=%s", (data["phone"],))
        if cursor.fetchone():
            return render_template("index.html")

        hashed_password = bcrypt.generate_password_hash(data["password"]).decode('utf-8')
        cursor.execute("INSERT INTO user (name, password, mail, phone) VALUES (%s, %s, %s, %s);",
                       (data["username"], hashed_password, data["email"], data["phone"]))
        mydb.commit()
        print("Inscription réussie!")  # Débogage
        return render_template("login.html")
    except Exception as e:
        print("Erreur lors de l'inscription:", e)  # Débogage
        mydb.rollback()
        return render_template("error.html", error="Erreur lors de l'inscription. Veuillez réessayer.")
    finally:
        cursor.close()


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    data = request.form
    if request.method == 'POST':
        username = data['username']
        password = data['password']
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("SELECT password FROM user WHERE name = %s", (username,))
        hashed_pwd = cursor.fetchone()
        if hashed_pwd:
            real_password_hash = hashed_pwd['password']
            # Vérifiez si le mot de passe haché correspond au mot de passe entré
            if bcrypt.check_password_hash(real_password_hash, password):
                session['logged_in'] = True
                session['username'] = username
                # Exécutez la requête pour obtenir l'ID de l'utilisateur
                cursor.execute("SELECT iduser FROM user WHERE name = %s", (username,))
                user_id = cursor.fetchone()  # Obtenez le premier élément de la première ligne
                session['user_id'] = user_id['iduser']  # Stockez l'ID de l'utilisateur dans la session
                print(user_id)  # Vérifiez l'ID de l'utilisateur
                return redirect(url_for('home'))
            else:
                error = 'Mot de passe incorrect. Veuillez réessayer.'
                return render_template('login.html', error=error)
        else:
            error = "L'utilisateur n'existe pas. Veuillez vous inscrire."
            return render_template('login.html', error=error)
    else:
        return render_template('register.html')


@app.route('/home')
def home():
    if 'logged_in' in session:
        username = session['username']
        return render_template('index.html', username=username)
    else:
        return redirect(url_for('login'))


@app.route('/logout', methods=["GET", "POST"])
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))


@app.route("/profile", methods=["GET", "POST"])
def profile():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)

    if request.method == "POST":
        data = request.form
        cursor.execute("UPDATE user SET name=%s, mail=%s, phone=%s WHERE name=%s",
                       (data["username"], data["email"], data["phone"], username))
        mydb.commit()
        cursor.close()
        session['username'] = data["username"]
        return redirect(url_for('profile'))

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

        mydb.commit()
        session['username'] = data["username"]
        cursor.close()
        return redirect(url_for('profile'))

    cursor.execute("SELECT * FROM user WHERE name = %s", (username,))
    user_info = cursor.fetchone()
    cursor.close()

    return render_template("edit_profile.html", user=user_info)


@app.route("/upload_profile_picture", methods=["POST"])
def upload_profile_picture():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            return redirect(url_for('profile'))

    return redirect(url_for('profile'))


@app.route("/send_message", methods=["GET", "POST"])
def send_message():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        data = request.form
        source = session['username']
        destination_name = data['destination']
        topic = data['object']
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("SELECT iduser FROM user WHERE name = %s", (destination_name,))
        destination_row = cursor.fetchone()

        if destination_row is not None:  # Vérifiez si un utilisateur avec ce nom existe
            destination_id = destination_row['iduser']
            message = data['message']
            cursor2 = mydb.cursor()
            source_id = session['user_id']
            cursor2.execute(
                "INSERT INTO messages (source,source_name, destination, destination_name, date, object, message) VALUES (%s, %s, %s,%s, NOW(),%s, %s)",
                (source_id, source, destination_id, destination_name, topic, message))
            mydb.commit()
            return redirect(url_for('inbox'))
        else:
            # Gérer le cas où aucun utilisateur avec ce nom n'a été trouvé
            error_message = f"Destination user '{destination_name}' not found."
            return render_template('send_message.html', error=error_message)
    return render_template('send_message.html')


@app.route("/inbox", methods=["GET", "POST"])
def inbox():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']  # Utilisez le nom d'utilisateur stocké dans la session
    id_user = session['user_id']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE destination = %s ORDER BY date DESC", (id_user,))
    messages = cursor.fetchall()

    return render_template('inbox.html', messages=messages)


@app.route("/message_details/<int:message_id>")
def message_details(message_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE idmessages = %s AND (source_name = %s OR destination_name = %s)",
                   (message_id, username, username))
    message = cursor.fetchone()

    if message:
        # L'utilisateur est autorisé à voir ce message
        return render_template('message_details.html', message=message)
    else:
        # Redirigez l'utilisateur vers une page d'erreur ou une autre page appropriée
        return render_template('unauthorized.html')


@app.route("/sent_messages")
def sent_messages():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE source_name = %s ORDER BY date DESC", (username,))
    sent_messages = cursor.fetchall()

    return render_template('sent_messages.html', sent_messages=sent_messages)


if __name__ == '__main__':
    app.run(debug=True)
=======
# This is a sample Python script.
# Press Maj+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.
import cursor
from flask_bcrypt import Bcrypt
import mysql.connector
from flask import Flask, render_template, request, session, redirect, url_for
import os


app = Flask(__name__)
app.secret_key = os.urandom(24)
bcrypt = Bcrypt(app)
mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="JEEeshop2023",
    database="webapp"
)

@app.route("/")
def bonjour():
    return render_template("index.html")


@app.route("/register",methods=["GET","POST"])
def register():
    if 'logged_in' in session:
        return redirect(url_for('home'))
    if request.method == "GET":
        return render_template("register.html")
    data = request.form
    cursor = mydb.cursor()
    cursor.execute("SELECT * FROM user where name=%s",(data["username"],))
    if cursor.rowcount != 0:
        return render_template("index.html")
    cursor.fetchall()
    cursor.execute("SELECT * FROM user where mail=%s",(data["email"],))
    if cursor.rowcount != 0:
        return render_template("index.html")
    cursor.fetchall()
    cursor.execute("SELECT * FROM user where phone=%s",(data["phone"],))
    if cursor.rowcount != 0:
        return render_template("index.html")
    cursor.fetchall()
    hashed_password = bcrypt.generate_password_hash(data["password"]).decode('utf-8')
    cursor.execute("INSERT INTO user(name, password, mail, phone) VALUES (%s, %s, %s, %s);", (data["username"], hashed_password, data["email"], data["phone"],))
    mydb.commit()
    return render_template("login.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    data = request.form
    if request.method == 'POST':
        username = data['username']
        password = data['password']
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("SELECT password FROM user WHERE name = %s", (username,))
        hashed_pwd = cursor.fetchone()
        real_password_hash = hashed_pwd['password']
        if hashed_pwd:
            # Vérifiez si le mot de passe haché correspond au mot de passe entré
            if bcrypt.check_password_hash(real_password_hash, password):
                session['logged_in'] = True
                session['username'] = username
                # Exécutez la requête pour obtenir l'ID de l'utilisateur
                cursor.execute("SELECT iduser FROM user WHERE name = %s", (username,))
                user_id = cursor.fetchone()  # Obtenez le premier élément de la première ligne
                session['user_id'] = user_id  # Stockez l'ID de l'utilisateur dans la session
                print(user_id)  # Vérifiez l'ID de l'utilisateur
                return redirect(url_for('home'))
            else:
                error = 'Mot de passe incorrect. Veuillez réessayer.'
                return render_template('login.html', error=error)
        else:
            error = "L'utilisateur n'existe pas. Veuillez vous inscrire."
            return render_template('login.html', error=error)
    else:
        return render_template('register.html')

@app.route("/send_message", methods=["GET","POST"])
def send_message():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        data = request.form
        source = session['user_id']
        username = session['username']
        destination_name = data['destination']
        topic = data['object']
        cursor = mydb.cursor(dictionary=True)
        cursor.execute("SELECT iduser FROM user WHERE name = %s", (destination_name,))
        destination_row = cursor.fetchone()

        if destination_row is not None:  # Vérifiez si un utilisateur avec ce nom existe
            destination_id = destination_row['iduser']
            message = data['message']
            cursor2 = mydb.cursor()
            dict = source
            source_id = dict['iduser']
            cursor2.execute("INSERT INTO messages (source,source_name, destination, destination_name, date, object, message) VALUES (%s, %s, %s,%s, NOW(),%s, %s)",
                            (source_id, username, destination_id, destination_name, topic,message))
            mydb.commit()
            return redirect(url_for('inbox'))
        else:
            # Gérer le cas où aucun utilisateur avec ce nom n'a été trouvé
            error_message = f"Destination user '{destination_name}' not found."
            return render_template('send_message.html', error=error_message)
    return render_template('send_message.html')


@app.route("/inbox",methods=["GET","POST"])
def inbox():
    if 'username' not in session:
        return redirect(url_for('login'))
    username = session['username']  # Utilisez le nom d'utilisateur stocké dans la session
    id_user = session['user_id']
    cursor = mydb.cursor(dictionary=True)
    dict = session['user_id']
    destination_id = dict['iduser']
    cursor.execute("SELECT * FROM messages WHERE destination = %s ORDER BY date DESC", (destination_id,))
    messages = cursor.fetchall()

    return render_template('inbox.html', messages=messages)

@app.route("/message_details/<int:message_id>")
def message_details(message_id):
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE idmessages = %s AND (source_name = %s OR destination_name = %s)", (message_id, username, username))
    message = cursor.fetchone()

    if message:
        # L'utilisateur est autorisé à voir ce message
        return render_template('message_details.html', message=message)
    else:
        # Redirigez l'utilisateur vers une page d'erreur ou une autre page appropriée
        return render_template('unauthorized.html')

@app.route("/sent_messages")
def sent_messages():
    if 'logged_in' not in session:
        return redirect(url_for('login'))

    username = session['username']
    cursor = mydb.cursor(dictionary=True)
    cursor.execute("SELECT * FROM messages WHERE source_name = %s ORDER BY date DESC", (username,))
    sent_messages = cursor.fetchall()

    return render_template('sent_messages.html', sent_messages=sent_messages)

@app.route('/home')
def home():
    if 'logged_in' in session:
        username = session['username']
        return render_template('index.html', username=username)
    else:
        return redirect(url_for('login'))

@app.route('/logout',methods=["GET","POST"])
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))



if __name__ == '__main__':
    app.run(debug=True)

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
>>>>>>> dec3adb95327a094a9e2a3dea33135001aeb03c1
