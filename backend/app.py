import json
import os
from functools import wraps
from datetime import datetime

from services.analytics_service import build_dashboard_insights
from flask import Flask, request, jsonify,g
from services.feedback_service import analyze_feedback
from services.ai_service import generate_product_insights, generate_ai_response

from flask import Flask, jsonify, request, g
from flask_cors import CORS
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from werkzeug.security import generate_password_hash, check_password_hash
from services.problem_service import discover_problems
from services.prioritization_service import prioritize_features

from models import Feature

from models import db, User, Workspace, Dataset, FeedbackItem, ProblemStatus, Experiment, ChatMessage

from config import Config

import pandas as pd

from flask import current_app


app = Flask(__name__)

app.config.from_object(Config)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

allowed_origins = os.getenv(
    "FRONTEND_ORIGINS",
    "http://localhost:5173"
).split(",")

allowed_origins = [
    origin.strip()
    for origin in allowed_origins
    if origin.strip()
]

CORS(
    app,
    resources={
        r"/api/*": {
            "origins": allowed_origins
        }
    }
)
os.makedirs(
    os.path.join(app.root_path, "instance"),
    exist_ok=True
)

db.init_app(app)

serializer = URLSafeTimedSerializer(app.config["SECRET_KEY"])


# -------------------------
# AUTHENTICATION HELPER
# -------------------------

def generate_token(user_id):
    return serializer.dumps({"user_id": user_id})


def token_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({
                "error": "Authentication token required"
            }), 401

        token = auth_header.split(" ", 1)[1]

        try:
            data = serializer.loads(token, max_age=86400)
            user = db.session.get(User, data["user_id"])

            if user is None:
                return jsonify({
                    "error": "User not found"
                }), 401

            g.current_user = user

        except SignatureExpired:
            return jsonify({
                "error": "Token expired. Please log in again."
            }), 401

        except (BadSignature, KeyError, TypeError):
            return jsonify({
                "error": "Invalid authentication token"
            }), 401

        return func(*args, **kwargs)

    return wrapper


# -------------------------
# HOME AND HEALTH
# -------------------------

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Welcome to ProductOS AI",
        "status": "running"
    })


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "application": "ProductOS AI"
    })


# -------------------------
# USER REGISTRATION
# -------------------------

@app.route("/api/register", methods=["POST"])
def register():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not name or not email or not password:
        return jsonify({
            "error": "Name, email and password are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    if "@" not in email:
        return jsonify({
            "error": "Enter a valid email address"
        }), 400

    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "error": "Email already registered"
        }), 409

    new_user = User(
        name=name,
        email=email,
        password_hash=generate_password_hash(password)
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "Registration successful",
        "user": {
            "id": new_user.id,
            "name": new_user.name,
            "email": new_user.email
        }
    }), 201


# -------------------------
# USER LOGIN
# -------------------------

@app.route("/api/login", methods=["POST"])
def login():

    data = request.get_json(silent=True) or {}

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(
        user.password_hash, password
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    token = generate_token(user.id)

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "name": user.name,
            "email": user.email
        }
    }), 200


# -------------------------
# GET CURRENT USER
# -------------------------

@app.route("/api/me", methods=["GET"])
@token_required
def get_current_user():

    return jsonify({
        "user": {
            "id": g.current_user.id,
            "name": g.current_user.name,
            "email": g.current_user.email
        }
    })


# -------------------------
# CREATE WORKSPACE
# -------------------------

@app.route("/api/workspaces", methods=["POST"])
@token_required
def create_workspace():

    data = request.get_json(silent=True) or {}

    name = data.get("name", "").strip()
    industry = data.get("industry", "").strip().lower()
    description = data.get("description", "").strip()

    allowed_industries = [
        "edtech",
        "hrtech",
        "fintech"
    ]

    if not name or industry not in allowed_industries:
        return jsonify({
            "error": "Valid workspace name and industry are required",
            "allowed_industries": allowed_industries
        }), 400

    workspace = Workspace(
        name=name,
        industry=industry,
        description=description,
        owner_id=g.current_user.id
    )

    db.session.add(workspace)
    db.session.commit()

    return jsonify({
        "message": "Workspace created successfully",
        "workspace": {
            "id": workspace.id,
            "name": workspace.name,
            "industry": workspace.industry,
            "description": workspace.description
        }
    }), 201


# -------------------------
# GET USER WORKSPACES
# -------------------------

@app.route("/api/workspaces", methods=["GET"])
@token_required
def get_workspaces():

    workspaces = Workspace.query.filter_by(
        owner_id=g.current_user.id
    ).order_by(Workspace.created_at.desc()).all()

    return jsonify({
        "workspaces": [
            {
                "id": workspace.id,
                "name": workspace.name,
                "industry": workspace.industry,
                "description": workspace.description,
                "created_at": workspace.created_at.isoformat()
            }
            for workspace in workspaces
        ]
    })


# -------------------------
# CSV DATASET UPLOAD
# -------------------------

@app.route("/api/datasets/upload", methods=["POST"])
@token_required
def upload_dataset():

    uploaded_file = request.files.get("file")
    workspace_id = request.form.get("workspace_id")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({
            "error": "Please select a CSV file"
        }), 400

    if not uploaded_file.filename.lower().endswith(".csv"):
        return jsonify({
            "error": "Only CSV files are allowed"
        }), 400

    if not workspace_id or not workspace_id.isdigit():
        return jsonify({
            "error": "Valid workspace_id is required"
        }), 400

    workspace = Workspace.query.filter_by(
        id=int(workspace_id),
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({
            "error": "Workspace not found"
        }), 404

    try:

        # Read CSV using Pandas
        df = pd.read_csv(
            uploaded_file.stream,
            dtype=str,
            keep_default_na=False
        )

        # Validate required column
        if "feedback" not in df.columns:
            return jsonify({
                "error": "CSV must contain a 'feedback' column"
            }), 400

        if len(df) > 5000:
            return jsonify({
                "error": "Maximum 5000 feedback rows allowed per upload"
            }), 400

        # Clean feedback text
        df["feedback"] = df["feedback"].str.strip()

        # Remove empty feedback
        df = df[df["feedback"] != ""]

        if df.empty:
            return jsonify({
                "error": "No valid feedback records found"
            }), 400

        # Create dataset record
        dataset = Dataset(
            filename=uploaded_file.filename,
            workspace_id=workspace.id,
            row_count=len(df)
        )

        db.session.add(dataset)
        db.session.flush()

        # Prepare feedback records
        feedback_records = []

        for _, row in df.iterrows():

            rating = None
            submitted_at = None

            if "rating" in df.columns:
                parsed_rating = pd.to_numeric(
                    row["rating"],
                    errors="coerce"
                )

                if pd.notna(parsed_rating):
                    rating = float(parsed_rating)

            if "created_at" in df.columns:
                parsed_date = pd.to_datetime(
                    row["created_at"],
                    errors="coerce",
                    utc=True
                )

                if pd.notna(parsed_date):
                    submitted_at = (
                        parsed_date.tz_convert(None).to_pydatetime()
                    )

            source = None

            if "source" in df.columns and row["source"].strip():
                source = row["source"].strip()[:100]

            feedback_records.append(
                FeedbackItem(
                    dataset_id=dataset.id,
                    feedback_text=row["feedback"],
                    rating=rating,
                    source=source,
                    submitted_at=submitted_at
                )
            )

        db.session.add_all(feedback_records)
        db.session.commit()

        return jsonify({
            "message": "Dataset uploaded successfully",
            "dataset": {
                "id": dataset.id,
                "filename": dataset.filename,
                "workspace_id": dataset.workspace_id,
                "row_count": dataset.row_count
            }
        }), 201

    except (pd.errors.ParserError, UnicodeDecodeError):
        db.session.rollback()

        return jsonify({
            "error": "Invalid or unreadable CSV file"
        }), 400

    except Exception:
        db.session.rollback()
        current_app.logger.exception("Dataset upload failed")

        return jsonify({
            "error": "Dataset processing failed"
        }), 500


# -------------------------
# GET DATASETS
# -------------------------

@app.route("/api/datasets", methods=["GET"])
@token_required
def get_datasets():

    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({
            "error": "workspace_id is required"
        }), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({
            "error": "Workspace not found"
        }), 404

    datasets = Dataset.query.filter_by(
        workspace_id=workspace_id
    ).order_by(Dataset.uploaded_at.desc()).all()

    return jsonify({
        "datasets": [
            {
                "id": item.id,
                "filename": item.filename,
                "row_count": item.row_count,
                "uploaded_at": item.uploaded_at.isoformat()
            }
            for item in datasets
        ]
    })


# -------------------------
# GET CUSTOMER FEEDBACK
# -------------------------

@app.route("/api/feedback", methods=["GET"])
@token_required
def get_feedback():

    workspace_id = request.args.get("workspace_id", type=int)
    dataset_id = request.args.get("dataset_id", type=int)

    if not workspace_id:
        return jsonify({
            "error": "workspace_id is required"
        }), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({
            "error": "Workspace not found"
        }), 404

    query = FeedbackItem.query.join(Dataset).filter(
        Dataset.workspace_id == workspace_id
    )

    if dataset_id:
        query = query.filter(
            FeedbackItem.dataset_id == dataset_id
        )

    feedback_items = query.order_by(
        FeedbackItem.created_at.desc()
    ).limit(100).all()

    return jsonify({
        "total_returned": len(feedback_items),
        "feedback": [
            {
                "id": item.id,
                "dataset_id": item.dataset_id,
                "feedback_text": item.feedback_text,
                "rating": item.rating,
                "source": item.source,
                "submitted_at": (
                    item.submitted_at.isoformat()
                    if item.submitted_at else None
                ),
                "sentiment": item.sentiment,
                "category": item.category
            }
            for item in feedback_items
        ]
    })

@app.route("/api/feedback/analyze", methods=["POST"])
@token_required
def analyze_workspace_feedback():
    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "workspace_id is required"}), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    feedback_records = (
        FeedbackItem.query
        .join(Dataset)
        .filter(Dataset.workspace_id == workspace_id)
        .all()
    )

    results = []

    for item in feedback_records:
        analysis = analyze_feedback(
            item.feedback_text,
            item.rating
        )

        item.sentiment = analysis["sentiment"]
        item.category = analysis["category"]

        results.append({
            "id": item.id,
            "feedback": item.feedback_text,
            "rating": item.rating,
            "sentiment": item.sentiment,
            "category": item.category
        })

    db.session.commit()

    return jsonify({
        "message": "Feedback analysis completed",
        "workspace_id": workspace_id,
        "total_analyzed": len(results),
        "results": results
    }), 200


@app.route("/api/dashboard/insights", methods=["GET"])
@token_required
def dashboard_insights():

    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "workspace_id is required"}), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    feedback_records = (
        FeedbackItem.query
        .join(Dataset)
        .filter(Dataset.workspace_id == workspace_id)
        .all()
    )

    records = [
        {
            "sentiment": item.sentiment,
            "category": item.category
        }
        for item in feedback_records
    ]

    insights = build_dashboard_insights(records)

    return jsonify({
        "workspace_id": workspace_id,
        "insights": insights
    }), 200
    


@app.route("/api/problems", methods=["GET"])
@token_required
def get_problems():

    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "workspace_id is required"}), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    feedback_records = (
        FeedbackItem.query
        .join(Dataset)
        .filter(Dataset.workspace_id == workspace_id)
        .all()
    )

    result = discover_problems(feedback_records)

    for problem in result["problems"]:
        saved_status = ProblemStatus.query.filter_by(
            workspace_id=workspace_id,
            category=problem["category"]
        ).first()

        if saved_status:
            problem["status"] = saved_status.status

    return jsonify({
        "workspace_id": workspace_id,
        **result
    }), 200


@app.route("/api/problems/status", methods=["PUT"])
@token_required
def update_problem_status():

    data = request.get_json() or {}

    workspace_id = data.get("workspace_id")
    category = data.get("category")
    status = data.get("status")

    allowed_statuses = [
        "Needs validation",
        "Under investigation",
        "Validated"
    ]

    if not workspace_id or not category or not status:
        return jsonify({
            "error": "workspace_id, category and status are required"
        }), 400

    if status not in allowed_statuses:
        return jsonify({
            "error": "Invalid problem status"
        }), 400

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    saved_status = ProblemStatus.query.filter_by(
        workspace_id=workspace_id,
        category=category
    ).first()

    if saved_status:
        saved_status.status = status
    else:
        saved_status = ProblemStatus(
            workspace_id=workspace_id,
            category=category,
            status=status
        )
        db.session.add(saved_status)

    db.session.commit()

    return jsonify({
        "message": "Problem status updated successfully",
        "category": category,
        "status": saved_status.status
    }), 200


@app.route("/api/features", methods=["POST"])
@token_required
def create_features():

    data = request.get_json()

    if not data or "features" not in data:
        return jsonify({"error": "Features are required"}), 400

    workspace_id = data.get("workspace_id")

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    try:
        ranked_features = prioritize_features(data["features"])

        saved_features = []

        for item in ranked_features:
            feature = Feature(
                name=item["name"],
                workspace_id=workspace_id,
                reach=item["reach"],
                impact=item["impact"],
                confidence=item["confidence"],
                effort=item["effort"],
                rice_score=item["rice_score"],
                priority_rank=item["priority_rank"]
            )

            db.session.add(feature)
            saved_features.append(feature)

        db.session.commit()

        return jsonify({
            "message": "Features prioritised successfully",
            "features": [
                {
                    "id": f.id,
                    "name": f.name,
                    "rice_score": f.rice_score,
                    "priority_rank": f.priority_rank
                }
                for f in saved_features
            ]
        }), 201

    except (KeyError, TypeError, ValueError) as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        app.logger.exception("Feature prioritisation failed")
        return jsonify({"error": "Unable to save features"}), 500



@app.route("/api/features", methods=["GET"])
@token_required
def get_features():

    workspace_id = request.args.get("workspace_id", type=int)

    workspace = Workspace.query.filter_by(
        id=workspace_id,
        owner_id=g.current_user.id
    ).first()

    if not workspace:
        return jsonify({"error": "Workspace not found"}), 404

    features = Feature.query.filter_by(
        workspace_id=workspace_id
    ).order_by(Feature.priority_rank.asc()).all()

    return jsonify({
        "features": [
            {
                "id": f.id,
                "name": f.name,
                "reach": f.reach,
                "impact": f.impact,
                "confidence": f.confidence,
                "effort": f.effort,
                "rice_score": f.rice_score,
                "priority_rank": f.priority_rank
            }
            for f in features
        ],
        "total_features": len(features)
    }), 200
    

@app.route("/api/experiments", methods=["POST"])
@token_required
def create_experiment():
    data = request.get_json() or {}

    required_fields = [
        "workspace_id",
        "title",
        "hypothesis",
        "success_metric"
    ]

    if any(not data.get(field) for field in required_fields):
        return jsonify({"error": "All required fields must be provided"}), 400

    workspace = db.session.get(Workspace, data["workspace_id"])

    if workspace is None or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Workspace not found"}), 404

    try:
        experiment = Experiment(
            workspace_id=workspace.id,
            title=data["title"].strip(),
            hypothesis=data["hypothesis"].strip(),
            success_metric=data["success_metric"].strip(),
            baseline_value=data.get("baseline_value"),
            target_value=data.get("target_value"),
            status="Draft"
        )

        db.session.add(experiment)
        db.session.commit()

        return jsonify({
            "message": "Experiment created successfully",
            "experiment": {
                "id": experiment.id,
                "title": experiment.title,
                "status": experiment.status
            }
        }), 201

    except (ValueError, TypeError):
        db.session.rollback()
        return jsonify({"error": "Please provide valid numeric metric values"}), 400
    
@app.route("/api/copilot/insights", methods=["GET"])
@token_required
def copilot_insights():
    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "Workspace ID is required"}), 400

    workspace = Workspace.query.get(workspace_id)

    if not workspace or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    feedback_records = (
        FeedbackItem.query
        .join(Dataset)
        .filter(Dataset.workspace_id == workspace_id)
        .all()
    )

    insights = generate_product_insights(feedback_records)

    return jsonify(insights), 200


@app.route("/api/copilot/history", methods=["GET"])
@token_required
def copilot_history():
    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "Workspace ID is required"}), 400

    workspace = db.session.get(Workspace, workspace_id)

    if not workspace or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    messages = ChatMessage.query.filter_by(
        workspace_id=workspace_id,
        user_id=g.current_user.id
    ).order_by(ChatMessage.created_at.asc(), ChatMessage.id.asc()).all()

    history = [
        {
            "id": message.id,
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at.isoformat()
        }
        for message in messages
    ]

    return jsonify({"history": history}), 200


@app.route("/api/copilot/chat", methods=["POST"])
@token_required
def copilot_chat():
    data = request.get_json() or {}

    question = data.get("question", "").strip()
    workspace_id = data.get("workspace_id")

    # Validate input
    if not question:
        return jsonify({"error": "Question is required"}), 400

    if not workspace_id:
        return jsonify({"error": "Workspace ID is required"}), 400

    # Check workspace ownership
    workspace = db.session.get(Workspace, workspace_id)

    if not workspace or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    # Fetch workspace feedback
    feedback_records = (
        FeedbackItem.query
        .join(Dataset)
        .filter(Dataset.workspace_id == workspace_id)
        .all()
    )

    # Generate product insights
    insights = generate_product_insights(feedback_records)

    try:
        # Generate AI response
        answer = generate_ai_response(
            question,
            json.dumps(insights, indent=2)
        )

        # Save user's question
        user_message = ChatMessage(
            workspace_id=workspace_id,
            user_id=g.current_user.id,
            role="user",
            content=question
        )

        # Save AI response
        assistant_message = ChatMessage(
            workspace_id=workspace_id,
            user_id=g.current_user.id,
            role="assistant",
            content=answer
        )

        # Store both messages in SQLite
        db.session.add(user_message)
        db.session.add(assistant_message)
        db.session.commit()

        return jsonify({
            "question": question,
            "answer": answer
        }), 200

    except Exception as error:
        db.session.rollback()
        print("COPILOT ERROR:", str(error))

        return jsonify({
            "error": str(error)
        }), 500



@app.route("/api/experiments/<int:experiment_id>", methods=["PUT"])
@token_required
def update_experiment(experiment_id):
    data = request.get_json()

    experiment = Experiment.query.get(experiment_id)

    if not experiment:
        return jsonify({"error": "Experiment not found"}), 404

    workspace = Workspace.query.get(experiment.workspace_id)

    if not workspace or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Unauthorized"}), 403

    allowed_statuses = ["Draft", "Running", "Completed"]

    status = data.get("status", experiment.status)

    if status not in allowed_statuses:
        return jsonify({"error": "Invalid experiment status"}), 400

    experiment.status = status

    if "actual_value" in data:
        experiment.actual_value = data["actual_value"]

    db.session.commit()

    return jsonify({
        "message": "Experiment updated successfully",
        "experiment": {
            "id": experiment.id,
            "title": experiment.title,
            "status": experiment.status,
            "actual_value": experiment.actual_value
        }
    }), 200


@app.route("/api/experiments", methods=["GET"])
@token_required
def get_experiments():
    workspace_id = request.args.get("workspace_id", type=int)

    if not workspace_id:
        return jsonify({"error": "workspace_id is required"}), 400

    workspace = db.session.get(Workspace, workspace_id)

    if workspace is None or workspace.owner_id != g.current_user.id:
        return jsonify({"error": "Workspace not found"}), 404

    experiments = Experiment.query.filter_by(
        workspace_id=workspace_id
    ).order_by(Experiment.created_at.desc()).all()

    return jsonify({
        "total_experiments": len(experiments),
        "experiments": [
            {
                "id": item.id,
                "title": item.title,
                "hypothesis": item.hypothesis,
                "success_metric": item.success_metric,
                "baseline_value": item.baseline_value,
                "target_value": item.target_value,
                "actual_value": item.actual_value,
                "status": item.status,
                "created_at": item.created_at.isoformat()
            }
            for item in experiments
        ]
    }), 200


# -------------------------
# DATABASE INITIALIZATION
# -------------------------

with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
