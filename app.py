from flask import Flask, request, jsonify
from flask_migrate import Migrate
from models import db, Episode, Guest, Appearance
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)



@app.get("/episodes")
def get_episodes():
    episodes = Episode.query.all()
    return jsonify([e.to_dict(only=("id", "date", "number")) for e in episodes])

@app.get("/episodes/<int:id>")
def get_episode(id):
    episode = Episode.query.get(id)
    if not episode:
        return jsonify({"error": "Episode not found"}), 404
    return jsonify(episode.to_dict(
        only=("id", "date", "number"),
        include={
            "appearances": {
                "only": ("id", "rating", "guest_id", "episode_id"),
                "include": {
                    "guest": {"only": ("id", "name", "occupation")}
                }
            }
        }
    ))

@app.get("/guests")
def get_guests():
    guests = Guest.query.all()
    return jsonify([g.to_dict(only=("id", "name", "occupation")) for g in guests])

@app.post("/appearances")
def create_appearance():
    data = request.get_json() or {}
    rating = data.get("rating")
    episode_id = data.get("episode_id")
    guest_id = data.get("guest_id")

    
    if rating is None or episode_id is None or guest_id is None:
        return jsonify({"errors": ["validation errors"]}), 400

    episode = Episode.query.get(episode_id)
    guest = Guest.query.get(guest_id)
    if not episode or not guest:
        return jsonify({"errors": ["validation errors"]}), 400

    try:
        ap = Appearance(rating=rating, episode=episode, guest=guest)
        db.session.add(ap)
        db.session.commit()
    except ValueError:
        db.session.rollback()
        return jsonify({"errors": ["validation errors"]}), 400

    
    payload = {
        "id": ap.id,
        "rating": ap.rating,
        "guest_id": ap.guest_id,
        "episode_id": ap.episode_id,
        "episode": episode.to_dict(only=("id", "date", "number")),
        "guest": guest.to_dict(only=("id", "name", "occupation")),
    }
    return jsonify(payload), 201

@app.delete("/appearances/<int:id>")
def delete_appearance(id):
    ap = Appearance.query.get(id)
    if not ap:
        return jsonify({"error": "Appearance not found"}), 404

    db.session.delete(ap)
    db.session.commit()
    return jsonify({"message": "Appearance deleted"}), 200

if __name__ == "__main__":
    app.run(debug=True)