from app import app
from models import db, Doctor, User
from werkzeug.security import generate_password_hash

with app.app_context():
    # Reset database
    db.drop_all()
    db.create_all()

    # Seed doctors
    doctors = [
        Doctor(
            name='Dr. Anil Kumar',
            specialization='General Physician',
            bio='10 years experience in family medicine.'
        ),
        Doctor(
            name='Dr. Meera Sharma',
            specialization='Pediatrician',
            bio='Child specialist with gentle approach and 8+ years of experience.'
        ),
        Doctor(
            name='Dr. Rohit Singh',
            specialization='Dermatologist',
            bio='Expert in skin care, acne, and cosmetic treatments.'
        ),
        Doctor(
            name='Dr. Neha Verma',
            specialization='Cardiologist',
            bio='Heart specialist with focus on preventive cardiology.'
        ),
        Doctor(
            name='Dr. Rajesh Patel',
            specialization='Orthopedic Surgeon',
            bio='Specializes in bone, joint, and spine treatments.'
        ),
        Doctor(
            name='Dr. Sneha Iyer',
            specialization='Gynecologist',
            bio='Expert in women’s health and prenatal care.'
        ),
        Doctor(
            name='Dr. Thomas White',
            specialization='Neurologist',
            bio='Treats brain and nervous system disorders.'
        ),
        Doctor(
            name='Dr. Kavita Desai',
            specialization='Dentist',
            bio='Providing painless dental treatments and oral hygiene tips.'
        ),
    ]

    db.session.add_all(doctors)

    # Add a sample user
    sample_user = User(
        name='Test Patient',
        email='patient@example.com',
        password=generate_password_hash('pass123')
    )
    db.session.add(sample_user)

    # Commit everything
    db.session.commit()
    print("✅ Database created and seeded successfully!")
