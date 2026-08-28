import os
import sys
import logging
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

from app import create_app

app = create_app()

# Expose 'app' for Vercel serverless function import
application = app

if __name__ == "__main__":
    with app.app_context():
        from app.extensions import db
        db.create_all()

    # Allow seeding via command: python run.py seed
    if len(sys.argv) > 1 and sys.argv[1] == "seed":
        with app.app_context():
            from seed import seed
            seed()
    else:
        app.run(host="0.0.0.0", port=5000, debug=False)
