from flask import (
    Flask,
    request,
    jsonify,
)

from engine.chat import Chat


app = Flask(__name__)
chat = Chat()


@app.get('/api/health/')
def api_health():
    return jsonify({}), 200


@app.post('/api/chat/')
def api_chat():
    data = request.get_json(silent=True) or {}
    query = data.get('query', '')
    answer = chat.reply(query)
    return jsonify({'answer': answer}), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8000, debug=True)
