from datetime import datetime, timezone
from app import db


class Client(db.Model):
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    client_type = db.Column(
        db.String(50), nullable=False
    )  # "high_rise" or "big_box"
    address = db.Column(db.String(300))
    city = db.Column(db.String(100))
    state = db.Column(db.String(2), default="TX")
    zip_code = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(200))
    notes = db.Column(db.Text)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    contacts = db.relationship("Contact", backref="client", lazy=True, cascade="all, delete-orphan")
    buildings = db.relationship("Building", backref="client", lazy=True, cascade="all, delete-orphan")
    jobs = db.relationship("Job", backref="client", lazy=True, cascade="all, delete-orphan")

    @property
    def client_type_display(self):
        return "High-Rise" if self.client_type == "high_rise" else "Big Box"


class Contact(db.Model):
    __tablename__ = "contacts"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    title = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    email = db.Column(db.String(200))
    is_primary = db.Column(db.Boolean, default=False)


class Building(db.Model):
    __tablename__ = "buildings"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(300))
    city = db.Column(db.String(100))
    state = db.Column(db.String(2), default="TX")
    zip_code = db.Column(db.String(10))
    floors = db.Column(db.Integer)
    square_footage = db.Column(db.Integer)
    building_type = db.Column(db.String(50))  # "office_tower", "retail", "warehouse", etc.
    notes = db.Column(db.Text)

    jobs = db.relationship("Job", backref="building", lazy=True)

    @property
    def building_type_display(self):
        labels = {
            "office_tower": "Office Tower",
            "retail": "Retail",
            "warehouse": "Warehouse",
            "medical": "Medical",
            "hotel": "Hotel",
            "mixed_use": "Mixed Use",
            "other": "Other",
        }
        return labels.get(self.building_type, self.building_type or "N/A")


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    client_id = db.Column(db.Integer, db.ForeignKey("clients.id"), nullable=False)
    building_id = db.Column(db.Integer, db.ForeignKey("buildings.id"), nullable=True)
    service_type = db.Column(
        db.String(50), nullable=False
    )  # "window_washing", "pressure_washing"
    status = db.Column(
        db.String(30), default="scheduled"
    )  # scheduled, in_progress, completed, cancelled
    scheduled_date = db.Column(db.Date)
    completed_date = db.Column(db.Date)
    crew_lead = db.Column(db.String(100))
    crew_size = db.Column(db.Integer)
    estimated_hours = db.Column(db.Float)
    actual_hours = db.Column(db.Float)
    price = db.Column(db.Float)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    invoice = db.relationship("Invoice", backref="job", uselist=False)

    @property
    def service_type_display(self):
        return (
            "Window Washing"
            if self.service_type == "window_washing"
            else "Pressure Washing"
        )

    @property
    def status_display(self):
        labels = {
            "scheduled": "Scheduled",
            "in_progress": "In Progress",
            "completed": "Completed",
            "cancelled": "Cancelled",
        }
        return labels.get(self.status, self.status)

    @property
    def status_color(self):
        colors = {
            "scheduled": "primary",
            "in_progress": "warning",
            "completed": "success",
            "cancelled": "secondary",
        }
        return colors.get(self.status, "secondary")


class Invoice(db.Model):
    __tablename__ = "invoices"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id"), nullable=False)
    invoice_number = db.Column(db.String(50), unique=True, nullable=False)
    amount = db.Column(db.Float, nullable=False)
    status = db.Column(
        db.String(30), default="draft"
    )  # draft, sent, paid, overdue
    issued_date = db.Column(db.Date)
    due_date = db.Column(db.Date)
    paid_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    @property
    def status_display(self):
        labels = {
            "draft": "Draft",
            "sent": "Sent",
            "paid": "Paid",
            "overdue": "Overdue",
        }
        return labels.get(self.status, self.status)

    @property
    def status_color(self):
        colors = {
            "draft": "secondary",
            "sent": "primary",
            "paid": "success",
            "overdue": "danger",
        }
        return colors.get(self.status, "secondary")
