import os
import sqlite3
import cloudinary
import cloudinary.uploader

# Cloudinary configuration
cloudinary.config(
    cloud_name="dufs03ysx",
    api_key="855321642384822",
    api_secret="WTowl-6vomWz7scWFXf8pxZB5y0"
)

# Database connection
conn = sqlite3.connect("sonixa.db")
cursor = conn.cursor()

# Path to songs folder
base_folder = os.path.join(os.path.dirname(__file__),"static","songs")

for mood in os.listdir(base_folder):

    mood_folder = os.path.join(base_folder, mood)

    if os.path.isdir(mood_folder):

        for file in os.listdir(mood_folder):

            if file.endswith(".mp3"):

                file_path = os.path.join(mood_folder, file)

                print(f"Uploading {file}...")

                # Upload to Cloudinary
                result = cloudinary.uploader.upload(
                    file_path,
                    resource_type="video"
                )

                song_url = result["secure_url"]
                title = os.path.splitext(file)[0]

                cursor.execute(
                    "INSERT INTO songs (title, mood, url) VALUES (?, ?, ?)",
                    (title, mood, song_url)
                )

conn.commit()
conn.close()

print("All songs uploaded and saved in database!")