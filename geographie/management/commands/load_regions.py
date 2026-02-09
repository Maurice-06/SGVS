import csv
from django.core.management.base import BaseCommand
from geographie.models import RegionDemographics


class Command(BaseCommand):
    def handle(self, *args, **options):
        file_path = '../data/regions_demographics - Sheet1.csv'
        
        print(" Importation des régions...")
        
        count = 0
        with open(file_path, 'r', encoding='utf-8') as f:
            # Lire toutes les lignes
            lines = [line.strip() for line in f if line.strip()]
        
        print(f" {len(lines)} lignes lues")
        
        # Traiter chaque ligne
        for i, line in enumerate(lines):
            # Nettoyer les guillemets
            line = line.strip()
            
            # Supprimer les guillemets au début et à la fin si présents
            if line.startswith('"') and line.endswith('"'):
                line = line[1:-1] 
            elif line.endswith('"') and not line.startswith('"'):
                # Cas des lignes avec guillemet seulement à la fin
                line = line[:-1]  
            
            # Séparer par les virgules
            parts = line.split(',')
            
            if i == 0:
                # C'est l'en-tête
                print(f" Colonnes: {parts}")
                continue
            
            # Vérifier qu'on a assez de parties
            if len(parts) >= 6:
                try:
                    # Extraire les valeurs
                    region = parts[0].strip()
                    state = parts[1].strip()
                    city = parts[2].strip()
                    
                    
                    # Convertir les nombres
                    pop_str = parts[3].strip()
                    income_str = parts[4].strip()
                    urban = parts[5].strip() if len(parts) > 5 else 'Unknown'
                    
                    # Nettoyer et convertir
                    pop = int(pop_str.replace(',', '')) if pop_str.replace(',', '').isdigit() else 0
                    income = int(income_str.replace(',', '')) if income_str.replace(',', '').isdigit() else 0
                    
                    # Créer l'enregistrement
                    RegionDemographics.objects.create(
                        region=region,
                        state=state,
                        city=city,
                        population=pop,
                        median_income=income,
                        urbanization_level=urban
                    )
                    
                    count += 1
                    print(f"   {city}, {state} ({region})")
                    
                except Exception as e:
                    print(f"  Erreur ligne {i}: {e} - {line}")
            else:
                print(f"  Ligne {i} ignorée (format incorrect): {line}")
        
        print(f"\n {count} régions importées avec succès!")
