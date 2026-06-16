"""
Ollama Chatbot - Flask Web Application with a chat UI.
"""

from flask import Flask, request, jsonify, render_template_string
from chatbot import OllamaChatbot
import threading

app = Flask(__name__)

# Initialize chatbot
chatbot = OllamaChatbot(model_name="tinyllama")

# HTML Template for the chat UI
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Ollama Chatbot</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #0f0f23 0%, #1a1a3e 50%, #0f0f23 100%);
            height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            color: #e0e0e0;
        }

        .chat-container {
            width: 700px;
            max-width: 95vw;
            height: 85vh;
            background: rgba(30, 30, 60, 0.95);
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            border: 1px solid rgba(100, 100, 255, 0.2);
        }

        .chat-header {
            background: linear-gradient(90deg, #4a00e0, #8e2de2);
            padding: 20px 25px;
            text-align: center;
            font-size: 1.3em;
            font-weight: bold;
            letter-spacing: 1px;
        }

        .chat-header span {
            margin-right: 8px;
        }

        .chat-messages {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }

        .chat-messages::-webkit-scrollbar {
            width: 6px;
        }

        .chat-messages::-webkit-scrollbar-track {
            background: transparent;
        }

        .chat-messages::-webkit-scrollbar-thumb {
            background: rgba(100, 100, 255, 0.3);
            border-radius: 3px;
        }

        .message {
            max-width: 80%;
            padding: 12px 18px;
            border-radius: 18px;
            line-height: 1.5;
            animation: fadeIn 0.3s ease;
            word-wrap: break-word;
        }

        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }

        .user-message {
            align-self: flex-end;
            background: linear-gradient(135deg, #4a00e0, #7c3aed);
            color: white;
            border-bottom-right-radius: 5px;
        }

        .bot-message {
            align-self: flex-start;
            background: rgba(60, 60, 100, 0.8);
            color: #e0e0e0;
            border-bottom-left-radius: 5px;
            border: 1px solid rgba(100, 100, 255, 0.15);
        }

        .typing-indicator {
            align-self: flex-start;
            padding: 12px 18px;
            background: rgba(60, 60, 100, 0.8);
            border-radius: 18px;
            border-bottom-left-radius: 5px;
            display: none;
            border: 1px solid rgba(100, 100, 255, 0.15);
        }

        .typing-indicator span {
            display: inline-block;
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: #7c3aed;
            margin: 0 2px;
            animation: bounce 1.4s infinite;
        }

        .typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
        .typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

        @keyframes bounce {
            0%, 60%, 100% { transform: translateY(0); }
            30% { transform: translateY(-8px); }
        }

        .chat-input-area {
            padding: 15px 20px;
            background: rgba(20, 20, 50, 0.9);
            display: flex;
            gap: 10px;
            border-top: 1px solid rgba(100, 100, 255, 0.15);
        }

        #userInput {
            flex: 1;
            padding: 14px 20px;
            border: 2px solid rgba(100, 100, 255, 0.2);
            border-radius: 25px;
            background: rgba(40, 40, 80, 0.8);
            color: #e0e0e0;
            font-size: 15px;
            outline: none;
            transition: border-color 0.3s;
        }

        #userInput:focus {
            border-color: #7c3aed;
        }

        #userInput::placeholder {
            color: rgba(200, 200, 255, 0.4);
        }

        .send-btn {
            padding: 14px 24px;
            background: linear-gradient(135deg, #4a00e0, #7c3aed);
            color: white;
            border: none;
            border-radius: 25px;
            cursor: pointer;
            font-size: 15px;
            font-weight: 600;
            transition: transform 0.2s, box-shadow 0.2s;
        }

        .send-btn:hover {
            transform: scale(1.05);
            box-shadow: 0 4px 15px rgba(124, 58, 237, 0.4);
        }

        .send-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }

        .clear-btn {
            padding: 14px 18px;
            background: rgba(255, 60, 60, 0.2);
            color: #ff6b6b;
            border: 1px solid rgba(255, 60, 60, 0.3);
            border-radius: 25px;
            cursor: pointer;
            font-size: 14px;
            transition: background 0.3s;
        }

        .clear-btn:hover {
            background: rgba(255, 60, 60, 0.35);
        }

        .welcome-message {
            text-align: center;
            color: rgba(200, 200, 255, 0.5);
            margin-top: 40px;
            font-size: 0.95em;
            line-height: 1.8;
        }
    </style>
</head>
<body>
    <div class="chat-container">
        <div class="chat-header">
            <span>🤖</span> Ollama Chatbot
            <div style="font-size: 0.6em; opacity: 0.7; margin-top: 4px;">
                Powered by TinyLlama
            </div>
        </div>

        <div class="chat-messages" id="chatMessages">
            <div class="welcome-message">
                👋 Hello! I'm your AI assistant.<br>
                Type a message below to start chatting!
            </div>
        </div>

        <div class="typing-indicator" id="typingIndicator">
            <span></span><span></span><span></span>
        </div>

        <div class="chat-input-area">
            <input type="text"
                   id="userInput"
                   placeholder="Type your message..."
                   autocomplete="off"
                   autofocus>
            <button class="send-btn" id="sendBtn" onclick="sendMessage()">
                Send ➤
            </button>
            <button class="clear-btn" onclick="clearChat()">
                🗑️
            </button>
        </div>
    </div>

    <script>
        const chatMessages = document.getElementById('chatMessages');
        const userInput = document.getElementById('userInput');
        const sendBtn = document.getElementById('sendBtn');
        const typingIndicator = document.getElementById('typingIndicator');

        userInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !sendBtn.disabled) {
                sendMessage();
            }
        });

        function addMessage(text, isUser) {
            // Remove welcome message if present
            const welcome = chatMessages.querySelector('.welcome-message');
            if (welcome) welcome.remove();

            const div = document.createElement('div');
            div.className = `message ${isUser ? 'user-message' : 'bot-message'}`;
            div.textContent = text;
            chatMessages.appendChild(div);
            chatMessages.scrollTop = chatMessages.scrollHeight;
        }

        async function sendMessage() {
            const message = userInput.value.trim();
            if (!message) return;

            addMessage(message, true);
            userInput.value = '';
            sendBtn.disabled = true;
            typingIndicator.style.display = 'block';
            chatMessages.scrollTop = chatMessages.scrollHeight;

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });

                const data = await response.json();

                if (data.error) {
                    addMessage('❌ Error: ' + data.error, false);
                } else {
                    addMessage(data.response, false);
                }
            } catch (error) {
                addMessage('❌ Connection error. Is the server running?', false);
            } finally {
                typingIndicator.style.display = 'none';
                sendBtn.disabled = false;
                userInput.focus();
            }
        }

        async function clearChat() {
            chatMessages.innerHTML = `
                <div class="welcome-message">
                    👋 Hello! I'm your AI assistant.<br>
                    Type a message below to start chatting!
                </div>
            `;
            await fetch('/reset', { method: 'POST' });
        }
    </script>
</body>
</html>
"""


@app.route("/")
def home():
    """Serve the chat UI."""
    return render_template_string(HTML_TEMPLATE)


@app.route("/chat", methods=["POST"])
def chat():
    """Handle chat messages."""
    data = request.get_json()

    if not data or "message" not in data:
        return jsonify({"error": "No message provided"}), 400

    user_message = data["message"].strip()

    if not user_message:
        return jsonify({"error": "Empty message"}), 400

    try:
        response = chatbot.chat(user_message, stream=False)
        return jsonify({"response": response})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reset", methods=["POST"])
def reset():
    """Reset conversation history."""
    chatbot.reset_conversation()
    return jsonify({"status": "Conversation reset"})


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"status": "healthy", "model": chatbot.model_name})


def initialize_chatbot():
    """Initialize the chatbot - wait for Ollama and pull model."""
    if chatbot.wait_for_ollama():
        chatbot._ensure_model_available()
        print("\n🚀 Chatbot is ready!")
        print("🌐 Open http://localhost:5000 in your browser\n")
    else:
        print("⚠️  Warning: Ollama server not ready. Chat may fail.")


if __name__ == "__main__":
    # Initialize in a separate thread so Flask starts immediately
    init_thread = threading.Thread(target=initialize_chatbot, daemon=True)
    init_thread.start()

    app.run(host="0.0.0.0", port=5000, debug=False)