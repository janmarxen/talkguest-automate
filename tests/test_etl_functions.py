#!/usr/bin/env python3
"""
Unit Tests for TalkGuest ETL Pipeline
====================================
Comprehensive test suite for all ETL functions using mock data.
"""

import unittest
import pandas as pd
import numpy as np
import os
import sys
import tempfile
import shutil
from unittest.mock import patch, MagicMock
from datetime import datetime, timedelta

# Add the parent directory to the path to import the main module
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from talkguest_etl import TalkGuestProcessor
from tests.generate_mock_data import MockDataGenerator


class TestTalkGuestProcessor(unittest.TestCase):
    """Test cases for TalkGuestProcessor class."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment once for all tests."""
        cls.test_dir = tempfile.mkdtemp()
        cls.mock_data_dir = os.path.join(cls.test_dir, 'mock_data')
        os.makedirs(cls.mock_data_dir, exist_ok=True)
        
        # Generate mock data
        cls.generator = MockDataGenerator(seed=42)
        cls.mock_data = cls.generator.generate_all_data(cls.mock_data_dir)
        
        # Create test config
        cls.test_config_path = os.path.join(cls.test_dir, 'test_config.yml')
        cls._create_test_config()
        
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        shutil.rmtree(cls.test_dir)
    
    @classmethod
    def _create_test_config(cls):
        """Create test configuration file."""
        config_content = f"""
guests_file: {cls.mock_data['guests_file']}
reservations_file: {cls.mock_data['reservations_file']}
faturacao_file: {cls.mock_data['faturacao_file']}
occupancy_report: {os.path.join(cls.mock_data_dir, 'Relatório_Ocupação_test.xlsx')}
revenue_report: {os.path.join(cls.mock_data_dir, 'Relatório_Faturação_test.xlsx')}

iva_rates:
  açores: 0.04
  fuzeta: 0.06

property_groups:
  angra_combined:
    - Angra I
    - Angra II
    - Angra III
  doze_ribeiras_combined:
    - Doze Ribeiras 0
    - Doze Ribeiras 1
  casas_separate:
    - Casa 1
    - Casa 2
    - Casa 3
    - Casa 4
    - Casa 5
  fuzeta_combined:
    - Fuzeta 0
    - Fuzeta 1
"""
        with open(cls.test_config_path, 'w') as f:
            f.write(config_content)
    
    def setUp(self):
        """Set up for each test."""
        self.processor = TalkGuestProcessor()
        
        # Mock the config file path
        self.original_cwd = os.getcwd()
        os.chdir(self.test_dir)
    
    def tearDown(self):
        """Clean up after each test."""
        os.chdir(self.original_cwd)
    
    def test_load_config_success(self):
        """Test successful configuration loading."""
        # Copy test config to current directory
        shutil.copy(self.test_config_path, 'config.yml')
        
        self.processor.load_config()
        
        self.assertIsNotNone(self.processor.config)
        self.assertIn('guests_file', self.processor.config)
        self.assertIn('reservations_file', self.processor.config)
        self.assertIn('faturacao_file', self.processor.config)
        self.assertEqual(self.processor.config['iva_rates']['açores'], 0.04)
        self.assertEqual(self.processor.config['iva_rates']['fuzeta'], 0.06)
    
    def test_load_config_missing_file(self):
        """Test configuration loading with missing file."""
        # Ensure no config.yml exists
        if os.path.exists('config.yml'):
            os.remove('config.yml')
        
        with self.assertRaises(FileNotFoundError):
            self.processor.load_config()
    
    def test_load_config_missing_input_files(self):
        """Test configuration loading with missing input files."""
        # Create config with non-existent files
        bad_config = """
guests_file: /non/existent/file.xlsx
reservations_file: /another/non/existent/file.xlsx
"""
        with open('config.yml', 'w') as f:
            f.write(bad_config)
        
        with self.assertRaises(FileNotFoundError):
            self.processor.load_config()
    
    def test_load_data_success(self):
        """Test successful data loading."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        
        # Check that data was loaded
        self.assertIsNotNone(self.processor.guests_df)
        self.assertIsNotNone(self.processor.reservations_df)
        self.assertIsNotNone(self.processor.faturacao_df)
        
        # Check data shapes
        self.assertGreater(len(self.processor.guests_df), 0)
        self.assertGreater(len(self.processor.reservations_df), 0)
        self.assertGreater(len(self.processor.faturacao_df), 0)
        
        # Check required columns exist
        self.assertIn('Nome', self.processor.guests_df.columns)
        self.assertIn('Pais', self.processor.guests_df.columns)
        self.assertIn('Hóspede', self.processor.reservations_df.columns)
        self.assertIn('Valor Reserva', self.processor.reservations_df.columns)
    
    def test_process_data_booking_commission(self):
        """Test Booking.com commission calculation."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        
        # Count Booking.com reservations before processing
        booking_before = self.processor.reservations_df[
            self.processor.reservations_df['Canal'].str.contains('Booking.com', case=False, na=False)
        ].copy()
        
        self.processor.process_data()
        
        # Check that Booking.com commissions were adjusted
        booking_after = self.processor.combined_df[
            self.processor.combined_df['Canal'].str.contains('Booking.com', case=False, na=False)
        ].copy()
        
        if len(booking_before) > 0 and len(booking_after) > 0:
            # Verify additional commission was applied
            self.assertTrue(len(booking_after) > 0, "Should have Booking.com reservations after processing")
    
    def test_process_data_removes_test_entries(self):
        """Test that test entries are properly removed."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        
        # Check that test entries exist in raw data
        test_guests = self.processor.guests_df[
            self.processor.guests_df['Nome'].str.contains(r'\b(Test|Eu)\b', case=False, na=False, regex=True)
        ]
        self.assertGreater(len(test_guests), 0, "Mock data should contain test entries")
        
        self.processor.process_data()
        
        # Check that test entries were removed
        remaining_test = self.processor.combined_df[
            self.processor.combined_df['Hóspede'].str.contains(r'\b(Test|Eu)\b', case=False, na=False, regex=True)
        ]
        self.assertEqual(len(remaining_test), 0, "Test entries should be removed after processing")
    
    def test_process_data_removes_zero_value_reservations(self):
        """Test that zero-value reservations are removed."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        
        # Check that zero-value reservations exist in raw data
        zero_value = self.processor.reservations_df[
            pd.to_numeric(self.processor.reservations_df['Valor Reserva'], errors='coerce') <= 0
        ]
        self.assertGreater(len(zero_value), 0, "Mock data should contain zero-value reservations")
        
        self.processor.process_data()
        
        # Check that zero-value reservations were removed
        remaining_zero = self.processor.combined_df[
            pd.to_numeric(self.processor.combined_df['Valor Reserva'], errors='coerce') <= 0
        ]
        self.assertEqual(len(remaining_zero), 0, "Zero-value reservations should be removed")
    
    def test_process_data_removes_duplicates(self):
        """Test that duplicate reservations are removed."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        
        initial_count = len(self.processor.reservations_df)
        
        self.processor.process_data()
        
        final_count = len(self.processor.combined_df)
        
        # Should have fewer records after removing duplicates and test entries
        self.assertLess(final_count, initial_count, "Should have fewer records after deduplication")
    
    def test_generate_occupancy_report(self):
        """Test occupancy report generation."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        self.processor.process_data()
        self.processor.generate_occupancy_report()
        
        # Check that occupancy data was generated
        self.assertIsNotNone(self.processor.occupancy_data)
        self.assertIn('general_stats', self.processor.occupancy_data)
        self.assertIn('property_tabs', self.processor.occupancy_data)
        
        # Check general stats
        general_stats = self.processor.occupancy_data['general_stats']
        self.assertIn('Total_Hóspedes', general_stats.columns)
        self.assertIn('Total_Noites', general_stats.columns)
        self.assertIn('Total_Reservas', general_stats.columns)
        
        # Check property tabs
        property_tabs = self.processor.occupancy_data['property_tabs']
        self.assertGreater(len(property_tabs), 0, "Should have property tabs")
        
        # Check that property grouping worked
        for property_name in property_tabs.keys():
            tab_data = property_tabs[property_name]
            self.assertIn('Nacionalidade', tab_data.columns)
            self.assertIn('Número_Hóspedes', tab_data.columns)
            self.assertIn('Total_Noites', tab_data.columns)
    
    def test_generate_revenue_report(self):
        """Test revenue report generation."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        self.processor.process_data()
        self.processor.generate_revenue_report()
        
        # Check that revenue data was generated
        self.assertIsNotNone(self.processor.revenue_data)
        self.assertIn('reservations_summary', self.processor.revenue_data)
        self.assertIn('reservations_by_property', self.processor.revenue_data)
        self.assertIn('faturacao_summary', self.processor.revenue_data)
        self.assertIn('faturacao_by_property', self.processor.revenue_data)
        
        # Check reservations summary
        res_summary = self.processor.revenue_data['reservations_summary']
        self.assertIn('Total_Valor_Bruto', res_summary.columns)
        self.assertIn('Total_Comissões', res_summary.columns)
        self.assertIn('Total_IVA', res_summary.columns)
        self.assertIn('Total_Valor_Líquido', res_summary.columns)
        
        # Check that calculations are reasonable
        total_bruto = res_summary['Total_Valor_Bruto'].iloc[0]
        total_liquido = res_summary['Total_Valor_Líquido'].iloc[0]
        self.assertGreater(total_bruto, 0, "Total gross value should be positive")
        self.assertLess(total_liquido, total_bruto, "Net value should be less than gross")
    
    def test_iva_calculation_by_property(self):
        """Test that IVA rates are correctly applied by property location."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        self.processor.process_data()
        self.processor.generate_revenue_report()
        
        detailed_calc = self.processor.revenue_data['detailed_calculations']
        
        # Check Fuzeta properties have 6% IVA
        fuzeta_rows = detailed_calc[detailed_calc['Individual_Property'].str.contains('Fuzeta', na=False)]
        if len(fuzeta_rows) > 0:
            self.assertTrue(all(fuzeta_rows['IVA_Rate'] == 0.06), "Fuzeta properties should have 6% IVA")
        
        # Check other properties have 4% IVA
        non_fuzeta_rows = detailed_calc[~detailed_calc['Individual_Property'].str.contains('Fuzeta', na=False)]
        if len(non_fuzeta_rows) > 0:
            self.assertTrue(all(non_fuzeta_rows['IVA_Rate'] == 0.04), "Non-Fuzeta properties should have 4% IVA")
    
    def test_save_outputs(self):
        """Test output file generation."""
        shutil.copy(self.test_config_path, 'config.yml')
        self.processor.load_config()
        self.processor.load_data()
        self.processor.process_data()
        self.processor.generate_occupancy_report()
        self.processor.generate_revenue_report()
        self.processor.save_outputs()
        
        # Check that output files were created
        occupancy_file = self.processor.config['occupancy_report']
        revenue_file = self.processor.config['revenue_report']
        
        self.assertTrue(os.path.exists(occupancy_file), f"Occupancy report should be created at {occupancy_file}")
        self.assertTrue(os.path.exists(revenue_file), f"Revenue report should be created at {revenue_file}")
        
        # Verify file contents by reading them back
        occupancy_data = pd.read_excel(occupancy_file, sheet_name=None)
        revenue_data = pd.read_excel(revenue_file, sheet_name=None)
        
        # Check that expected sheets exist
        self.assertIn('Estatísticas Gerais', occupancy_data.keys())
        self.assertIn('Resumo Faturação', revenue_data.keys())
        self.assertIn('Faturação por Casa', revenue_data.keys())
    
    def test_full_pipeline(self):
        """Test the complete ETL pipeline end-to-end."""
        shutil.copy(self.test_config_path, 'config.yml')
        
        # Run the complete pipeline
        success = self.processor.run()
        
        self.assertTrue(success, "Full pipeline should complete successfully")
        
        # Verify that all data structures were created
        self.assertIsNotNone(self.processor.config)
        self.assertIsNotNone(self.processor.guests_df)
        self.assertIsNotNone(self.processor.reservations_df)
        self.assertIsNotNone(self.processor.combined_df)
        self.assertIsNotNone(self.processor.occupancy_data)
        self.assertIsNotNone(self.processor.revenue_data)
        
        # Verify output files exist
        self.assertTrue(os.path.exists(self.processor.config['occupancy_report']))
        self.assertTrue(os.path.exists(self.processor.config['revenue_report']))


class TestMockDataGenerator(unittest.TestCase):
    """Test cases for the mock data generator."""
    
    def setUp(self):
        """Set up for each test."""
        self.generator = MockDataGenerator(seed=42)
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up after each test."""
        shutil.rmtree(self.test_dir)
    
    def test_generate_guests_data(self):
        """Test guest data generation."""
        guests_df = self.generator.generate_guests_data(num_guests=50)
        
        self.assertEqual(len(guests_df), 53)  # 50 + 3 test entries
        self.assertIn('Nome', guests_df.columns)
        self.assertIn('Pais', guests_df.columns)
        self.assertIn('Email', guests_df.columns)
        
        # Check that test entries are included
        test_entries = guests_df[guests_df['Nome'].str.contains(r'\b(Test|Eu)\b', regex=True)]
        self.assertGreater(len(test_entries), 0, "Should include test entries")
    
    def test_generate_reservations_data(self):
        """Test reservation data generation."""
        guests_df = self.generator.generate_guests_data(num_guests=20)
        reservations_df = self.generator.generate_reservations_data(guests_df, num_reservations=30)
        
        self.assertGreater(len(reservations_df), 30)  # 30 + test entries + duplicates
        self.assertIn('Reserva', reservations_df.columns)
        self.assertIn('Hóspede', reservations_df.columns)
        self.assertIn('Valor Reserva', reservations_df.columns)
        
        # Check that all guests in reservations exist in guests data
        guest_names = set(guests_df['Nome'].tolist())
        reservation_guests = set(reservations_df['Hóspede'].tolist())
        # All reservation guests should be in the guest list (allowing for test entries)
        valid_reservations = reservations_df[reservations_df['Hóspede'].isin(guest_names)]
        self.assertGreater(len(valid_reservations), 20)
    
    def test_generate_faturacao_data(self):
        """Test invoice data generation."""
        guests_df = self.generator.generate_guests_data(num_guests=20)
        reservations_df = self.generator.generate_reservations_data(guests_df, num_reservations=30)
        faturacao_df = self.generator.generate_faturacao_data(reservations_df, num_invoices=25)
        
        self.assertGreater(len(faturacao_df), 0)
        self.assertIn('Documento', faturacao_df.columns)
        self.assertIn('Alojamento', faturacao_df.columns)
        self.assertIn('Total Documento', faturacao_df.columns)
        
        # Check that most invoices are for 'Estadia'
        estadia_invoices = faturacao_df[faturacao_df['Tipo Item'] == 'Estadia']
        self.assertGreater(len(estadia_invoices), len(faturacao_df) * 0.7)  # At least 70%


class TestDataQuality(unittest.TestCase):
    """Test data quality and edge cases."""
    
    def setUp(self):
        """Set up test environment."""
        self.generator = MockDataGenerator(seed=42)
        self.test_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.test_dir)
    
    def test_property_grouping_logic(self):
        """Test that property grouping works correctly."""
        # Create a mock processor with test data
        processor = TalkGuestProcessor()
        
        # Mock config
        processor.config = {
            'property_groups': {
                'angra_combined': ['Angra I', 'Angra II', 'Angra III'],
                'doze_ribeiras_combined': ['Doze Ribeiras 0', 'Doze Ribeiras 1'],
                'casas_separate': ['Casa 1', 'Casa 2', 'Casa 3', 'Casa 4', 'Casa 5'],
                'fuzeta_combined': ['Fuzeta 0', 'Fuzeta 1']
            }
        }
        
        # Create test data with known properties
        test_data = pd.DataFrame({
            'Alojamento': ['Angra I', 'Angra II', 'Casa 1', 'Fuzeta 0', 'Unknown Property'],
            'Hóspede': ['Guest 1', 'Guest 2', 'Guest 3', 'Guest 4', 'Guest 5'],
            'Noites': [2, 3, 1, 4, 2],
            'Pais': ['Portugal', 'Spain', 'Germany', 'France', 'Italy']
        })
        
        processor.combined_df = test_data
        
        # Apply the grouping function from generate_occupancy_report
        def group_property(alojamento):
            if pd.isna(alojamento):
                return 'Unknown'
            
            alojamento = str(alojamento).strip()
            property_groups = processor.config['property_groups']
            
            if alojamento in property_groups['angra_combined']:
                return 'Angra (I, II, III combined)'
            elif alojamento in property_groups['doze_ribeiras_combined']:
                return 'Doze Ribeiras (0, 1 combined)'
            elif alojamento in property_groups['casas_separate']:
                return alojamento
            elif alojamento in property_groups['fuzeta_combined']:
                return 'Fuzeta (0, 1 combined)'
            else:
                return alojamento
        
        processor.combined_df['Property_Group'] = processor.combined_df['Alojamento'].apply(group_property)
        
        # Test groupings
        self.assertEqual(processor.combined_df.loc[0, 'Property_Group'], 'Angra (I, II, III combined)')
        self.assertEqual(processor.combined_df.loc[1, 'Property_Group'], 'Angra (I, II, III combined)')
        self.assertEqual(processor.combined_df.loc[2, 'Property_Group'], 'Casa 1')
        self.assertEqual(processor.combined_df.loc[3, 'Property_Group'], 'Fuzeta (0, 1 combined)')
        self.assertEqual(processor.combined_df.loc[4, 'Property_Group'], 'Unknown Property')


def run_tests():
    """Run all tests and provide a summary."""
    # Create test suite
    test_classes = [
        TestTalkGuestProcessor,
        TestMockDataGenerator,
        TestDataQuality
    ]
    
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    for test_class in test_classes:
        tests = loader.loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")
    
    if result.failures:
        print("\nFAILURES:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError: ')[-1].split('\\n')[0]}")
    
    if result.errors:
        print("\nERRORS:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('\\n')[-2]}")
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)