"""
Flask API/Web deployment for the AI-Powered Chatbot.
Run with:  python app.py
Then POST {"message": "Tell me about the internship"} to /chat
"""

from flask import Flask, request, jsonify, render_template_string
from chatbot_engine import chat

app = Flask(__name__)

HOME_PAGE = """
<!doctype html>
<title>CodecBot</title>
<h2>CodecBot - AI Support Assistant</h2>
<form id="f">
  <input id="msg" placeholder="Ask me something..." style="width:300px">
  <button>Send</button>
</form>
<pre id="out"></pre>
<script>
document.getElementById('f').onsubmit = async (e) => {
  e.preventDefault();
  const msg = document.getElementById('msg').value;
  const res = await fetch('/chat', {
    method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: msg})
  });
  const data = await res.json();
  document.getElementById('out').textContent += "You: " + msg + "\\nBot: " + data.response + "\\n\\n";
};
</script>
"""


@app.route("/")
def home():
    return render_template_string(HOME_PAGE)


@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json(force=True)
    user_message = data.get("message", "")
    response = chat(user_message)
    return jsonify({"response": response})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
