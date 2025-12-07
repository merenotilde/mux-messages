from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime, timedelta


app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database connection configuration
# Database connection configuration
DB_HOST = "52.91.34.166"
DB_PORT = "5432"
DB_NAME = "mux"
DB_USER = "postgres"
DB_PASSWORD = "9545"

# Configure SQLAlchemy
app.config['SQLALCHEMY_DATABASE_URI'] = (
    f'postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


class Response(db.Model):
    __tablename__ = 'responses'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    message = db.Column(db.Text, nullable=False)
    avatar = db.Column(db.Text, nullable=False)  # Avatar stored as SVG text
    created_at = db.Column(db.DateTime, default=db.func.current_timestamp())

@app.route('/delete-old-responses', methods=['DELETE'])
def delete_old_responses():
    try:
        # Calculate the cutoff time (messages older than 1 minute)
        cutoff_time = datetime.utcnow() - timedelta(minutes=1)

        # Query and delete old responses using SQLAlchemy
        old_responses = Response.query.filter(Response.created_at < cutoff_time).all()
        for response in old_responses:
            db.session.delete(response)

        db.session.commit()

        return jsonify({"success": True, "deleted_count": len(old_responses)}), 200
    except Exception as e:
        print(f"Error deleting old responses: {e}")
        db.session.rollback()  # Rollback in case of an error
        return jsonify({"error": str(e)}), 500


@app.route("/")
def home():
    return redirect("https://posh.vip/e/mux-333", code=302)


@app.route('/live')
def live():
    return render_template('live.html')

@app.route('/live-submit', methods=['POST'])
def live_submit():
    username = request.form.get('username')
    message = request.form.get('message')
    avatar = request.form.get('avatar')  # Avatar SVG data

    # Insert data into the responses table
    new_response = Response(name=username, message=message, avatar=avatar)
    db.session.add(new_response)
    db.session.commit()

    flash("New Message Added!")
    return redirect(url_for('live'))

@app.route('/get-responses', methods=['GET'])
def get_responses():
    responses = Response.query.all()
    data = [
        {
            "name": response.name,
            "message": response.message,
            "avatar": response.avatar
        }
        for response in responses
    ]
    return {"responses": data}

@app.route('/display')
def display():
    return render_template('display.html')

@app.route('/delete-response/<int:id>', methods=['DELETE'])
def delete_response(id):
    response = Response.query.get(id)
    if response:
        db.session.delete(response)
        db.session.commit()
        return '', 204
    return 'Not Found', 404

if __name__ == '__main__':
    app.run(debug=True)
