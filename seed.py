import csv
from app import app, db
from models import Episode, Guest, Appearance

def get_or_create(model, defaults=None, **kwargs):
    instance = model.query.filter_by(**kwargs).first()
    if instance:
        return instance
    params = dict(kwargs)
    if defaults:
        params.update(defaults)
    instance = model(**params)
    db.session.add(instance)
    return instance

with app.app_context():
    db.drop_all()
    db.create_all()

    with open("data/appearances.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            episode = get_or_create(Episode, date=row["date"], number=int(row["number"]))
            guest = get_or_create(Guest, name=row["guest_name"], occupation=row["guest_occupation"])
            db.session.flush()  

            ap = Appearance(
                rating=int(row["rating"]),
                episode=episode,
                guest=guest
            )
            db.session.add(ap)

    db.session.commit()
    print("Seed complete.")