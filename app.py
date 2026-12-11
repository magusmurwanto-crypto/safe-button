from flask import Flask, render_template, request

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/lapor', methods=['GET', 'POST'])
def lapor():
    return render_template('lapor.html')

if __name__ == '__main__':
    app.run(debug=True)
