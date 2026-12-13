
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    workspaces = db.relationship(
        "Workspace",
        backref="owner",
        lazy=True,
        cascade="all, delete-orphan"
    )


class Workspace(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(
        db.String(150),
        nullable=False
    )

    industry = db.Column(
        db.String(50),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

class Dataset(db.Model):
    __tablename__ = "datasets"

    id = db.Column(db.Integer, primary_key=True)

    filename = db.Column(
        db.String(255),
        nullable=False
    )

    workspace_id = db.Column(
        db.Integer,
        db.ForeignKey("workspace.id"),
        nullable=False
    )

    row_count = db.Column(
        db.Integer,
        default=0
    )

    uploaded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    feedback_items = db.relationship(
        "FeedbackItem",
        backref="dataset",
        lazy=True,
        cascade="all, delete-orphan"
    )


class FeedbackItem(db.Model):
    __tablename__ = "feedback_items"

    id = db.Column(db.Integer, primary_key=True)

    dataset_id = db.Column(
        db.Integer,
        db.ForeignKey("datasets.id"),
        nullable=False
    )

    feedback_text = db.Column(
        db.Text,
        nullable=False
    )

    rating = db.Column(
        db.Float,
        nullable=True
    )

    source = db.Column(
        db.String(100),
        nullable=True
    )

    submitted_at = db.Column(
        db.DateTime,
        nullable=True
    )

    sentiment = db.Column(
        db.String(30),
        nullable=True
    )

    category = db.Column(
        db.String(100),
        nullable=True
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
    

class ProblemStatus(db.Model):
    __tablename__ = "problem_statuses"

    id = db.Column(db.Integer, primary_key=True)
    workspace_id = db.Column(
        db.Integer,
        db.ForeignKey("workspace.id"),
        nullable=False
    )
    category = db.Column(db.String(100), nullable=False)
    status = db.Column(
        db.String(50),
        default="Needs validation",
        nullable=False
    )
    updated_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    __table_args__ = (
        db.UniqueConstraint(
            "workspace_id",
            "category",
            name="unique_workspace_problem"
        ),
    )


class Feature(db.Model):
    __tablename__ = "features"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)

    workspace_id = db.Column(
        db.Integer,
        db.ForeignKey("workspace.id"),
        nullable=False
    )

    reach = db.Column(db.Integer, nullable=False)
    impact = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    effort = db.Column(db.Float, nullable=False)

    rice_score = db.Column(db.Float, nullable=False, default=0)
    priority_rank = db.Column(db.Integer, nullable=True)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class Experiment(db.Model):
    __tablename__ = "experiments"

    id = db.Column(db.Integer, primary_key=True)

    workspace_id = db.Column(
        db.Integer,
        db.ForeignKey("workspace.id"),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)
    hypothesis = db.Column(db.Text, nullable=False)

    success_metric = db.Column(db.String(150), nullable=False)

    baseline_value = db.Column(db.Float, nullable=True)
    target_value = db.Column(db.Float, nullable=True)
    actual_value = db.Column(db.Float, nullable=True)

    status = db.Column(
        db.String(30),
        default="Draft",
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


class ChatMessage(db.Model):
    __tablename__ = "chat_messages"

    id = db.Column(db.Integer, primary_key=True)

    workspace_id = db.Column(
        db.Integer,
        db.ForeignKey("workspace.id"),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )

    role = db.Column(db.String(20), nullable=False)

    content = db.Column(db.Text, nullable=False)

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
