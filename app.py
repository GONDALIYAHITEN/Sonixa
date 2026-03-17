from flask import Flask, flash,render_template,request,redirect,session,url_for
from werkzeug.security import generate_password_hash, check_password_hash
from config import get_db_connection
import random

app=Flask(__name__)
app.secret_key ="sonixa_secret_key"

def detect_mood(message):
    message = message.lower()

    mood_keywords = {
        "sad": ["sad", "lonely", "broken", "cry", "upset"],
        "happy": ["happy", "joy", "excited", "great"],
        "motivated": ["gym", "power", "motivate", "strong"],
        "romantic": ["love", "romantic", "crush"],
        "relaxed": ["calm", "peace", "relax", "chill"]
    }

    for mood, keywords in mood_keywords.items():
        for word in keywords:
            if word in message:
                return mood

    return None

@app.route("/")
def home():
     return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username =request.form["username"]
        email =request.form["email"]
        password = generate_password_hash(request.form["password"])

        conn = get_db_connection()
        cursor = conn.cursor()

        #check if username already exists 
        cursor.execute("SELECT * FROM users WHERE username = ? OR email = ? ", (username, email))
        existing_user =cursor.fetchone()
        
        if existing_user:

            flash("username or email already exists")
            cursor.close()
            conn.close()
            return redirect("/register")
        
             #insert new user into database

        cursor.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)", (username, email, password))
        conn.commit()
        flash("Registration successful. Please log in.")
        cursor.close()
        conn.close()

        return redirect("/login")
    
    return render_template("register.html")
    
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method =="POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("select * from users where username =?",(username,))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user and check_password_hash(user["password"],password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            flash("Login successful")
            return redirect("/chat")
        else:
            flash("Invalid username or password")
            return redirect("/login")
        
    return render_template("login.html")   

@app.route("/chat")
def chat():
    if "user_id" not in session:
        flash("Please log in to access the chat")
        return redirect("/login")
    
    return render_template("chat.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect("/login")

@app.route("/process_chat", methods=["POST"])
def process_chat():

    if "user_id" not in session:
        return redirect("/login")

    user_message = request.form["message"]

    mood = detect_mood(user_message)

    if not mood:
        bot_response = "sorry, I couldn't understand your mood. please explain me clearly."
        return render_template("chat.html", user_message=user_message, bot_response=bot_response)
    
    bot_response = f"ohh you feel {mood}. Let me play something for you."

    return render_template(
        "chat.html",
        user_message=user_message,
        bot_response=bot_response,
        mood=mood
    )

@app.route("/player/<mood>")
def player(mood):

    if "user_id" not in session:
        return redirect("/login")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM songs WHERE mood=?", (mood,))
    songs = cursor.fetchall()

    cursor.close()
    conn.close()

    if not songs:
        return "No songs found for this mood."

    last_song_id = session.get("last_song_id")

    #filter songs to avoid repetition
    filtered_songs = [s for s in songs if s["id"] != last_song_id]
    if not filtered_songs:
        filtered_songs = songs #fallback if only one song available
    song = random.choice(filtered_songs)
    session["last_song_id"] = song["id"]

    return render_template("player.html", song=song, mood=mood)

if __name__ == "__main__":
 app.run(host="0.0.0.0", port=5000)