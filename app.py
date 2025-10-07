from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import psycopg2
from sqlalchemy import text
import os
import hashlib
import ollama
import local_llm

app = Flask(__name__)

UPLOAD_FOLDER = 'static/uploaded_images/'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://laetitia:postgre123@db:5432/mydb'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://ai:11434")
client = ollama.Client(host=OLLAMA_HOST)
client.pull("gemma3:4b")

# Initialising the SQLAlchemy extension with Flask
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)

    def __repr__(self):
        return f'<User {self.username}>'
    
class Images(db.Model):
    __tablename__ = 'images'
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(500), unique=True, nullable=False)
    hash = db.Column(db.String(512), nullable=True)
    biography = db.Column(db.TEXT, nullable=True)

    def __repr__(self):
        return f'<Images {self.filename}>'


def image_hash(image_path):
    sha256 = hashlib.sha256()

    with open(image_path, "rb") as f:
        while True:
            data = f.read(65536) # arbitrary number to reduce RAM usage
            if not data:
                break
            sha256.update(data)

    return sha256.hexdigest()

@app.route('/')
def index():
    try:
        result = db.session.execute(text("SELECT 1"))
        return render_template('index.html')
    except Exception as e:
        return f"Erreur de connexion à la base de données : {e}"


@app.route('/new_personnage')
def new_personnage():
    return render_template('new_personnage.html')


@app.route('/upload_personnage', methods=['POST'])
def upload_personnage():
    if 'image' not in request.files:
        return "No file sent", 400
    file = request.files['image']
    if file.filename == '':
        return "Name file empty", 400
    if file:
        # Lire le contenu de l'image sous forme de bytes
        file_bytes = file.read()
        file_hash = hashlib.sha256(file_bytes).hexdigest()

        # Vérifier dans la BDD si une image existe déjà avec ce hash
        if Images.query.filter_by(hash=file_hash).first():
            return "Image already added!", 400, {"Refresh": "1; new_personnage"}

        # Repositionner le curseur du fichier pour la sauvegarde sur disque
        file.stream.seek(0)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        
        # Enregistrement de l'image dans la base de données
        desc = local_llm.get_description(filepath)
        app.logger.info("Description -------> " + desc )
        image_db = Images(filename=file.filename, hash=file_hash, biography=desc)
        db.session.add(image_db)
        db.session.commit()

        return "Image downloaded!", {"Refresh": "1; new_personnage"}
    return "Upload error", 400

@app.route('/galerie')
def galerie():
    images = []
    try:
        #images = os.listdir(app.config['UPLOAD_FOLDER'])
        images = [img for img in images if img.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp'))]
        images = Images.query.all() # Recover images and story from DB
    except FileNotFoundError:
        pass
    return render_template('galerie.html', images=images)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0')
