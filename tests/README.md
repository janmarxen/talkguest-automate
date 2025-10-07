# TalkGuest ETL Testing Suite

This directory contains comprehensive testing infrastructure for the TalkGuest ETL pipeline.

## Overview

The testing suite includes:
- **Mock Data Generation**: Creates realistic test data mimicking real hospitality data
- **Unit Tests**: Tests individual ETL functions and components
- **Integration Tests**: End-to-end pipeline testing
- **Data Quality Tests**: Validates data processing logic and edge cases

## Files Description

### Core Testing Files

- **`run_tests.py`** - Main test runner script that orchestrates all tests
- **`test_etl_functions.py`** - Comprehensive unit test suite
- **`generate_mock_data.py`** - Mock data generator with realistic hospitality data
- **`test_config.yml`** - Test configuration file

### Generated Test Data

The `mock_data/` directory contains generated Excel files:
- `Lista_hospedes_test.xlsx` - Guest data with names, countries, contact info
- `lista_reservas_test.xlsx` - Reservation data with bookings, dates, values
- `resumo_faturacao_test.xlsx` - Invoice/billing data

## Quick Start

### Run All Tests
```bash
cd /path/to/talkguest_automate
python tests/run_tests.py
```

### Run Only Unit Tests
```bash
python tests/test_etl_functions.py
```

### Generate Only Mock Data
```bash
python tests/generate_mock_data.py
```

## Test Coverage

### Mock Data Generation Tests
- ✅ Guest data with realistic names (multiple locales)
- ✅ Country distribution matching real hospitality patterns
- ✅ Reservation data with proper date ranges and pricing
- ✅ Commission calculations by booking channel
- ✅ Invoice data with VAT calculations
- ✅ Test entries that should be filtered out
- ✅ Duplicate entries for deduplication testing
- ✅ Zero-value reservations for filtering tests

### ETL Function Tests
- ✅ Configuration loading and validation
- ✅ Data loading from Excel files
- ✅ Booking.com commission adjustment (1.4% additional)
- ✅ Test entry removal (names containing "Test" or "Eu")
- ✅ Zero-value reservation filtering
- ✅ Duplicate reservation removal
- ✅ Property grouping logic
- ✅ Occupancy report generation
- ✅ Revenue report generation
- ✅ VAT calculation by property location
- ✅ Output file creation

### Data Quality Tests
- ✅ Property grouping combinations
- ✅ VAT rate application (4% Azores, 6% Mainland)
- ✅ Commission calculation accuracy
- ✅ Data integrity after processing
- ✅ Edge case handling

### Integration Tests
- ✅ End-to-end pipeline execution
- ✅ Output file validation
- ✅ Data consistency across reports

## Test Data Characteristics

### Guests (150+ records)
- Realistic names from Portuguese, Spanish, German, French, English locales
- Country distribution: Portugal (35%), Spain (15%), Germany (12%), etc.
- Includes test entries that should be filtered out

### Reservations (200+ records)
- Date range: January 2025
- Stay duration: 1-14 nights (weighted toward shorter stays)
- Realistic pricing based on property type
- Multiple booking channels with appropriate commissions
- Includes edge cases: duplicates, zero values, test names

### Invoices (180+ records)
- Mostly accommodation charges ("Estadia")
- Some cleaning fees and tourist taxes
- Proper VAT calculations (4% Azores, 6% Mainland)
- Occasional cancelled invoices

## Property Configuration

The test data includes all property types from the real system:

**Azores Properties** (4% VAT):
- Angra I, II, III (combined in reports)
- Doze Ribeiras 0, 1 (combined in reports)
- Casa 1-5 (separate in reports)

**Mainland Properties** (6% VAT):
- Fuzeta 0, 1 (combined in reports)

## Expected Test Results

When all tests pass, you should see:
- Mock data generation: ~153 guests, ~201 reservations, ~180 invoices
- Unit tests: 15+ test cases covering all major functions
- Integration test: Complete pipeline execution with output files
- Data quality validation: Property grouping, VAT rates, filtering logic

## Troubleshooting

### Common Issues

1. **Missing Dependencies**
   ```bash
   pip install pandas openpyxl pyyaml faker
   ```

2. **File Permission Errors**
   - Ensure write permissions in the tests directory
   - Close any Excel files that might be open

3. **Import Errors**
   - Run tests from the project root directory
   - Ensure the main `talkguest_etl.py` is in the parent directory

### Debug Mode

To run tests with more detailed output:
```bash
python -m pytest tests/ -v
```

Or for the custom test runner:
```bash
python tests/test_etl_functions.py
```

## Adding New Tests

To add new test cases:

1. **For Unit Tests**: Add methods to `TestTalkGuestProcessor` class
2. **For Mock Data**: Modify `MockDataGenerator` class
3. **For Integration**: Add to `run_integration_test()` function

Example new test:
```python
def test_new_feature(self):
    """Test a new ETL feature."""
    # Setup
    self.processor.load_config()
    self.processor.load_data()
    
    # Test
    result = self.processor.new_feature()
    
    # Assert
    self.assertIsNotNone(result)
```

## Performance Notes

- Full test suite runs in ~30-60 seconds
- Mock data generation: ~5 seconds
- Unit tests: ~20-40 seconds
- Integration test: ~10-20 seconds

The tests use temporary directories and clean up automatically.