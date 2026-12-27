from flask import Flask
app = Flask(__name__)

def health():
    return 'ok'

app.add_url_rule('/health', view_func=health)

@app.route('/ping', methods=['GET'])
def ping():
    return 'pong'
