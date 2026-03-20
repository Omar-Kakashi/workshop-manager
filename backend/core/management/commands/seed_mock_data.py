from django.core.management.base import BaseCommand
from django.utils import timezone
from decimal import Decimal
from faker import Faker
import random

from apps.users.models import User
from apps.customers.models import Customer
from apps.vehicles.models import Vehicle
from apps.operations.models import (
    BayType, Bay, ServiceCategory, ServiceType,
    JobCard, JobAssignment, BayAssignment, JobServiceLine
)
from apps.inventory.models import (
    PartCategory, Supplier, Warehouse, Part, Stock,
    StockMovement, PurchaseOrder, PurchaseOrderItem, StockAlert
)


class Command(BaseCommand):
    help = 'Seed randomized mock data for testing (non-hardcoded).'

    def add_arguments(self, parser):
        parser.add_argument('--seed', type=int, default=None)
        parser.add_argument('--users', type=int, default=6)
        parser.add_argument('--customers', type=int, default=15)
        parser.add_argument('--vehicles', type=int, default=20)
        parser.add_argument('--jobs', type=int, default=10)
        parser.add_argument('--suppliers', type=int, default=5)
        parser.add_argument('--warehouses', type=int, default=2)
        parser.add_argument('--parts', type=int, default=40)
        parser.add_argument('--stock-per-part', type=int, default=1)
        parser.add_argument('--purchase-orders', type=int, default=6)
        parser.add_argument('--login-email', type=str, default=None)
        parser.add_argument('--login-password', type=str, default=None)

    def handle(self, *args, **options):
        faker = Faker()
        seed = options['seed']
        if seed is not None:
            faker.seed_instance(seed)
            random.seed(seed)

        self.stdout.write('Seeding randomized mock data...')

        users = self.create_users(
            faker=faker,
            count=options['users'],
            login_email=options['login_email'],
            login_password=options['login_password']
        )
        categories, service_types = self.create_service_catalog(faker)
        bay_types, bays = self.create_bays(faker)
        customers = self.create_customers(faker, options['customers'])
        vehicles = self.create_vehicles(faker, customers, options['vehicles'])
        jobs = self.create_jobs(
            faker=faker,
            count=options['jobs'],
            vehicles=vehicles,
            customers=customers,
            users=users,
            service_types=service_types,
            bays=bays
        )

        inventory = self.create_inventory(
            faker=faker,
            users=users,
            categories_count=6,
            suppliers_count=options['suppliers'],
            warehouses_count=options['warehouses'],
            parts_count=options['parts'],
            stock_per_part=options['stock_per_part']
        )

        self.create_purchase_orders(
            faker=faker,
            users=users,
            suppliers=inventory['suppliers'],
            warehouses=inventory['warehouses'],
            parts=inventory['parts'],
            count=options['purchase_orders']
        )

        self.create_stock_alerts(inventory['parts'], inventory['stocks'])

        self.stdout.write(self.style.SUCCESS('Mock data seeded successfully.'))

    def create_users(self, faker, count, login_email=None, login_password=None):
        roles = ['owner', 'manager', 'advisor', 'technician', 'accountant', 'qc']
        users = []

        for i in range(max(count, len(roles))):
            role = roles[i] if i < len(roles) else random.choice(roles)
            email = login_email if i == 0 and login_email else faker.unique.email()
            password = login_password if i == 0 and login_password else faker.password(length=12)

            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    'first_name': faker.first_name(),
                    'last_name': faker.last_name(),
                    'role': role,
                    'is_active': True,
                    'is_staff': role in ['owner', 'manager']
                }
            )
            if created:
                user.set_password(password)
                user.save(update_fields=['password'])
                users.append((user, password))
            else:
                users.append((user, None))

        self.stdout.write('Generated user credentials:')
        for user, password in users:
            if password:
                self.stdout.write(f" - {user.email} | {password} | role={user.role}")

        return [u for u, _ in users]

    def create_service_catalog(self, faker):
        categories = []
        service_types = []
        for _ in range(3):
            category = ServiceCategory.objects.create(
                name=faker.unique.word().title() + ' Service',
                name_ar='',
                code=faker.unique.lexify(text='CAT-????').upper(),
                description=faker.sentence()
            )
            categories.append(category)
            for _ in range(3):
                service_types.append(
                    ServiceType.objects.create(
                        category=category,
                        name=faker.unique.word().title(),
                        description=faker.sentence(),
                        default_hours=Decimal(str(round(random.uniform(0.5, 4), 2)))
                    )
                )
        return categories, service_types

    def create_bays(self, faker):
        bay_types = []
        bays = []
        for name in ['Mechanical', 'Electrical', 'Body']:
            bay_type = BayType.objects.create(
                name=f"{name} Bay",
                color=faker.hex_color(),
                code=faker.unique.lexify(text=name[:3].upper() + '-??')
            )
            bay_types.append(bay_type)
            for _ in range(2):
                bay_code = faker.unique.lexify(text='BAY-???').upper()
                bay, _ = Bay.objects.get_or_create(
                    code=bay_code,
                    defaults={
                        'name': f"{name} {faker.unique.random_int(min=1, max=20)}",
                        'bay_type': bay_type,
                        'is_active': True,
                        'out_of_service': False
                    }
                )
                bays.append(bay)
        return bay_types, bays

    def create_customers(self, faker, count):
        customers = []
        for _ in range(count):
            customers.append(
                Customer.objects.create(
                    first_name=faker.first_name(),
                    last_name=faker.last_name(),
                    email=faker.unique.email(),
                    phone=faker.msisdn()[:20],
                    customer_type=random.choice(['individual', 'company'])
                )
            )
        return customers

    def create_vehicles(self, faker, customers, count):
        vehicles = []
        makes = ['Toyota', 'Nissan', 'Honda', 'Ford', 'BMW', 'Mercedes', 'Audi']
        models = ['Camry', 'Corolla', 'Altima', 'Civic', 'F-150', 'X5', 'A4']
        for _ in range(count):
            customer = random.choice(customers)
            vehicles.append(
                Vehicle.objects.create(
                    customer=customer,
                    license_plate=faker.unique.license_plate()[:20],
                    vin=faker.unique.bothify(text='#################'),
                    make=random.choice(makes),
                    model=random.choice(models),
                    year=random.randint(2016, 2025),
                    color=faker.color_name(),
                    current_mileage=random.randint(1000, 200000)
                )
            )
        return vehicles

    def create_jobs(self, faker, count, vehicles, customers, users, service_types, bays):
        jobs = []
        if not vehicles or not users:
            return jobs

        for _ in range(count):
            vehicle = random.choice(vehicles)
            customer = vehicle.customer if vehicle else random.choice(customers)
            created_by = random.choice(users)
            service_type = random.choice(service_types) if service_types else None

            job = JobCard.objects.create(
                vehicle=vehicle,
                customer=customer,
                status=random.choice(['pending', 'in_progress', 'approved', 'waiting_parts']),
                priority=random.choice(['low', 'medium', 'high']),
                service_category=service_type.category if service_type else None,
                service_type=service_type,
                customer_request=faker.sentence(),
                estimated_hours=Decimal(str(round(random.uniform(1, 6), 2))),
                created_by=created_by
            )
            jobs.append(job)

            service_line = JobServiceLine.objects.create(
                job=job,
                service_type=service_type,
                description=faker.sentence(),
                status=random.choice(['pending', 'approved', 'in_progress'])
            )

            technician = random.choice([u for u in users if u.role == 'technician'] or users)
            JobAssignment.objects.create(
                job=job,
                technician=technician,
                service_line=service_line,
                assigned_by=created_by,
                status=random.choice(['assigned', 'in_progress'])
            )

            bay = random.choice(bays) if bays else None
            if bay:
                BayAssignment.objects.create(
                    job=job,
                    bay=bay,
                    assigned_by=created_by,
                    status='active',
                    started_at=timezone.now()
                )

        return jobs

    def create_inventory(self, faker, users, categories_count, suppliers_count, warehouses_count, parts_count, stock_per_part):
        categories = []
        suppliers = []
        warehouses = []
        parts = []
        stocks = []

        for _ in range(categories_count):
            categories.append(
                PartCategory.objects.create(
                    name=faker.unique.word().title(),
                    description=faker.sentence(),
                    sort_order=random.randint(1, 50),
                    icon='box',
                    color=faker.hex_color()
                )
            )

        for _ in range(suppliers_count):
            supplier_code = faker.unique.lexify(text='SUP-????').upper()
            supplier, _ = Supplier.objects.get_or_create(
                code=supplier_code,
                defaults={
                    'name': faker.company(),
                    'contact_person': faker.name(),
                    'email': faker.unique.email(),
                    'phone': faker.msisdn()[:20],
                    'payment_terms': random.choice(['cod', 'net7', 'net15', 'net30', 'net60']),
                    'credit_limit': Decimal(str(random.randint(5000, 50000))),
                    'rating': random.randint(1, 5),
                    'is_preferred': random.choice([True, False])
                }
            )
            suppliers.append(supplier)

        managers = [u for u in users if u.role in ['owner', 'manager']] or users
        for i in range(warehouses_count):
            warehouse_code = f"WH-{faker.unique.random_int(min=1, max=9999)}"
            warehouse, _ = Warehouse.objects.get_or_create(
                code=warehouse_code,
                defaults={
                    'name': f"{faker.city()} Warehouse",
                    'location_description': faker.address(),
                    'manager': random.choice(managers),
                    'is_main': (i == 0)
                }
            )
            warehouses.append(warehouse)

        for _ in range(parts_count):
            cost = Decimal(str(round(random.uniform(5, 250), 2)))
            markup = Decimal(str(round(random.uniform(10, 80), 2)))
            part_number = faker.unique.lexify(text='PRT-????-####').upper()
            part, _ = Part.objects.get_or_create(
                part_number=part_number,
                defaults={
                    'name': faker.word().title(),
                    'description': faker.sentence(),
                    'category': random.choice(categories),
                    'part_type': random.choice(['part', 'fluid', 'accessory', 'consumable']),
                    'cost_price': cost,
                    'markup_percentage': markup,
                    'selling_price': cost * (1 + (markup / 100)),
                    'minimum_stock_level': Decimal(str(random.randint(5, 20))),
                    'reorder_quantity': Decimal(str(random.randint(10, 50))),
                    'default_supplier': random.choice(suppliers)
                }
            )
            parts.append(part)

            for _ in range(stock_per_part):
                warehouse = random.choice(warehouses)
                quantity = Decimal(str(random.randint(0, 50)))
                stock, _ = Stock.objects.get_or_create(
                    part=part,
                    warehouse=warehouse,
                    defaults={
                        'quantity_on_hand': quantity,
                        'quantity_reserved': Decimal('0'),
                        'quantity_on_order': Decimal('0'),
                        'bin_location': faker.lexify(text='A-??-??')
                    }
                )
                stocks.append(stock)

                StockMovement.objects.create(
                    part=part,
                    warehouse=warehouse,
                    movement_type='purchase',
                    quantity=quantity,
                    unit_cost=cost,
                    performed_by=random.choice(users),
                    balance_after=quantity
                )

        return {
            'categories': categories,
            'suppliers': suppliers,
            'warehouses': warehouses,
            'parts': parts,
            'stocks': stocks
        }

    def create_purchase_orders(self, faker, users, suppliers, warehouses, parts, count):
        if not suppliers or not warehouses or not parts:
            return

        for i in range(count):
            supplier = random.choice(suppliers)
            warehouse = random.choice(warehouses)
            po_number = f"PO-{timezone.now().year}-{faker.unique.random_int(min=1000, max=9999)}"
            po, _ = PurchaseOrder.objects.get_or_create(
                po_number=po_number,
                defaults={
                    'supplier': supplier,
                    'warehouse': warehouse,
                    'status': random.choice(['draft', 'sent', 'confirmed']),
                    'order_date': timezone.now().date(),
                    'created_by': random.choice(users)
                }
            )

            for _ in range(random.randint(1, 4)):
                part = random.choice(parts)
                qty = Decimal(str(random.randint(5, 30)))
                unit_price = part.cost_price
                PurchaseOrderItem.objects.create(
                    purchase_order=po,
                    part=part,
                    quantity_ordered=qty,
                    quantity_received=Decimal('0'),
                    unit_price=unit_price
                )

            po.calculate_totals()

    def create_stock_alerts(self, parts, stocks):
        for stock in stocks:
            if stock.part.minimum_stock_level and stock.quantity_on_hand < stock.part.minimum_stock_level:
                StockAlert.objects.create(
                    part=stock.part,
                    warehouse=stock.warehouse,
                    alert_type='low_stock',
                    current_quantity=stock.quantity_on_hand,
                    minimum_quantity=stock.part.minimum_stock_level
                )
