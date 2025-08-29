import os
import json
import requests
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from openai import OpenAI
from bs4 import BeautifulSoup

# Charger les variables d'environnement
load_dotenv()

# Initialiser Flask
app = Flask(__name__)

# Initialiser le client OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
ARTICLES_API_URL = os.getenv("ARTICLES_API_URL")

class AgentArticlesFinanciers:
    def __init__(self):
        self.client = client
        self.api_url = ARTICLES_API_URL
    
    def nettoyer_html(self, texte_html):
        """Nettoie le HTML pour extraire le texte seulement"""
        if not texte_html:
            return ""
        
        soup = BeautifulSoup(texte_html, 'html.parser')
        return soup.get_text(separator=' ', strip=True)
    
    def recuperer_articles_api(self):
        """Récupère les articles financiers depuis l'API"""
        try:
            response = requests.get(self.api_url, timeout=15)
            response.raise_for_status()
            articles = response.json()
            
            # Traiter chaque article pour nettoyer le HTML
            for article in articles:
                if 'contenu' in article:
                    article['contenu_texte'] = self.nettoyer_html(article['contenu'])
                else:
                    article['contenu_texte'] = ""
            
            return articles
        except Exception as e:
            print(f"Erreur API articles: {e}")
            return None
    
    def formater_articles_pour_ia(self, articles):
        """Formate les articles pour l'IA"""
        if not articles:
            return "Aucun article disponible pour le moment."
        
        articles_formates = "Articles financiers récents:\n\n"
        
        for i, article in enumerate(articles[:10]):  # Limiter à 10 articles
            articles_formates += f"""
            Article #{i+1}
            Titre: {article.get('nom', 'Sans titre')}
            Date: {article.get('date', 'Date inconnue')}
            Description: {article.get('description', 'Aucune description')}
            Contenu: {article.get('contenu_texte', '')[:500]}...  # Limiter la longueur
            ---
            """
        
        return articles_formates
    
    def poser_question(self, question):
        """Pose une question à l'agent IA sur les articles financiers"""
        # Récupérer les articles depuis l'API
        articles = self.recuperer_articles_api()
        
        # Formater les articles pour le contexte
        contexte_articles = self.formater_articles_pour_ia(articles)
        
        # Créer le prompt pour l'IA
        prompt = f"""
        Vous êtes un expert en analyse financière et boursière. 
        Répondez aux questions en vous basant uniquement sur les articles financiers suivants :
        
        {contexte_articles}
        
        Question : {question}
        
        Instructions :
        - Répondez en français
        - Soyez précis et factuel en citant les articles pertinents
        - Si vous ne trouvez pas l'information dans les articles, dites-le clairement
        - Donnez des réponses pédagogiques pour aider à comprendre les concepts financiers
        - Mentionnez les dates des articles lorsque c'est pertinent
        - Soyez concis mais informatif
        - Si plusieurs articles traitent du même sujet, synthétisez l'information
        """
        
        try:
            # Appel à l'API OpenAI
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Vous êtes un expert en analyse financière spécialisé sur le marché tunisien."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Erreur lors de la communication avec l'API OpenAI: {str(e)}"

# Initialiser l'agent
agent = AgentArticlesFinanciers()

# Routes Flask
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.get_json()
    question = data.get('question', '')
    
    if not question:
        return jsonify({'error': 'Aucune question fournie'}), 400
    
    reponse = agent.poser_question(question)
    return jsonify({'reponse': reponse})

@app.route('/articles', methods=['GET'])
def get_articles():
    """Endpoint pour récupérer les articles bruts (pour debug)"""
    articles = agent.recuperer_articles_api()
    return jsonify(articles[:5])  # Retourne seulement 5 articles

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)