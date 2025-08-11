# Turbit Systems Technical Task

This project delivers two parts with, I mainly focus on a clean React UI and a small FastAPI service backed by MongoDB.

## What I have built

- Docker Compose to run MongoDB locally.
- Python ETL to fetch jsonplaceholder data and store it in MongoDB.
- Python ETL to load both turbine CSV files into a single collection with a clear schema.
- FastAPI with endpoints:
  - `/stats/posts-per-user` to report how many posts each user has.
  - `/stats/comments-per-post` to report how many comments each post has.
  - `/turbines` to retrieve turbine readings filtered by turbine id and date range.
- React app that plots a power curve using Recharts. It includes a turbine switcher and a date range picker.

## How to run

### Backend


cd backend
docker compose up -d

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# load jsonplaceholder data
python etl_jsonplaceholder.py

# load turbine CSVs, use local paths or URLs
python load_turbines.py --files /path/to/Turbine1.csv /path/to/Turbine2.csv
# or with a fixed turbine id if the file has no id column
python load_turbines.py --files /path/to/file.csv --turbine T1

# run API
bash run.sh
```

The API listens on `http://localhost:8000`.

### Frontend

cd frontend
npm install
npm run dev
```

Open the app at the printed dev URL. The chart will request data from the FastAPI. You can adjust the date range and turbine id to see the changes.

## Notes

- I kept the FastAPI surface small and readable, with compact queries and indexed fields.
- The turbine loader accepts both file paths and URLs, normalizes columns from common aliases, and creates a stable schema:
  - `turbine_id` as string
  - `ts` as a real datetime
  - `wind_speed` as float
  - `power` as float
- The React app favors a simple layout, fast feedback, and a clean scatter plot that highlights the shape of the power curve without extra chrome.