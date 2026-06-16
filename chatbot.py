"""
Ollama Chatbot - Core chatbot module that interfaces with Ollama API.
"""

import ollama
import sys
import time


class OllamaChatbot:
    """A chatbot class that uses Ollama for generating responses."""

    def __init__(self, model_name: str = "tinyllama"):
        """
        Initialize the chatbot with a specified model.

        Args:
            model_name: The Ollama model to use (default: tinyllama)
        """
        self.model_name = model_name
        self.conversation_history = []
        self.system_prompt = (
            "You are a helpful, friendly, and concise AI assistant. "
            "Provide clear and accurate answers. "
            "If you don't know something, say so honestly."
        )

    def _ensure_model_available(self):
        """Check if the model is available, pull it if not."""
        try:
            models = ollama.list()
            model_names = [m.model for m in models.models] if models.models else []

            # Check if model exists (with or without :latest tag)
            model_found = any(
                self.model_name in name for name in model_names
            )

            if not model_found:
                print(f"📥 Model '{self.model_name}' not found. Pulling it now...")
                print("   This may take a few minutes on first run...")
                ollama.pull(self.model_name)
                print(f"✅ Model '{self.model_name}' pulled successfully!")
            else:
                print(f"✅ Model '{self.model_name}' is already available.")

        except Exception as e:
            print(f"❌ Error checking/pulling model: {e}")
            raise

    def wait_for_ollama(self, max_retries: int = 30, delay: int = 2):
        """
        Wait for the Ollama server to be ready.

        Args:
            max_retries: Maximum number of retry attempts
            delay: Seconds to wait between retries
        """
        print("⏳ Waiting for Ollama server to be ready...")
        for attempt in range(max_retries):
            try:
                ollama.list()
                print("✅ Ollama server is ready!")
                return True
            except Exception:
                if attempt < max_retries - 1:
                    print(f"   Attempt {attempt + 1}/{max_retries} - Retrying in {delay}s...")
                    time.sleep(delay)
                else:
                    print("❌ Ollama server did not become ready in time.")
                    return False
        return False

    def chat(self, user_message: str, stream: bool = False) -> str:
        """
        Send a message and get a response.

        Args:
            user_message: The user's input message
            stream: Whether to stream the response

        Returns:
            The assistant's response text
        """
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Build messages with system prompt
        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history

        try:
            if stream:
                return self._stream_response(messages)
            else:
                return self._generate_response(messages)

        except Exception as e:
            error_msg = f"Error generating response: {e}"
            # Remove the failed user message from history
            self.conversation_history.pop()
            return error_msg

    def _generate_response(self, messages: list) -> str:
        """Generate a complete response."""
        response = ollama.chat(
            model=self.model_name,
            messages=messages
        )

        assistant_message = response["message"]["content"]

        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": assistant_message
        })

        return assistant_message

    def _stream_response(self, messages: list) -> str:
        """Stream the response token by token."""
        full_response = ""

        stream = ollama.chat(
            model=self.model_name,
            messages=messages,
            stream=True
        )

        for chunk in stream:
            token = chunk["message"]["content"]
            full_response += token
            print(token, end="", flush=True)

        print()  # Newline after streaming

        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": full_response
        })

        return full_response

    def reset_conversation(self):
        """Clear the conversation history."""
        self.conversation_history = []
        print("🔄 Conversation history cleared.")

    def set_system_prompt(self, prompt: str):
        """Update the system prompt."""
        self.system_prompt = prompt
        print("✅ System prompt updated.")


def run_cli_chatbot():
    """Run the chatbot in CLI (terminal) mode."""
    print("=" * 60)
    print("  🤖 Ollama Chatbot (CLI Mode)")
    print("=" * 60)
    print()

    # Initialize chatbot
    chatbot = OllamaChatbot(model_name="tinyllama")

    # Wait for Ollama and ensure model is available
    if not chatbot.wait_for_ollama():
        print("Failed to connect to Ollama. Exiting.")
        sys.exit(1)

    chatbot._ensure_model_available()

    print()
    print("Commands:")
    print("  /quit    - Exit the chatbot")
    print("  /reset   - Clear conversation history")
    print("  /stream  - Toggle streaming mode")
    print("  /help    - Show commands")
    print()
    print("-" * 60)

    stream_mode = True  # Default to streaming

    while True:
        try:
            user_input = input("\n👤 You: ").strip()

            if not user_input:
                continue

            # Handle commands
            if user_input.lower() == "/quit":
                print("\n👋 Goodbye!")
                break
            elif user_input.lower() == "/reset":
                chatbot.reset_conversation()
                continue
            elif user_input.lower() == "/stream":
                stream_mode = not stream_mode
                status = "ON" if stream_mode else "OFF"
                print(f"📡 Streaming mode: {status}")
                continue
            elif user_input.lower() == "/help":
                print("Commands: /quit, /reset, /stream, /help")
                continue

            # Get response
            print("\n🤖 Assistant: ", end="")
            if stream_mode:
                chatbot.chat(user_input, stream=True)
            else:
                response = chatbot.chat(user_input, stream=False)
                print(response)

        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break


if __name__ == "__main__":
    run_cli_chatbot()