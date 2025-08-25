# Time-Series Data Handling and API Development
A simple FastAPI, MongoDB backend with a React frontend to load, store, and visualize turbine time-series data.

---

### 1. Clone Repo

```bash
git clone https://github.com/Divyanlr/Time-Series-Data-Handling-and-API-Development----Project.git
cd Time-Series-Data-Handling-and-API-Development----Project
````

---

### 2. Start MongoDB

```bash
cd backend
docker compose up -d
```

* MongoDB runs at `mongodb://root:example@localhost:27017`

---

### 3. Set Up Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

---

### 4. Load Data

#### JSONPlaceholder sample data

```bash
python etl_jsonplaceholder.py
```

#### Turbine CSVs (local or URL)

```bash
# Load one or more CSVs
python load_turbines.py --files ./data/T1.csv ./data/T2.csv

# or from URLs
python load_turbines.py --files https://example.com/T1.csv

# If turbine_id is missing in CSV:
python load_turbines.py --files ./data/T1.csv --turbine T1
```

CSV format:

```csv
timestamp,wind_speed,power,turbine_id
2024-01-01T00:00:00Z,3.2,15.5,T1
```

---

### 5. Run Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit: [http://localhost:5173](http://localhost:5173)

---

## API Quick Test

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/turbines?tid=T1&limit=5"
```

This will:

1. Start MongoDB
2. Run FastAPI
3. Load JSONPlaceholder + turbine CSV data
4. Launch a React UI to visualize it
