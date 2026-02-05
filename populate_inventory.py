import os
import django
import random
from decimal import Decimal

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mini_dis_project.settings')
django.setup()

from minidisapp.models import Categoria, Producte, Magatzem, Client, Albara, LiniaAlbara, StockMagatzem, Empleat

def populate():
    print("Creating categories...")
    
    # Categories using get_or_create to avoid duplicates
    cat_begudes, _ = Categoria.objects.get_or_create(
        nom="Begudes",
        defaults={
            "descripcio": "Aigües, refrescos i sucs",
            "requereix_refrigeracio": False
        }
    )
    
    cat_lactis, _ = Categoria.objects.get_or_create(
        nom="Lactis",
        defaults={
            "descripcio": "Llet, iogurts i formatges",
            "requereix_refrigeracio": True,
            "temperatura_maxima": 4.0
        }
    )
    
    cat_congelats, _ = Categoria.objects.get_or_create(
        nom="Congelats",
        defaults={
            "descripcio": "Verdures, peix i plats preparats",
            "requereix_refrigeracio": True,
            "temperatura_maxima": -18.0
        }
    )
    
    cat_fruita, _ = Categoria.objects.get_or_create(
        nom="Fruita i Verdura",
        defaults={
            "descripcio": "Productes frescos",
            "requereix_refrigeracio": True,
            "temperatura_maxima": 8.0
        }
    )

    print(f"Categories count: {Categoria.objects.count()}")

    print("Creating products...")

    products_data = [
        {
            'codi': 'BEB001',
            'nom': 'Coca-Cola 2L',
            'descripcio': 'Refresc de cola',
            'categoria': cat_begudes,
            'preu_unitari': Decimal('2.45'),
            'unitat_mesura': 'UNITAT',
            'iva': Decimal('0.21'),
            'es_periple': False
        },
        {
            'codi': 'BEB002',
            'nom': 'Aigua Font Vella 1.5L',
            'descripcio': 'Aigua mineral natural',
            'categoria': cat_begudes,
            'preu_unitari': Decimal('0.80'),
            'unitat_mesura': 'UNITAT', 
            'iva': Decimal('0.10'),
            'es_periple': False
        },
        {
            'codi': 'LAC001',
            'nom': 'Llet Pascual Semidesnatada',
            'descripcio': 'Llet de vaca semidesnatada, brick 1L',
            'categoria': cat_lactis,
            'preu_unitari': Decimal('1.20'),
            'unitat_mesura': 'UNITAT',
            'iva': Decimal('0.04'),
            'es_periple': True
        },
        {
            'codi': 'CON001',
            'nom': 'Pizza 4 Formatges',
            'descripcio': 'Pizza congelada Casa Tarradellas',
            'categoria': cat_congelats,
            'preu_unitari': Decimal('3.50'),
            'unitat_mesura': 'UNITAT',
            'iva': Decimal('0.10'),
            'es_periple': True
        },
        {
            'codi': 'FRU001',
            'nom': 'Plàtans',
            'descripcio': 'Plàtan de Canàries',
            'categoria': cat_fruita,
            'preu_unitari': Decimal('1.99'),
            'unitat_mesura': 'KG',
            'iva': Decimal('0.04'),
            'es_periple': True
        }
    ]

    for p_data in products_data:
        # Check if product exists by code
        if not Producte.objects.filter(codi=p_data['codi']).exists():
            Producte.objects.create(**p_data)
            print(f"Created {p_data['nom']}")
        else:
            print(f"Skipped {p_data['nom']} (already exists)")

    print(f"Products count: {Producte.objects.count()}")

    # === NEW: Magatzems ===
    print("Creating warehouses...")
    mag_central, _ = Magatzem.objects.get_or_create(
        nom="Magatzem Central",
        defaults={
            "adreca": "Polígon Industrial Can Roqueta, Sabadell",
            "capacitat_maxima": 10000.00,
            "te_cambra_frio": True,
            "responsable": "Joan Garcia"
        }
    )
    
    mag_nord, _ = Magatzem.objects.get_or_create(
        nom="Magatzem Nord",
        defaults={
            "adreca": "Carrer de la Muntanya, Terrassa",
            "capacitat_maxima": 500.00,
            "te_cambra_frio": False,
            "responsable": "Maria Lopez"
        }
    )
    print(f"Warehouses count: {Magatzem.objects.count()}")

    # === NEW: Clients ===
    print("Creating clients...")
    client1, _ = Client.objects.get_or_create(
        codi_client="CLI001",
        defaults={
            "nom_comercial": "Supermercat Bon Preu",
            "cif": "B12345678",
            "persona_contacte": "Pere Vila",
            "telefon": "937777777",
            "email": "compres@bonpreu.cat",
            "adreca_entrega": "Carrer Major 1, Sabadell",
            "poblacio": "Sabadell",
            "codi_postal": "08201",
            "actiu": True
        }
    )

    client2, _ = Client.objects.get_or_create(
        codi_client="CLI002",
        defaults={
            "nom_comercial": "Restaurant Can Roca",
            "cif": "B87654321",
            "persona_contacte": "Jordi Roca",
            "telefon": "936666666",
            "email": "info@canroca.com",
            "adreca_entrega": "Carrer del Sol 5, Girona",
            "poblacio": "Girona",
            "codi_postal": "17001",
            "actiu": True
        }
    )
    print(f"Clients count: {Client.objects.count()}")

    # === NEW: Stock ===
    print("Creating stock...")
    # Get products for referencing (safe retrieval)
    prod_coca = Producte.objects.filter(codi='BEB001').first()
    prod_aigua = Producte.objects.filter(codi='BEB002').first()
    prod_llet = Producte.objects.filter(codi='LAC001').first()
    
    if prod_coca:
        StockMagatzem.objects.get_or_create(
            producte=prod_coca,
            magatzem=mag_central,
            defaults={'quantitat': 1000, 'ubicacio': 'A-01'}
        )
        StockMagatzem.objects.get_or_create(
            producte=prod_coca,
            magatzem=mag_nord,
            defaults={'quantitat': 200, 'ubicacio': 'N-01'}
        )
    
    if prod_aigua:
        StockMagatzem.objects.get_or_create(
            producte=prod_aigua,
            magatzem=mag_central,
            defaults={'quantitat': 500, 'ubicacio': 'A-02'}
        )
    
    if prod_llet:
        StockMagatzem.objects.get_or_create(
            producte=prod_llet,
            magatzem=mag_central,
            defaults={'quantitat': 50, 'ubicacio': 'F-01'} # Low stock example
        )
    print("Stock created.")

    # === NEW: Albarans ===
    print("Creating sample orders (albarans)...")
    
    # Albara 1: PENDING
    albara1, created1 = Albara.objects.get_or_create(
        numero_albara="COM-2024-001",
        defaults={
            "client": client1,
            "magatzem": mag_central,
            "estat": Albara.Estat.PENDENT
        }
    )
    if created1:
        # Add lines if newly created
        if prod_coca:
            LiniaAlbara.objects.create(
                albara=albara1,
                producte=prod_coca,
                quantitat=10,
                preu_unitari=prod_coca.preu_unitari
            )
        if prod_llet:
             LiniaAlbara.objects.create(
                albara=albara1,
                producte=prod_llet,
                quantitat=5,
                preu_unitari=prod_llet.preu_unitari
            )
        albara1.actualitzar_totals() # Use method from model
        print("Created Albara COM-2024-001")

    # Albara 2: DELIVERED (for stats/history)
    albara2, created2 = Albara.objects.get_or_create(
        numero_albara="COM-2024-002",
        defaults={
            "client": client2,
            "magatzem": mag_central,
            "estat": Albara.Estat.ENTREGAT
        }
    )
    if created2:
        if prod_aigua:
             LiniaAlbara.objects.create(
                albara=albara2,
                producte=prod_aigua,
                quantitat=50,
                preu_unitari=prod_aigua.preu_unitari
            )
        albara2.actualitzar_totals()
        print("Created Albara COM-2024-002")
    
    print(f"Orders count: {Albara.objects.count()}")

    print(f"Orders count: {Albara.objects.count()}")

    # === NEW: Empleats ===
    print("Creating employees...")
    from django.contrib.auth.models import User
    
    # Empleat 1: Preparador at Central
    user_emp1, _ = User.objects.get_or_create(
        username="emp_central",
        defaults={
            "first_name": "Antoni",
            "last_name": "Marti",
            "email": "antoni@dist.com"
        }
    )
    if not user_emp1.check_password("password123"):
        user_emp1.set_password("password123")
        user_emp1.save()

    empleat1, _ = Empleat.objects.get_or_create(
        user=user_emp1,
        defaults={
            "codi_empleat": "EMP010",
            "telefon": "600111222",
            "magatzem_assignat": mag_central,
            "carrec": "Preparador"
        }
    )

    # Empleat 2: Preparador at Nord
    user_emp2, _ = User.objects.get_or_create(
        username="emp_nord",
        defaults={
            "first_name": "Laura",
            "last_name": "Soler",
            "email": "laura@dist.com"
        }
    )
    if not user_emp2.check_password("password123"):
        user_emp2.set_password("password123")
        user_emp2.save()

    empleat2, _ = Empleat.objects.get_or_create(
        user=user_emp2,
        defaults={
            "codi_empleat": "EMP020",
            "telefon": "600333444",
            "magatzem_assignat": mag_nord,
            "carrec": "Preparador"
        }
    )
    print(f"Employees count: {Empleat.objects.count()}")

if __name__ == '__main__':
    # Clean existing data to avoid duplicates if run multiple times (optional, but safer for 'codi' unique constraint)
    # However, user might have data. I'll just try/except or check if exists. 
    # For simplicity in this "fill for me" request, I will rely on unique constraints potentially failing if run twice, 
    # but I'll add a check.
    
    # if Producte.objects.exists() or Categoria.objects.exists():
    #     print("Database already contains data. Checking for specific items to avoid duplication errors...")
    
    populate()
