# mock_abha_server/mock_main.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import jwt
import time
import uuid
import json

app = FastAPI()

# --- Mount Static Files ---
app.mount("/static", StaticFiles(directory="static"), name="static")

# --- Mock Server Configuration ---
SECRET_KEY = "mock_secret_key"
ALGORITHM = "HS256"
mock_db = {}  # Stores: {auth_code: {"abha_id": "...", "scope": "..."}}

# --- Pydantic Model for Login Request ---
class LoginRequest(BaseModel):
    abha_id: str
    name: str
    client_id: str
    redirect_uri: str
    state: str
    scope: str

# --- 1. The Authorization Endpoint (Serves the HTML Page) ---
@app.get("/authorize")
async def authorize(request: Request):
    """
    Serves the static HTML login page.
    Query parameters will be handled by the frontend JavaScript.
    """
    return FileResponse('static/authorize.html')

# --- 2. The Login Endpoint (Handles Form Submission) ---
@app.post("/login")
async def login(login_request: LoginRequest):
    """
    Handles the interactive login form submission.
    - Validates the request.
    - Generates an authorization code.
    - Stores the user's ABHA ID and scope.
    - Returns the final redirect URL to the frontend.
    """
    auth_code = str(uuid.uuid4())
    
    # Store the ABHA ID and scope, associated with the new auth code
    mock_db[auth_code] = {
        "abha_id": login_request.abha_id,
        "name": login_request.name,
        "scope": login_request.scope,
        "used": False
    }

    # Construct the redirect URL to send back to the client
    redirect_url = f"{login_request.redirect_uri}?code={auth_code}&state={login_request.state}"
    
    return JSONResponse(content={"redirect_url": redirect_url})

# --- 3. The Token Endpoint (Exchanges Code for Token) ---
@app.post("/token")
async def token(code: str = Form(...)):
    """
    Exchanges an authorization code for a JWT access token.
    It now dynamically creates a token based on the stored ABHA ID.
    """
    if code not in mock_db or mock_db[code]["used"]:
        return JSONResponse(content={"error": "invalid_code"}, status_code=400)

    stored_data = mock_db[code]
    mock_db[code]["used"] = True

    # Dynamically generate the payload from stored data
    payload = {
        "sub": stored_data["abha_id"],
        "name": stored_data["name"],
        "scope": stored_data["scope"],
        "exp": time.time() + (60 * 30),
        "iat": time.time(),
        "iss": "mock_abha_idp"
    }

    access_token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

    return {"access_token": access_token, "token_type": "Bearer"}

# --- 4. FHIR Bundle Receiver Endpoint ---
@app.post("/fhir/bundle", status_code=201)
async def receive_fhir_bundle(request: Request):
    """
    Simulates receiving a FHIR bundle from the main backend.
    Logs it to the console and returns a success message.
    """
    bundle = await request.json()
    print("--- FHIR Bundle Received ---")
    print(json.dumps(bundle, indent=2))
    print("--------------------------")
    
    return {"status": "success", "message": "FHIR Bundle Saved"}
