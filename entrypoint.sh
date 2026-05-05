alembic upgrade head
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
#python -Xfrozen_modules=off -m debugpy --listen 0.0.0.0:5678 --wait-for-client -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload

