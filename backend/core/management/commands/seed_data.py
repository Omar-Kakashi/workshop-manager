from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.db import transaction
import random
from apps.users.models import User
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle
from apps.operations.models import (
    Bay, BayType, ServiceCategory, ServiceType, 
    JobCard, JobAssignment, BayAssignment
)

class Command(BaseCommand):
    help = 'Seeds the database with sample data for demonstration'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding data...')
        
        try:
            with transaction.atomic():
                # 1. Create Core Master Data (if not exists)
                self.create_bays()
                self.create_technicians()
                
                # 2. Create Transactional Data
                self.create_customers_and_vehicles()
                self.create_jobs_and_assignments()
                
            self.stdout.write(self.style.SUCCESS('Successfully seeded database'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Failed to seed data: {str(e)}'))

    def create_bays(self):
        # Bay Types
        mechanical, _ = BayType.objects.get_or_create(
            name='Mechanical Lift', 
            defaults={'color': '#3B82F6'}
        )
        electrical, _ = BayType.objects.get_or_create(
            name='Electrical Bay', 
            defaults={'color': '#F59E0B'}
        )
        wash, _ = BayType.objects.get_or_create(
            name='Wash Bay', 
            defaults={'color': '#10B981'}
        )
        
        # Bays
        bays_data = [
            (mechanical, 'Lift 1', 'L1'),
            (mechanical, 'Lift 2', 'L2'),
            (mechanical, 'Lift 3', 'L3'),
            (electrical, 'Elec 1', 'E1'),
            (wash, 'Wash 1', 'W1'),
        ]
        
        for b_type, name, code in bays_data:
            Bay.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'bay_type': b_type,
                    'is_active': True,
                    'out_of_service': False
                }
            )
            
    def create_technicians(self):
        techs = [
            ('tech1@workshop.local', 'John', 'Smith'),
            ('tech2@workshop.local', 'Sarah', 'Connor'),
            ('tech3@workshop.local', 'Mike', 'Ross'),
        ]
        
        for email, first, last in techs:
            if not User.objects.filter(email=email).exists():
                User.objects.create_user(
                    email=email,
                    password='password123',
                    first_name=first,
                    last_name=last,
                    role='technician',
                    is_active=True
                )

    def create_customers_and_vehicles(self):
        if Customer.objects.count() < 5:
            c = Customer.objects.create(
                first_name='Alice', last_name='Wonderland', 
                email='alice@example.com', phone='+1234567890'
            )
            Vehicle.objects.create(
                customer=c, license_plate='ABC-123', 
                make='Toyota', model='Camry', year=2020, vin='TOY123456'
            )
            
            c2 = Customer.objects.create(
                first_name='Bob', last_name='Builder', 
                email='bob@example.com', phone='+1987654321'
            )
            Vehicle.objects.create(
                customer=c2, license_plate='XYZ-999', 
                make='Ford', model='F-150', year=2022, vin='FRD987654'
            )

    def create_jobs_and_assignments(self):
        # Create some categories/types if missing
        cat, _ = ServiceCategory.objects.get_or_create(name='General Service')
        svc_type, _ = ServiceType.objects.get_or_create(
            category=cat, name='Oil Change', defaults={'default_hours': 1.0}
        )
        
        bays = list(Bay.objects.all())
        techs = list(User.objects.filter(role='technician'))
        vehicles = list(Vehicle.objects.all())
        
        if not vehicles or not techs:
            self.stdout.write('Not enough vehicles or techs')
            return

        today = timezone.now().date()
        base_time = timezone.now()

        # Create 3 Active Jobs
        for i in range(3):
            # Job
            vehicle = random.choice(vehicles)
            job = JobCard.objects.create(
                # job_number automatically generated usually
                customer=vehicle.customer,
                vehicle=vehicle,
                status='in_progress',
                priority='medium',
                service_category=cat,
                customer_request='Routine Maintenance',
                estimated_hours=2.0,
                created_by=techs[0]
            )
            
            # Assignment
            start_time = base_time + timedelta(hours=i*2)
            end_time = start_time + timedelta(hours=2)
            
            bay = bays[i % len(bays)]
            tech = techs[i % len(techs)]
            
            # Assign Technician
            JobAssignment.objects.create(
                job=job,
                technician=tech,
                status='in_progress',
                assigned_at=start_time,
                started_at=start_time,
                estimated_hours=2.0,
                assigned_by=techs[0]
            )
            
            # Assign Bay
            BayAssignment.objects.create(
                job=job,
                bay=bay,
                status='active',
                started_at=start_time,
                ended_at=end_time,
                assigned_by=techs[0]
            )
            
            # Mark bay occupied
            bay.current_status = 'occupied'
            bay.current_job = job
            bay.save()
