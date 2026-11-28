import os

from flask import Flask, render_template

# Both images contain the shared template at /app/storage/index.html.
app = Flask(__name__, template_folder='../storage')


@app.route('/')
@app.route('/hello')
def hello_world():
    return render_template('index.html', source_app='app2')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8080')))
