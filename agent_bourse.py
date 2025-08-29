import os
import json
import requests
from dotenv import load_dotenv
from openai import OpenAI

# Charger les variables d'environnement
load_dotenv()

class AgentBoursier:
    def __init__(self):
        # Initialiser le client OpenAI
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.api_url = os.getenv("DATA_API_URL")
    
    def recuperer_donnees_api(self):
        """Récupère les données boursières depuis l'API"""
        try:
            response = requests.get(self.api_url, timeout=10)
            response.raise_for_status()  # Lève une exception pour les codes d'erreur HTTP
            
            print("Données récupérées avec succès depuis l'API")
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la récupération des données: {e}")
            return None
    
    def formater_donnees_pour_ia(self, donnees):
        """Formate les données boursières pour l'IA"""
        if not donnees:
            return "Aucune donnée disponible pour le moment."
        
        donnees_formatees = "Données boursières actuelles:\n\n"
        
        for action in donnees:
            ref = action.get('referentiel', {})
            donnees_formatees += f"""
            Société: {ref.get('stockName', 'N/A')} ({ref.get('ticker', 'N/A')})
            ISIN: {ref.get('isin', 'N/A')}
            Dernier cours: {action.get('last', 'N/A')}
            Variation: {action.get('change', 'N/A')}
            High: {action.get('high', 'N/A')}
            Low: {action.get('low', 'N/A')}
            Volume: {action.get('volume', 'N/A')}
            Séance: {action.get('seance', 'N/A')}
            ---
            """
        
        return donnees_formatees
    
    def poser_question(self, question):
        """Pose une question à l'agent IA sur les données boursières"""
        # Récupérer les données depuis l'API
        donnees = self.recuperer_donnees_api()
        
        # Formater les données pour le contexte
        contexte_donnees = self.formater_donnees_pour_ia(donnees)
        
        # Créer le prompt pour l'IA
        prompt = f"""
        Vous êtes un expert en bourse tunisienne. 
        Répondez aux questions en vous basant uniquement sur les données suivantes :
        
        {contexte_donnees}
        
        Question : {question}
        
        Instructions :
        - Répondez en français
        - Soyez précis et factuel
        - Si vous ne trouvez pas l'information dans les données, dites-le clairement
        - Donnez des réponses pédagogiques pour aider à comprendre les données boursières
        - Interprétez les variations et tendances lorsque c'est pertinent
        """
        
        try:
            # Appel à l'API OpenAI
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Vous êtes un expert en analyse boursière sur le marché tunisien."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Erreur lors de la communication avec l'API OpenAI: {str(e)}"

def main():
    # Initialiser l'agent
    agent = AgentBoursier()
    
    print("=" * 60)
    print("Agent IA pour données boursières tunisiennes")
    print("Utilisation de l'API: https://data.irbe7.com/api/data")
    print("Tapez 'quit' pour quitter")
    print("=" * 60)
    
    # Boucle interactive
    while True:
        question = input("\nPosez votre question sur les données boursières : ")
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("Au revoir!")
            break
        
        if question.strip() == "":
            continue
        
        print("\nAnalyse en cours...")
        
        # Obtenir et afficher la réponse
        reponse = agent.poser_question(question)
        print(f"\nRéponse : {reponse}")

if __name__ == "__main__":
    main()