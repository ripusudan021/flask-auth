from flask import Flask,render_template,request,redirect,session,url_for
from werkzeug.security import generate_password_hash,check_password_hash
from flask_sqlalchemy import SQLAlchemy
from authlib.integrations.flask_client import OAuth
from api_key import *


app = Flask(__name__)
app.secret_key = "your_secret_key"


#configure SQL Alchemy
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///users.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db= SQLAlchemy(app)


oauth = OAuth(app)

google = oauth.register(
    name="google",
    client_id=Client_ID,
    client_secret=Client_SECRET,
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={
        "scope": "openid email profile"
    },
)

#Database Model ~ Single Row with our DB
class User(db.Model):
    #class variables
    id = db.Column(db.Integer,primary_key = True)
    username = db.Column(db.String(25),unique = True,nullable = False)
    password_hash = db.Column(db.String(150),nullable = True)
    
    def set_password(self,password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self,password):
        return check_password_hash(self.password_hash,password)

#Routes
@app.route("/")
def Home():
    if "username" in session:
        return redirect(url_for('dashboard'))
    return render_template("index.html")

#login
@app.route("/login" , methods = ["POST"])
def login():
    #collect info from the form
    username = request.form['username']
    password = request.form['password']
    user = User.query.filter_by(username=username).first()
    #check if it is in db/login
    if user and user.check_password(password):
        session['username'] = username
        return redirect(url_for('dashboard'))
    #otherwise show home page
    else:
        return render_template("index.html")

#register
@app.route("/register" , methods = ["POST"])
def register():
    #collect info from the form
    username = request.form['username']
    password = request.form['password']
    user = User.query.filter_by(username=username).first()
    if user:
        return render_template("index.html",error = "User already Here!")
    else:
        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        session['username'] = username
        return redirect(url_for('dashboard'))
    
#Dashboard
@app.route("/dashboard")
def dashboard():
    if "username" in session:
        return render_template("dashboard.html",username=session['username'])
    return redirect(url_for('Home'))

#logout
@app.route("/logout")
def logout():
    session.pop('username',None)
    return redirect(url_for('Home'))
    



#login for google
@app.route('/login/google')
def login_google():
    try:
        redirect_uri = url_for('authorize_google', _external=True)
        return google.authorize_redirect(redirect_uri)

    except Exception as e:
        app.logger.error(f"Error during login: {e}")
        return str(e), 500

#authorize for google   
@app.route('/authorize/google')
def authorize_google():
    try:
        token = google.authorize_access_token()

        user_info = token["userinfo"]

        username = user_info["email"]

        user = User.query.filter_by(username=username).first()
        if not user:
            user = User(username=username)
            db.session.add(user)
            db.session.commit()

        session["username"] = username
        session["oauth_token"] = token

        return redirect(url_for("dashboard"))

    except Exception as e:
        app.logger.error(e)
        return str(e), 500
    
    
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)