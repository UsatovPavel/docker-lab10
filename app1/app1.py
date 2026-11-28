import os

from flask import Flask, render_template

# Include the shared template in the image; no host mount is needed in the cloud.
app = Flask(__name__, template_folder='../storage')


@app.route('/')
@app.route('/hello')
def hello_world():
    return render_template('index.html', source_app='app1')


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', '8080')))
