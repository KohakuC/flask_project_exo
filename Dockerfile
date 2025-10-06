FROM python:3.10-slim

# Définis le répertoire de travail /app dans le container
WORKDIR /app

# Copie requirements.txt et installe les dépendances
COPY requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copie tout le contenu de la racine du projet dans /app
COPY . .

# Expose le port 5000 utilisé par Flask
EXPOSE 5001

# Commande pour lancer l’appli Flask
CMD ["python", "app.py"]