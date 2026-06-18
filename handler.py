import runpod
from chatbot import OllamaChatbot

chatbot = OllamaChatbot(model_name="tinyllama")

# Initialize Ollama when worker starts
if chatbot.wait_for_ollama():
    chatbot._ensure_model_available()


def handle_chat(input_data):
    message = input_data.get("message")

    if not message:
        return {"error": "message is required"}

    response = chatbot.chat(
        user_message=message,
        stream=False
    )

    return {"response": response}


def handle_reset(input_data):
    chatbot.reset_conversation()

    return {
        "success": True,
        "message": "Conversation reset"
    }


def handle_health(input_data):
    return {
        "status": "healthy",
        "model": chatbot.model_name
    }


def handler(event):
    try:
        input_data = event.get("input", {})
        action = input_data.get("action", "chat")

        if action == "chat":
            return handle_chat(input_data)

        elif action == "reset":
            return handle_reset(input_data)

        elif action == "health":
            return handle_health(input_data)

        else:
            return {
                "error": f"Unknown action: {action}"
            }

    except Exception as e:
        return {
            "error": str(e)
        }


runpod.serverless.start({"handler": handler})