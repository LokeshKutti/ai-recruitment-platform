"""End-to-end test of the whole hiring flow. Uses a temporary SQLite file and offline AI."""
import os
import tempfile
from io import BytesIO

os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["AI_PROVIDER"] = "offline"

from fastapi.testclient import TestClient  # noqa: E402
from reportlab.pdfgen import canvas  # noqa: E402

from app import config  # noqa: E402
from app.main import app  # noqa: E402

REQUEST = ("We need 2 Assistant Professors in Computer Science with a Master's degree "
           "and 2 years of teaching experience.")


def pdf(*lines):
    buffer = BytesIO()
    page = canvas.Canvas(buffer)
    for i, line in enumerate(lines):
        page.drawString(60, 780 - 18 * i, line)
    page.save()
    return buffer.getvalue()


def test_full_hiring_flow():
    with TestClient(app) as client:
        assert client.get("/api/jobs").status_code == 401
        token = client.post("/api/login", json={"username": config.HR_USERNAME,
                                                "password": config.HR_PASSWORD}).json()["token"]
        hr = {"Authorization": f"Bearer {token}"}

        draft = client.post("/api/assistant", json={"message": REQUEST}, headers=hr).json()["draft"]
        assert (draft["openings"], draft["min_degree"], draft["min_experience"]) == (2, "masters", 2)
        assert draft["title"] == "Assistant Professor"
        job = client.post("/api/jobs", json=draft, headers=hr).json()

        def upload(data, name="cv.pdf"):
            return client.post(f"/api/jobs/{job['id']}/resumes", headers=hr,
                               files={"file": (name, data, "application/pdf")})

        strong = upload(pdf("Asha Kumar", "asha@example.com", "M.Tech Computer Science",
                            "3 years teaching experience",
                            "Skills: Teaching, Research, Data Structures, Algorithms, Communication")).json()
        weak = upload(pdf("Ravi", "Diploma in Commerce", "Worked in retail sales and billing")).json()
        assert strong["screening_result"] == "shortlisted" and strong["score"] >= 90
        assert weak["screening_result"] == "not_shortlisted"
        assert upload(b"hello", "cv.pdf").status_code == 400

        interview = client.post(f"/api/candidates/{strong['id']}/interview", json={}, headers=hr).json()
        link = f"/api/interview/{interview['token']}"
        public = client.get(link).json()
        assert len(public["questions"]) == 5 and "report" not in public

        answers = ["My example: I used teaching and research and the result was good."] * 5
        assert client.post(link, json={"consent": False, "answers": answers}).status_code == 400
        assert client.post(link, json={"consent": True, "answers": answers}).status_code == 200
        assert client.post(link, json={"consent": True, "answers": answers}).status_code == 409

        report = client.get("/api/interviews", headers=hr).json()[0]
        assert 0 <= report["report"]["overall_score"] <= 100 and report["hr_decision"] == "pending"
        decided = client.post(f"/api/interviews/{report['id']}/decision",
                              json={"decision": "approved"}, headers=hr).json()
        assert decided["hr_decision"] == "approved"

        stats = client.get("/api/dashboard", headers=hr).json()
        assert stats["applicants"] == 2 and stats["interviews"]["completed"] == 1
