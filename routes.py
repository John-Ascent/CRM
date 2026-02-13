from datetime import date, datetime, timezone
from flask import render_template, request, redirect, url_for, flash
from app import db
from models import Client, Contact, Building, Job, Invoice


def register_routes(app):
    # ─── Dashboard ───────────────────────────────────────────────

    @app.route("/")
    def dashboard():
        total_clients = Client.query.filter_by(active=True).count()
        total_jobs = Job.query.count()
        active_jobs = Job.query.filter(Job.status.in_(["scheduled", "in_progress"])).count()
        completed_jobs = Job.query.filter_by(status="completed").count()

        revenue_paid = (
            db.session.query(db.func.sum(Invoice.amount))
            .filter_by(status="paid")
            .scalar()
            or 0
        )
        outstanding = (
            db.session.query(db.func.sum(Invoice.amount))
            .filter(Invoice.status.in_(["sent", "overdue"]))
            .scalar()
            or 0
        )

        upcoming_jobs = (
            Job.query.filter(Job.status.in_(["scheduled", "in_progress"]))
            .order_by(Job.scheduled_date.asc())
            .limit(10)
            .all()
        )

        overdue_invoices = (
            Invoice.query.filter_by(status="overdue")
            .order_by(Invoice.due_date.asc())
            .all()
        )

        recent_clients = (
            Client.query.order_by(Client.created_at.desc()).limit(5).all()
        )

        return render_template(
            "dashboard.html",
            total_clients=total_clients,
            total_jobs=total_jobs,
            active_jobs=active_jobs,
            completed_jobs=completed_jobs,
            revenue_paid=revenue_paid,
            outstanding=outstanding,
            upcoming_jobs=upcoming_jobs,
            overdue_invoices=overdue_invoices,
            recent_clients=recent_clients,
        )

    # ─── Clients ─────────────────────────────────────────────────

    @app.route("/clients")
    def clients_list():
        filter_type = request.args.get("type", "all")
        query = Client.query
        if filter_type == "high_rise":
            query = query.filter_by(client_type="high_rise")
        elif filter_type == "big_box":
            query = query.filter_by(client_type="big_box")
        clients = query.order_by(Client.name).all()
        return render_template("clients/list.html", clients=clients, filter_type=filter_type)

    @app.route("/clients/new", methods=["GET", "POST"])
    def client_new():
        if request.method == "POST":
            client = Client(
                name=request.form["name"],
                client_type=request.form["client_type"],
                address=request.form.get("address"),
                city=request.form.get("city"),
                state=request.form.get("state", "TX"),
                zip_code=request.form.get("zip_code"),
                phone=request.form.get("phone"),
                email=request.form.get("email"),
                notes=request.form.get("notes"),
            )
            db.session.add(client)
            db.session.commit()
            flash(f"Client '{client.name}' created.", "success")
            return redirect(url_for("client_detail", client_id=client.id))
        return render_template("clients/form.html", client=None)

    @app.route("/clients/<int:client_id>")
    def client_detail(client_id):
        client = Client.query.get_or_404(client_id)
        return render_template("clients/detail.html", client=client)

    @app.route("/clients/<int:client_id>/edit", methods=["GET", "POST"])
    def client_edit(client_id):
        client = Client.query.get_or_404(client_id)
        if request.method == "POST":
            client.name = request.form["name"]
            client.client_type = request.form["client_type"]
            client.address = request.form.get("address")
            client.city = request.form.get("city")
            client.state = request.form.get("state", "TX")
            client.zip_code = request.form.get("zip_code")
            client.phone = request.form.get("phone")
            client.email = request.form.get("email")
            client.notes = request.form.get("notes")
            client.active = "active" in request.form
            db.session.commit()
            flash(f"Client '{client.name}' updated.", "success")
            return redirect(url_for("client_detail", client_id=client.id))
        return render_template("clients/form.html", client=client)

    @app.route("/clients/<int:client_id>/delete", methods=["POST"])
    def client_delete(client_id):
        client = Client.query.get_or_404(client_id)
        name = client.name
        db.session.delete(client)
        db.session.commit()
        flash(f"Client '{name}' deleted.", "success")
        return redirect(url_for("clients_list"))

    # ─── Contacts ────────────────────────────────────────────────

    @app.route("/clients/<int:client_id>/contacts/new", methods=["GET", "POST"])
    def contact_new(client_id):
        client = Client.query.get_or_404(client_id)
        if request.method == "POST":
            contact = Contact(
                client_id=client.id,
                name=request.form["name"],
                title=request.form.get("title"),
                phone=request.form.get("phone"),
                email=request.form.get("email"),
                is_primary="is_primary" in request.form,
            )
            db.session.add(contact)
            db.session.commit()
            flash(f"Contact '{contact.name}' added.", "success")
            return redirect(url_for("client_detail", client_id=client.id))
        return render_template("contacts/form.html", client=client, contact=None)

    @app.route("/contacts/<int:contact_id>/edit", methods=["GET", "POST"])
    def contact_edit(contact_id):
        contact = Contact.query.get_or_404(contact_id)
        if request.method == "POST":
            contact.name = request.form["name"]
            contact.title = request.form.get("title")
            contact.phone = request.form.get("phone")
            contact.email = request.form.get("email")
            contact.is_primary = "is_primary" in request.form
            db.session.commit()
            flash(f"Contact '{contact.name}' updated.", "success")
            return redirect(url_for("client_detail", client_id=contact.client_id))
        return render_template("contacts/form.html", client=contact.client, contact=contact)

    @app.route("/contacts/<int:contact_id>/delete", methods=["POST"])
    def contact_delete(contact_id):
        contact = Contact.query.get_or_404(contact_id)
        client_id = contact.client_id
        db.session.delete(contact)
        db.session.commit()
        flash("Contact deleted.", "success")
        return redirect(url_for("client_detail", client_id=client_id))

    # ─── Buildings ───────────────────────────────────────────────

    @app.route("/clients/<int:client_id>/buildings/new", methods=["GET", "POST"])
    def building_new(client_id):
        client = Client.query.get_or_404(client_id)
        if request.method == "POST":
            building = Building(
                client_id=client.id,
                name=request.form["name"],
                address=request.form.get("address"),
                city=request.form.get("city"),
                state=request.form.get("state", "TX"),
                zip_code=request.form.get("zip_code"),
                floors=int(request.form["floors"]) if request.form.get("floors") else None,
                square_footage=int(request.form["square_footage"]) if request.form.get("square_footage") else None,
                building_type=request.form.get("building_type"),
                notes=request.form.get("notes"),
            )
            db.session.add(building)
            db.session.commit()
            flash(f"Building '{building.name}' added.", "success")
            return redirect(url_for("client_detail", client_id=client.id))
        return render_template("buildings/form.html", client=client, building=None)

    @app.route("/buildings/<int:building_id>/edit", methods=["GET", "POST"])
    def building_edit(building_id):
        building = Building.query.get_or_404(building_id)
        if request.method == "POST":
            building.name = request.form["name"]
            building.address = request.form.get("address")
            building.city = request.form.get("city")
            building.state = request.form.get("state", "TX")
            building.zip_code = request.form.get("zip_code")
            building.floors = int(request.form["floors"]) if request.form.get("floors") else None
            building.square_footage = int(request.form["square_footage"]) if request.form.get("square_footage") else None
            building.building_type = request.form.get("building_type")
            building.notes = request.form.get("notes")
            db.session.commit()
            flash(f"Building '{building.name}' updated.", "success")
            return redirect(url_for("client_detail", client_id=building.client_id))
        return render_template("buildings/form.html", client=building.client, building=building)

    @app.route("/buildings/<int:building_id>/delete", methods=["POST"])
    def building_delete(building_id):
        building = Building.query.get_or_404(building_id)
        client_id = building.client_id
        db.session.delete(building)
        db.session.commit()
        flash("Building deleted.", "success")
        return redirect(url_for("client_detail", client_id=client_id))

    # ─── Jobs / Work Orders ──────────────────────────────────────

    @app.route("/jobs")
    def jobs_list():
        filter_status = request.args.get("status", "all")
        filter_service = request.args.get("service", "all")
        query = Job.query
        if filter_status != "all":
            query = query.filter_by(status=filter_status)
        if filter_service != "all":
            query = query.filter_by(service_type=filter_service)
        jobs = query.order_by(Job.scheduled_date.desc()).all()
        return render_template(
            "jobs/list.html", jobs=jobs, filter_status=filter_status, filter_service=filter_service
        )

    @app.route("/jobs/new", methods=["GET", "POST"])
    def job_new():
        clients = Client.query.filter_by(active=True).order_by(Client.name).all()
        buildings = Building.query.order_by(Building.name).all()
        if request.method == "POST":
            job = Job(
                client_id=int(request.form["client_id"]),
                building_id=int(request.form["building_id"]) if request.form.get("building_id") else None,
                service_type=request.form["service_type"],
                status=request.form.get("status", "scheduled"),
                scheduled_date=_parse_date(request.form.get("scheduled_date")),
                completed_date=_parse_date(request.form.get("completed_date")),
                crew_lead=request.form.get("crew_lead"),
                crew_size=int(request.form["crew_size"]) if request.form.get("crew_size") else None,
                estimated_hours=float(request.form["estimated_hours"]) if request.form.get("estimated_hours") else None,
                actual_hours=float(request.form["actual_hours"]) if request.form.get("actual_hours") else None,
                price=float(request.form["price"]) if request.form.get("price") else None,
                notes=request.form.get("notes"),
            )
            db.session.add(job)
            db.session.commit()
            flash("Job created.", "success")
            return redirect(url_for("job_detail", job_id=job.id))
        return render_template("jobs/form.html", job=None, clients=clients, buildings=buildings)

    @app.route("/jobs/<int:job_id>")
    def job_detail(job_id):
        job = Job.query.get_or_404(job_id)
        return render_template("jobs/detail.html", job=job)

    @app.route("/jobs/<int:job_id>/edit", methods=["GET", "POST"])
    def job_edit(job_id):
        job = Job.query.get_or_404(job_id)
        clients = Client.query.filter_by(active=True).order_by(Client.name).all()
        buildings = Building.query.order_by(Building.name).all()
        if request.method == "POST":
            job.client_id = int(request.form["client_id"])
            job.building_id = int(request.form["building_id"]) if request.form.get("building_id") else None
            job.service_type = request.form["service_type"]
            job.status = request.form.get("status", "scheduled")
            job.scheduled_date = _parse_date(request.form.get("scheduled_date"))
            job.completed_date = _parse_date(request.form.get("completed_date"))
            job.crew_lead = request.form.get("crew_lead")
            job.crew_size = int(request.form["crew_size"]) if request.form.get("crew_size") else None
            job.estimated_hours = float(request.form["estimated_hours"]) if request.form.get("estimated_hours") else None
            job.actual_hours = float(request.form["actual_hours"]) if request.form.get("actual_hours") else None
            job.price = float(request.form["price"]) if request.form.get("price") else None
            job.notes = request.form.get("notes")
            db.session.commit()
            flash("Job updated.", "success")
            return redirect(url_for("job_detail", job_id=job.id))
        return render_template("jobs/form.html", job=job, clients=clients, buildings=buildings)

    @app.route("/jobs/<int:job_id>/delete", methods=["POST"])
    def job_delete(job_id):
        job = Job.query.get_or_404(job_id)
        db.session.delete(job)
        db.session.commit()
        flash("Job deleted.", "success")
        return redirect(url_for("jobs_list"))

    # ─── Invoices ────────────────────────────────────────────────

    @app.route("/invoices")
    def invoices_list():
        filter_status = request.args.get("status", "all")
        query = Invoice.query
        if filter_status != "all":
            query = query.filter_by(status=filter_status)
        invoices = query.order_by(Invoice.created_at.desc()).all()
        return render_template("invoices/list.html", invoices=invoices, filter_status=filter_status)

    @app.route("/invoices/new", methods=["GET", "POST"])
    def invoice_new():
        jobs = Job.query.filter_by(status="completed").order_by(Job.completed_date.desc()).all()
        if request.method == "POST":
            invoice = Invoice(
                job_id=int(request.form["job_id"]),
                invoice_number=request.form["invoice_number"],
                amount=float(request.form["amount"]),
                status=request.form.get("status", "draft"),
                issued_date=_parse_date(request.form.get("issued_date")),
                due_date=_parse_date(request.form.get("due_date")),
                paid_date=_parse_date(request.form.get("paid_date")),
                notes=request.form.get("notes"),
            )
            db.session.add(invoice)
            db.session.commit()
            flash(f"Invoice {invoice.invoice_number} created.", "success")
            return redirect(url_for("invoice_detail", invoice_id=invoice.id))
        next_num = f"ASC-{Invoice.query.count() + 1001:04d}"
        return render_template("invoices/form.html", invoice=None, jobs=jobs, next_num=next_num)

    @app.route("/invoices/<int:invoice_id>")
    def invoice_detail(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        return render_template("invoices/detail.html", invoice=invoice)

    @app.route("/invoices/<int:invoice_id>/edit", methods=["GET", "POST"])
    def invoice_edit(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        jobs = Job.query.filter_by(status="completed").order_by(Job.completed_date.desc()).all()
        if request.method == "POST":
            invoice.job_id = int(request.form["job_id"])
            invoice.invoice_number = request.form["invoice_number"]
            invoice.amount = float(request.form["amount"])
            invoice.status = request.form.get("status", "draft")
            invoice.issued_date = _parse_date(request.form.get("issued_date"))
            invoice.due_date = _parse_date(request.form.get("due_date"))
            invoice.paid_date = _parse_date(request.form.get("paid_date"))
            invoice.notes = request.form.get("notes")
            db.session.commit()
            flash(f"Invoice {invoice.invoice_number} updated.", "success")
            return redirect(url_for("invoice_detail", invoice_id=invoice.id))
        return render_template("invoices/form.html", invoice=invoice, jobs=jobs, next_num=None)

    @app.route("/invoices/<int:invoice_id>/delete", methods=["POST"])
    def invoice_delete(invoice_id):
        invoice = Invoice.query.get_or_404(invoice_id)
        db.session.delete(invoice)
        db.session.commit()
        flash("Invoice deleted.", "success")
        return redirect(url_for("invoices_list"))

    # ─── API: buildings for a client (used by JS) ────────────────

    @app.route("/api/clients/<int:client_id>/buildings")
    def api_client_buildings(client_id):
        buildings = Building.query.filter_by(client_id=client_id).order_by(Building.name).all()
        return [{"id": b.id, "name": b.name} for b in buildings]


def _parse_date(val):
    if not val:
        return None
    return datetime.strptime(val, "%Y-%m-%d").date()
