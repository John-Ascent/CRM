"""Seed the database with sample data for Ascent Building Service."""

from datetime import date
from app import create_app, db
from models import Client, Contact, Building, Job, Invoice


def seed():
    app = create_app()
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        # ── High-Rise Clients ────────────────────────────────────

        c1 = Client(
            name="Downtown Tower Management",
            client_type="high_rise",
            address="500 Main St",
            city="Houston",
            state="TX",
            zip_code="77002",
            phone="(713) 555-0101",
            email="ops@downtowntower.com",
            notes="Premium client. Quarterly window washing contract.",
        )

        c2 = Client(
            name="Skyline Properties Group",
            client_type="high_rise",
            address="1200 Travis St",
            city="Houston",
            state="TX",
            zip_code="77002",
            phone="(713) 555-0202",
            email="facilities@skylineprops.com",
            notes="Manages 3 high-rise buildings downtown.",
        )

        c3 = Client(
            name="Metro Plaza Partners",
            client_type="high_rise",
            address="800 Capitol St",
            city="Houston",
            state="TX",
            zip_code="77002",
            phone="(713) 555-0303",
            email="building@metroplaza.com",
        )

        # ── Big Box Clients ──────────────────────────────────────

        c4 = Client(
            name="Walmart Supercenter #4218",
            client_type="big_box",
            address="9460 W Sam Houston Pkwy S",
            city="Houston",
            state="TX",
            zip_code="77099",
            phone="(281) 555-0401",
            email="store4218@walmart-facilities.com",
            notes="Monthly pressure washing for parking structure and storefront.",
        )

        c5 = Client(
            name="Costco Wholesale - Katy",
            client_type="big_box",
            address="1000 Westgreen Blvd",
            city="Katy",
            state="TX",
            zip_code="77450",
            phone="(281) 555-0501",
            email="katy-ops@costco-facilities.com",
        )

        c6 = Client(
            name="Target Store T-0862",
            client_type="big_box",
            address="4323 San Felipe St",
            city="Houston",
            state="TX",
            zip_code="77027",
            phone="(713) 555-0601",
            email="t0862@target-facilities.com",
            notes="Bi-monthly exterior window cleaning + pressure wash.",
        )

        c7 = Client(
            name="Home Depot #6512",
            client_type="big_box",
            address="5445 West Loop S",
            city="Houston",
            state="TX",
            zip_code="77081",
            phone="(713) 555-0701",
            email="store6512@homedepot-maint.com",
        )

        db.session.add_all([c1, c2, c3, c4, c5, c6, c7])
        db.session.flush()

        # ── Contacts ─────────────────────────────────────────────

        contacts = [
            Contact(client_id=c1.id, name="James Mitchell", title="Property Manager", phone="(713) 555-0111", email="jmitchell@downtowntower.com", is_primary=True),
            Contact(client_id=c1.id, name="Sarah Chen", title="Operations Director", phone="(713) 555-0112", email="schen@downtowntower.com"),
            Contact(client_id=c2.id, name="Robert Garcia", title="Facilities Manager", phone="(713) 555-0211", email="rgarcia@skylineprops.com", is_primary=True),
            Contact(client_id=c3.id, name="Amanda Wilson", title="Building Superintendent", phone="(713) 555-0311", email="awilson@metroplaza.com", is_primary=True),
            Contact(client_id=c4.id, name="Mike Johnson", title="Store Manager", phone="(281) 555-0411", email="mjohnson@walmart.com", is_primary=True),
            Contact(client_id=c5.id, name="Linda Park", title="Facilities Coordinator", phone="(281) 555-0511", email="lpark@costco.com", is_primary=True),
            Contact(client_id=c6.id, name="David Brown", title="Store Director", phone="(713) 555-0611", email="dbrown@target.com", is_primary=True),
            Contact(client_id=c7.id, name="Chris Taylor", title="Maintenance Lead", phone="(713) 555-0711", email="ctaylor@homedepot.com", is_primary=True),
        ]
        db.session.add_all(contacts)

        # ── Buildings ────────────────────────────────────────────

        b1 = Building(client_id=c1.id, name="One Main Tower", address="500 Main St", city="Houston", state="TX", zip_code="77002", floors=36, square_footage=750000, building_type="office_tower")
        b2 = Building(client_id=c2.id, name="Skyline Tower A", address="1200 Travis St", city="Houston", state="TX", zip_code="77002", floors=42, square_footage=920000, building_type="office_tower")
        b3 = Building(client_id=c2.id, name="Skyline Tower B", address="1210 Travis St", city="Houston", state="TX", zip_code="77002", floors=28, square_footage=580000, building_type="office_tower")
        b4 = Building(client_id=c2.id, name="Skyline Hotel", address="1220 Travis St", city="Houston", state="TX", zip_code="77002", floors=22, square_footage=320000, building_type="hotel")
        b5 = Building(client_id=c3.id, name="Metro Plaza", address="800 Capitol St", city="Houston", state="TX", zip_code="77002", floors=30, square_footage=640000, building_type="mixed_use")
        b6 = Building(client_id=c4.id, name="Walmart Supercenter", address="9460 W Sam Houston Pkwy S", city="Houston", state="TX", zip_code="77099", floors=1, square_footage=185000, building_type="retail")
        b7 = Building(client_id=c5.id, name="Costco Warehouse", address="1000 Westgreen Blvd", city="Katy", state="TX", zip_code="77450", floors=1, square_footage=150000, building_type="warehouse")
        b8 = Building(client_id=c6.id, name="Target Store", address="4323 San Felipe St", city="Houston", state="TX", zip_code="77027", floors=2, square_footage=130000, building_type="retail")
        b9 = Building(client_id=c7.id, name="Home Depot Store", address="5445 West Loop S", city="Houston", state="TX", zip_code="77081", floors=1, square_footage=140000, building_type="retail")

        db.session.add_all([b1, b2, b3, b4, b5, b6, b7, b8, b9])
        db.session.flush()

        # ── Jobs ─────────────────────────────────────────────────

        jobs = [
            # Completed jobs
            Job(client_id=c1.id, building_id=b1.id, service_type="window_washing", status="completed",
                scheduled_date=date(2025, 11, 15), completed_date=date(2025, 11, 16),
                crew_lead="Carlos Mendez", crew_size=6, estimated_hours=24, actual_hours=22,
                price=18500.00, notes="Full exterior wash. 36 floors, swing stage."),

            Job(client_id=c2.id, building_id=b2.id, service_type="window_washing", status="completed",
                scheduled_date=date(2025, 12, 1), completed_date=date(2025, 12, 3),
                crew_lead="Carlos Mendez", crew_size=8, estimated_hours=32, actual_hours=34,
                price=28000.00, notes="Full exterior. Extra time due to wind delays."),

            Job(client_id=c4.id, building_id=b6.id, service_type="pressure_washing", status="completed",
                scheduled_date=date(2025, 12, 10), completed_date=date(2025, 12, 10),
                crew_lead="Tony Reeves", crew_size=3, estimated_hours=8, actual_hours=7,
                price=3200.00, notes="Parking lot and storefront pressure wash."),

            Job(client_id=c6.id, building_id=b8.id, service_type="window_washing", status="completed",
                scheduled_date=date(2025, 12, 15), completed_date=date(2025, 12, 15),
                crew_lead="Marcus Bell", crew_size=3, estimated_hours=6, actual_hours=5.5,
                price=2800.00, notes="Exterior storefront windows."),

            Job(client_id=c6.id, building_id=b8.id, service_type="pressure_washing", status="completed",
                scheduled_date=date(2025, 12, 15), completed_date=date(2025, 12, 15),
                crew_lead="Tony Reeves", crew_size=2, estimated_hours=4, actual_hours=4,
                price=1800.00, notes="Sidewalks and loading dock area."),

            # Scheduled / upcoming jobs
            Job(client_id=c1.id, building_id=b1.id, service_type="window_washing", status="scheduled",
                scheduled_date=date(2026, 2, 20),
                crew_lead="Carlos Mendez", crew_size=6, estimated_hours=24,
                price=18500.00, notes="Q1 2026 quarterly wash."),

            Job(client_id=c2.id, building_id=b3.id, service_type="window_washing", status="scheduled",
                scheduled_date=date(2026, 2, 25),
                crew_lead="Carlos Mendez", crew_size=5, estimated_hours=16,
                price=14000.00, notes="Tower B exterior wash."),

            Job(client_id=c3.id, building_id=b5.id, service_type="window_washing", status="in_progress",
                scheduled_date=date(2026, 2, 13),
                crew_lead="Marcus Bell", crew_size=6, estimated_hours=20,
                price=16500.00, notes="Currently in progress - floors 15-30 remaining."),

            Job(client_id=c4.id, building_id=b6.id, service_type="pressure_washing", status="scheduled",
                scheduled_date=date(2026, 3, 1),
                crew_lead="Tony Reeves", crew_size=3, estimated_hours=8,
                price=3200.00, notes="Monthly parking lot wash."),

            Job(client_id=c5.id, building_id=b7.id, service_type="pressure_washing", status="scheduled",
                scheduled_date=date(2026, 3, 5),
                crew_lead="Tony Reeves", crew_size=4, estimated_hours=10,
                price=4500.00, notes="Full exterior pressure wash + loading docks."),

            Job(client_id=c7.id, building_id=b9.id, service_type="window_washing", status="scheduled",
                scheduled_date=date(2026, 3, 10),
                crew_lead="Marcus Bell", crew_size=3, estimated_hours=6,
                price=2500.00),

            Job(client_id=c2.id, building_id=b4.id, service_type="window_washing", status="scheduled",
                scheduled_date=date(2026, 3, 15),
                crew_lead="Carlos Mendez", crew_size=5, estimated_hours=14,
                price=12000.00, notes="Hotel exterior - coordinate with front desk for guest impact."),
        ]
        db.session.add_all(jobs)
        db.session.flush()

        # ── Invoices ─────────────────────────────────────────────

        invoices = [
            Invoice(job_id=jobs[0].id, invoice_number="ASC-1001", amount=18500.00,
                    status="paid", issued_date=date(2025, 11, 18),
                    due_date=date(2025, 12, 18), paid_date=date(2025, 12, 5)),

            Invoice(job_id=jobs[1].id, invoice_number="ASC-1002", amount=28000.00,
                    status="paid", issued_date=date(2025, 12, 5),
                    due_date=date(2026, 1, 5), paid_date=date(2025, 12, 28)),

            Invoice(job_id=jobs[2].id, invoice_number="ASC-1003", amount=3200.00,
                    status="overdue", issued_date=date(2025, 12, 12),
                    due_date=date(2026, 1, 12),
                    notes="Follow up - 30 days past due."),

            Invoice(job_id=jobs[3].id, invoice_number="ASC-1004", amount=2800.00,
                    status="sent", issued_date=date(2025, 12, 17),
                    due_date=date(2026, 1, 17)),

            Invoice(job_id=jobs[4].id, invoice_number="ASC-1005", amount=1800.00,
                    status="sent", issued_date=date(2025, 12, 17),
                    due_date=date(2026, 1, 17)),
        ]
        db.session.add_all(invoices)
        db.session.commit()

        print("Database seeded successfully!")
        print(f"  {Client.query.count()} clients")
        print(f"  {Contact.query.count()} contacts")
        print(f"  {Building.query.count()} buildings")
        print(f"  {Job.query.count()} jobs")
        print(f"  {Invoice.query.count()} invoices")


if __name__ == "__main__":
    seed()
