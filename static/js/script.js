document.addEventListener('DOMContentLoaded', function() {
    const userInput = document.getElementById('userInput');
    const sendButton = document.getElementById('sendButton');
    const chatMessages = document.getElementById('chatMessages');
    const suggestionButtons = document.querySelectorAll('.suggestion-btn');

    // Fonction pour ajouter un message au chat
    function addMessage(text, isUser = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
        
        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';
        
        // Formater le texte pour conserver les sauts de ligne
        const formattedText = text.replace(/\n/g, '<br>');
        contentDiv.innerHTML = `<p>${formattedText}</p>`;
        
        messageDiv.appendChild(contentDiv);
        chatMessages.appendChild(messageDiv);
        
        // Scroll to bottom
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    // Fonction pour envoyer une question à l'API
    async function sendQuestion(question) {
        if (!question.trim()) return;
        
        // Ajouter la question de l'utilisateur
        addMessage(question, true);
        userInput.value = '';
        userInput.disabled = true;
        sendButton.disabled = true;
        
        // Afficher un indicateur de chargement
        const loadingDiv = document.createElement('div');
        loadingDiv.className = 'message bot-message';
        loadingDiv.id = 'loading-message';
        loadingDiv.innerHTML = `
            <div class="message-content">
                <p><i class="fas fa-spinner fa-spin"></i> Analyse des articles en cours...</p>
            </div>
        `;
        chatMessages.appendChild(loadingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        
        try {
            const response = await fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ question: question })
            });
            
            const data = await response.json();
            
            // Supprimer le message de chargement
            document.getElementById('loading-message').remove();
            
            // Ajouter la réponse
            addMessage(data.reponse);
        } catch (error) {
            document.getElementById('loading-message').remove();
            addMessage('Désolé, une erreur s\'est produite lors de l\'analyse des articles. Veuillez réessayer.');
            console.error('Error:', error);
        } finally {
            userInput.disabled = false;
            sendButton.disabled = false;
            userInput.focus();
        }
    }

    // Événement pour le bouton d'envoi
    sendButton.addEventListener('click', () => {
        sendQuestion(userInput.value);
    });

    // Événement pour la touche Entrée
    userInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            sendQuestion(userInput.value);
        }
    });

    // Événements pour les boutons de suggestion
    suggestionButtons.forEach(button => {
        button.addEventListener('click', () => {
            userInput.value = button.getAttribute('data-question');
            sendQuestion(userInput.value);
        });
    });

    // Focus sur l'input au chargement
    userInput.focus();
});