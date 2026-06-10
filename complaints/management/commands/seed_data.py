"""
Management command to seed initial data:
  python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from complaints.models import Category

User = get_user_model()

CATEGORIES = [
    {"name": "Road & Infrastructure", "icon": "🛣️", "department": "Public Works", "sla_days": 7},
    {"name": "Water Supply", "icon": "💧", "department": "Water Department", "sla_days": 3},
    {"name": "Electricity", "icon": "⚡", "department": "Electricity Board", "sla_days": 2},
    {"name": "Garbage & Sanitation", "icon": "🗑️", "department": "Sanitation", "sla_days": 2},
    {"name": "Drainage & Sewage", "icon": "🌊", "department": "Drainage Dept", "sla_days": 5},
    {"name": "Street Lighting", "icon": "💡", "department": "Electricity Board", "sla_days": 3},
    {"name": "Parks & Gardens", "icon": "🌳", "department": "Horticulture", "sla_days": 10},
    {"name": "Noise Pollution", "icon": "📢", "department": "Environment", "sla_days": 5},
    {"name": "Encroachment", "icon": "🚧", "department": "Town Planning", "sla_days": 14},
    {"name": "Animal Menace", "icon": "🐕", "department": "Animal Welfare", "sla_days": 3},
    {"name": "Fire Hazard", "icon": "🔥", "department": "Fire Dept", "sla_days": 1},
    {"name": "Other", "icon": "📋", "department": "General Admin", "sla_days": 10},
]


class Command(BaseCommand):
    help = 'Seed initial categories and demo users'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding data...')

        # Categories
        for cat_data in CATEGORIES:
            obj, created = Category.objects.get_or_create(
                name=cat_data['name'],
                defaults=cat_data
            )
            if created:
                self.stdout.write(f'  ✓ Category: {obj.name}')

        # Admin user
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin', email='admin@municipal.gov.in',
                password='admin123', role='admin',
                first_name='Admin', last_name='User'
            )
            self.stdout.write('  ✓ Admin user: admin / admin123')

        # Officer
        if not User.objects.filter(username='officer1').exists():
            User.objects.create_user(
                username='officer1', email='officer1@municipal.gov.in',
                password='officer123', role='officer',
                first_name='Ravi', last_name='Sharma',
                ward_number='W-01', phone='9876543210', is_verified=True
            )
            self.stdout.write('  ✓ Officer: officer1 / officer123')

        # Citizen
        if not User.objects.filter(username='citizen1').exists():
            User.objects.create_user(
                username='citizen1', email='citizen1@gmail.com',
                password='citizen123', role='citizen',
                first_name='Priya', last_name='Verma',
                ward_number='W-05', phone='9123456789',
                address='123, MG Road, Ludhiana'
            )
            self.stdout.write('  ✓ Citizen: citizen1 / citizen123')

        self.stdout.write(self.style.SUCCESS('\n✅ Seed complete!'))
        self.stdout.write('\nDemo credentials:')
        self.stdout.write('  Admin:   admin / admin123')
        self.stdout.write('  Officer: officer1 / officer123')
        self.stdout.write('  Citizen: citizen1 / citizen123')
