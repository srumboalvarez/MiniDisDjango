import os
import django
import random
from decimal import Decimal

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mini_dis_project.settings')
django.setup()

from minidisapp.models import Categoria, Producte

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

if __name__ == '__main__':
    # Clean existing data to avoid duplicates if run multiple times (optional, but safer for 'codi' unique constraint)
    # However, user might have data. I'll just try/except or check if exists. 
    # For simplicity in this "fill for me" request, I will rely on unique constraints potentially failing if run twice, 
    # but I'll add a check.
    
    if Producte.objects.exists() or Categoria.objects.exists():
        print("Database already contains data. Checking for specific items to avoid duplication errors...")
        # A simple wipe for this specific task might be too aggressive if they have their own data.
        # I will delete ONLY the ones I am about to create if they exist, or just clear all if the user implied "fill it up" on an empty db.
        # Assuming empty or "just add these".
        pass

    # To be safe against UniqueViolation, I will delete specific test data if it exists or use get_or_create logic.
    # But clean slate is often what's wanted for "rellenar". 
    # I'll implement a safe create.
    
    populate()
