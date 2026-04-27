from flask import Flask, render_template

app = Flask(__name__)


@app.route('/')
@app.route("/main_page")
def main_page():
    return render_template("main_page.html", title="Ucollections")


if __name__ == "__main__":
    app.run(port=8080, host="127.0.0.1")
