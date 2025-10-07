#!/usr/bin/env python3
"""
Mock Data Generator for TalkGuest ETL Testing
============================================
Generates realistic test data for hospitality ETL pipeline testing.
"""

import pandas as pd
import random
from datetime import datetime, timedelta
import os
from faker import Faker
import numpy as np

# Initialize Faker for multiple locales
fake_pt = Faker('pt_PT')  # Portuguese
fake_en = Faker('en_US')  # English
fake_fr = Faker('fr_FR')  # French
fake_de = Faker('de_DE')  # German
fake_es = Faker('es_ES')  # Spanish

class MockDataGenerator:
    """Generate mock data for TalkGuest ETL testing."""
    
    def __init__(self, seed=42):
        """Initialize with random seed for reproducible data."""
        random.seed(seed)
        np.random.seed(seed)
        Faker.seed(seed)
        
        # Property configurations matching real data
        self.properties = [
            'Angra I', 'Angra II', 'Angra III',
            'Doze Ribeiras 0', 'Doze Ribeiras 1',
            'Casa 1', 'Casa 2', 'Casa 3', 'Casa 4', 'Casa 5',
            'Fuzeta 0', 'Fuzeta 1'
        ]
        
        self.channels = [
            'Booking.com', 'Airbnb', 'Direct', 'VRBO', 'Expedia',
            'Online Travel Agency', 'Phone Booking', 'Email'
        ]
        
        # Countries with realistic distribution
        self.countries = {
            'Portugal': 0.35,
            'Spain': 0.15,
            'Germany': 0.12,
            'France': 0.10,
            'United Kingdom': 0.08,
            'Netherlands': 0.06,
            'Italy': 0.05,
            'United States': 0.04,
            'Brazil': 0.03,
            'Canada': 0.02
        }
        
        # Faker mapping by country
        self.faker_mapping = {
            'Portugal': fake_pt,
            'Spain': fake_es,
            'Germany': fake_de,
            'France': fake_fr,
            'United Kingdom': fake_en,
            'Netherlands': fake_en,
            'Italy': fake_en,
            'United States': fake_en,
            'Brazil': fake_pt,
            'Canada': fake_en
        }
    
    def generate_guests_data(self, num_guests=150):
        """Generate guest data with realistic names and countries."""
        guests = []
        
        for _ in range(num_guests):
            # Select country based on distribution
            country = np.random.choice(
                list(self.countries.keys()),
                p=list(self.countries.values())
            )
            
            # Use appropriate faker for the country
            faker = self.faker_mapping.get(country, fake_en)
            
            # Generate guest data
            guest = {
                'Nome': faker.name(),
                'Pais': country,
                'Email': faker.email(),
                'Telefone': faker.phone_number()
            }
            guests.append(guest)
        
        # Add some test entries that should be filtered out
        test_entries = [
            {'Nome': 'Test User', 'Pais': 'Portugal', 'Email': 'test@test.com', 'Telefone': '123456789'},
            {'Nome': 'Eu Mesmo', 'Pais': 'Portugal', 'Email': 'eu@test.com', 'Telefone': '987654321'},
            {'Nome': 'John Test', 'Pais': 'United States', 'Email': 'john@test.com', 'Telefone': '555-1234'}
        ]
        guests.extend(test_entries)
        
        return pd.DataFrame(guests)
    
    def generate_reservations_data(self, guests_df, num_reservations=200):
        """Generate reservation data linked to guests."""
        reservations = []
        
        # Generate date range for the month
        start_date = datetime(2025, 1, 1)
        end_date = datetime(2025, 1, 31)
        
        for _ in range(num_reservations):
            # Select random guest
            guest_name = random.choice(guests_df['Nome'].tolist())
            
            # Generate check-in date
            checkin = fake_en.date_between(start_date=start_date, end_date=end_date)
            
            # Generate stay duration (1-14 nights, with bias toward shorter stays)
            nights = np.random.choice([1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14],
                                    p=[0.15, 0.20, 0.15, 0.12, 0.10, 0.08, 0.06, 0.04, 0.03, 0.02, 0.02, 0.01, 0.01, 0.01])
            
            checkout = checkin + timedelta(days=int(nights))
            
            # Select property and channel
            property_name = random.choice(self.properties)
            channel = random.choice(self.channels)
            
            # Generate realistic pricing based on property and season
            base_price_per_night = self._get_base_price(property_name)
            total_value = base_price_per_night * int(nights)
            
            # Add some variation
            total_value *= random.uniform(0.8, 1.3)
            total_value = round(total_value, 2)
            
            # Calculate commission based on channel
            commission = self._calculate_commission(channel, total_value)
            
            reservation = {
                'Reserva': f"RES{random.randint(100000, 999999)}",
                'Hóspede': guest_name,
                'Alojamento': property_name,
                'Checkin': checkin,
                'Checkout': checkout,
                'Noites': int(nights),
                'Valor Reserva': total_value,
                'Canal': channel,
                'Comissão Canal': commission,
                'Status': random.choices(['Confirmada', 'Check-in', 'Check-out', 'Cancelada'], weights=[0.7, 0.1, 0.15, 0.05])[0]
            }
            reservations.append(reservation)
        
        # Add some zero-value reservations that should be filtered out
        zero_value_reservations = [
            {
                'Reserva': 'RES000001',
                'Hóspede': 'Test User',
                'Alojamento': 'Casa 1',
                'Checkin': datetime(2025, 1, 15),
                'Checkout': datetime(2025, 1, 17),
                'Noites': 2,
                'Valor Reserva': 0,
                'Canal': 'Direct',
                'Comissão Canal': 0,
                'Status': 'Cancelada'
            }
        ]
        reservations.extend(zero_value_reservations)
        
        # Add some duplicates that should be removed
        if reservations:
            # Duplicate the first reservation
            duplicate = reservations[0].copy()
            reservations.append(duplicate)
        
        return pd.DataFrame(reservations)
    
    def generate_faturacao_data(self, reservations_df, num_invoices=180):
        """Generate invoice/billing data based on reservations."""
        faturacao = []
        
        # Generate invoices for most reservations
        confirmed_reservations = reservations_df[
            reservations_df['Status'].isin(['Confirmada', 'Check-in', 'Check-out'])
        ]
        
        for _, reservation in confirmed_reservations.head(num_invoices).iterrows():
            # Most invoices are for accommodation ('Estadia')
            invoice_type = random.choices(['Estadia', 'Limpeza', 'Taxa Turística'], weights=[0.85, 0.10, 0.05])[0]
            
            if invoice_type == 'Estadia':
                # Base value from reservation
                base_value = reservation['Valor Reserva']
            elif invoice_type == 'Limpeza':
                # Cleaning fee
                base_value = random.uniform(20, 80)
            else:
                # Tourist tax
                base_value = int(reservation['Noites']) * random.uniform(1, 3)
            
            # Calculate IVA based on property location
            if 'Fuzeta' in reservation['Alojamento']:
                iva_rate = 0.06  # 6% for mainland Portugal
            else:
                iva_rate = 0.04  # 4% for Azores
            
            iva_amount = base_value * iva_rate
            total_with_iva = base_value + iva_amount
            
            # Some invoices might be cancelled
            is_cancelled = random.choices([True, False], weights=[0.05, 0.95])[0]
            
            invoice = {
                'Documento': f"FT{random.randint(1000, 9999)}",
                'Alojamento': reservation['Alojamento'],
                'Tipo Item': invoice_type,
                'Total Base Incidência': round(base_value, 2),
                'Total Do IVA': round(iva_amount, 2),
                'Total Documento': round(total_with_iva, 2),
                'Anulado': is_cancelled,
                'Data Documento': reservation['Checkin'] + timedelta(days=random.randint(0, 3))
            }
            faturacao.append(invoice)
        
        return pd.DataFrame(faturacao)
    
    def _get_base_price(self, property_name):
        """Get base price per night for a property."""
        price_mapping = {
            'Angra I': 80, 'Angra II': 85, 'Angra III': 90,
            'Doze Ribeiras 0': 70, 'Doze Ribeiras 1': 75,
            'Casa 1': 95, 'Casa 2': 100, 'Casa 3': 105, 'Casa 4': 110, 'Casa 5': 115,
            'Fuzeta 0': 120, 'Fuzeta 1': 125
        }
        return price_mapping.get(property_name, 90)
    
    def _calculate_commission(self, channel, total_value):
        """Calculate commission based on channel."""
        commission_rates = {
            'Booking.com': 0.15,  # 15% (will get additional 1.4% in processing)
            'Airbnb': 0.12,
            'VRBO': 0.10,
            'Expedia': 0.18,
            'Online Travel Agency': 0.12,
            'Direct': 0.0,
            'Phone Booking': 0.0,
            'Email': 0.0
        }
        
        rate = commission_rates.get(channel, 0.10)
        return round(total_value * rate, 2)
    
    def generate_all_data(self, output_dir='tests/mock_data'):
        """Generate all mock data files."""
        print("Generating mock data for TalkGuest ETL testing...")
        
        # Ensure output directory exists
        os.makedirs(output_dir, exist_ok=True)
        
        # Generate data
        print("  - Generating guests data...")
        guests_df = self.generate_guests_data()
        
        print("  - Generating reservations data...")
        reservations_df = self.generate_reservations_data(guests_df)
        
        print("  - Generating faturacao data...")
        faturacao_df = self.generate_faturacao_data(reservations_df)
        
        # Save to Excel files
        guests_file = os.path.join(output_dir, 'Lista_hospedes_test.xlsx')
        reservations_file = os.path.join(output_dir, 'lista_reservas_test.xlsx')
        faturacao_file = os.path.join(output_dir, 'resumo_faturacao_test.xlsx')
        
        print("  - Saving files...")
        guests_df.to_excel(guests_file, index=False)
        reservations_df.to_excel(reservations_file, index=False)
        faturacao_df.to_excel(faturacao_file, index=False)
        
        print(f"✓ Mock data generated successfully:")
        print(f"  - Guests: {guests_file} ({len(guests_df)} records)")
        print(f"  - Reservations: {reservations_file} ({len(reservations_df)} records)")
        print(f"  - Faturacao: {faturacao_file} ({len(faturacao_df)} records)")
        
        return {
            'guests_file': guests_file,
            'reservations_file': reservations_file,
            'faturacao_file': faturacao_file,
            'guests_df': guests_df,
            'reservations_df': reservations_df,
            'faturacao_df': faturacao_df
        }

def main():
    """Generate mock data when run as script."""
    generator = MockDataGenerator()
    generator.generate_all_data()

if __name__ == "__main__":
    main()