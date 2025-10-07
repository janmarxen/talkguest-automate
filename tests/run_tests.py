#!/usr/bin/env python3
"""
Test Runner for TalkGuest ETL
============================
Convenient script to run all tests with setup and cleanup.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def setup_test_environment():
    """Set up the test environment."""
    print("Setting up test environment...")
    
    # Ensure we're in the right directory
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    os.chdir(project_root)
    
    # Install required packages if not available
    required_packages = ['pandas', 'openpyxl', 'pyyaml', 'faker']
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', package])
    
    print("✓ Test environment ready")

def run_mock_data_generation():
    """Generate mock data for testing."""
    print("\nGenerating mock data...")
    
    try:
        from tests.generate_mock_data import MockDataGenerator
        generator = MockDataGenerator()
        generator.generate_all_data()
        print("✓ Mock data generated successfully")
        return True
    except Exception as e:
        print(f"✗ Failed to generate mock data: {e}")
        return False

def run_unit_tests():
    """Run the unit tests."""
    print("\nRunning unit tests...")
    
    try:
        from tests.test_etl_functions import run_tests
        success = run_tests()
        return success
    except Exception as e:
        print(f"✗ Failed to run tests: {e}")
        return False

def run_integration_test():
    """Run a quick integration test with real ETL pipeline."""
    print("\nRunning integration test...")
    
    try:
        # Import after mock data is generated
        sys.path.insert(0, '.')
        from talkguest_etl import TalkGuestProcessor
        from tests.generate_mock_data import MockDataGenerator
        
        # Generate fresh test data
        generator = MockDataGenerator()
        mock_data = generator.generate_all_data('tests/mock_data')
        
        # Create test config
        test_config_content = f"""
guests_file: {mock_data['guests_file']}
reservations_file: {mock_data['reservations_file']}
faturacao_file: {mock_data['faturacao_file']}
occupancy_report: tests/mock_data/Relatório_Ocupação_integration.xlsx
revenue_report: tests/mock_data/Relatório_Faturação_integration.xlsx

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
        
        # Save test config
        with open('tests/integration_config.yml', 'w') as f:
            f.write(test_config_content)
        
        # Copy test config to main directory temporarily
        original_config_exists = os.path.exists('config.yml')
        if original_config_exists:
            shutil.copy('config.yml', 'config.yml.backup')
        
        shutil.copy('tests/integration_config.yml', 'config.yml')
        
        # Run processor
        processor = TalkGuestProcessor()
        success = processor.run()
        
        # Restore original config
        os.remove('config.yml')
        if original_config_exists:
            shutil.move('config.yml.backup', 'config.yml')
        
        if success:
            print("✓ Integration test passed")
            
            # Print some stats
            print(f"  - Processed {len(processor.combined_df)} reservations")
            print(f"  - Generated occupancy report with {len(processor.occupancy_data['property_tabs'])} properties")
            print(f"  - Generated revenue report")
            
        return success
        
    except Exception as e:
        print(f"✗ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def cleanup_test_files():
    """Clean up test files."""
    print("\nCleaning up test files...")
    
    test_files = [
        'tests/integration_config.yml',
        'config.yml.backup',
        'error.log'
    ]
    
    for file_path in test_files:
        if os.path.exists(file_path):
            os.remove(file_path)
    
    print("✓ Cleanup completed")

def main():
    """Main test runner."""
    print("="*60)
    print("TalkGuest ETL Test Suite")
    print("="*60)
    
    # Track overall success
    all_passed = True
    
    try:
        # Setup
        setup_test_environment()
        
        # Generate mock data
        if not run_mock_data_generation():
            all_passed = False
            print("⚠ Continuing with existing mock data...")
        
        # Run unit tests
        if not run_unit_tests():
            all_passed = False
            print("⚠ Some unit tests failed")
        
        # Run integration test
        if not run_integration_test():
            all_passed = False
            print("⚠ Integration test failed")
        
        # Final summary
        print("\n" + "="*60)
        if all_passed:
            print("🎉 ALL TESTS PASSED!")
            print("✓ Mock data generation: SUCCESS")
            print("✓ Unit tests: SUCCESS")
            print("✓ Integration test: SUCCESS")
        else:
            print("⚠ SOME TESTS FAILED")
            print("Check the output above for details")
        print("="*60)
        
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        all_passed = False
        
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        all_passed = False
        
    finally:
        cleanup_test_files()
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())