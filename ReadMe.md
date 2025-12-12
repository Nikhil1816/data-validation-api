# Backend Validation Service

This is a minimal FastAPI service that:
- Validates incoming data against a provided schema
- Applies computed fields using simple `{{field}}` templates
- Executes declarative field-level rules
- Uses a depth guard (max 5 iterations) to prevent infinite loops

## Requirements
Install dependencies:

pip install -r requirements.txt


## Running the Server
Start the API:

uvicorn app.main:app --reload --port 8000


## Endpoint
**POST /validate**

Request body contains:
- `schema`
- `rules`
- `data`

Example command:

curl -X POST http://127.0.0.1:8000/validate \
  -H "Content-Type: application/json" \
  -d @samples/valid.json

## Sample Requests
The `samples/` folder contains:
- `valid.json` (passes validation)
- `invalid.json` (fails validation)

## Test Script
A simple script `test_run.py` is included to test both cases.
