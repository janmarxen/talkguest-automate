#!/usr/bin/env python3
"""
TalkGuest Data Processor - Simplified Version
==============================================
Specialized tool for hospitality occupancy and revenue analysis.
"""

import os
import sys
import yaml
import pandas as pd
from datetime import datetime
import shutil
import traceback
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


class TalkGuestProcessor:
    """Hospitality data processor for occupancy and revenue analysis."""
    
    def __init__(self):
        """Initialize the processor."""
        self.config = None
        self.guests_df = None
        self.reservations_df = None
        self.faturacao_df = None
        self.combined_df = None
        
    def load_config(self):
        """Load configuration file."""
        try:
            with open('config.yml', 'r', encoding='utf-8') as file:
                self.config = yaml.safe_load(file)
            
            # Check if input files exist
            if not os.path.exists(self.config['guests_file']):
                raise FileNotFoundError(f"Guests file not found: {self.config['guests_file']}")
            if not os.path.exists(self.config['reservations_file']):
                raise FileNotFoundError(f"Reservations file not found: {self.config['reservations_file']}")
            if 'faturacao_file' in self.config and not os.path.exists(self.config['faturacao_file']):
                raise FileNotFoundError(f"Faturacao file not found: {self.config['faturacao_file']}")
                
            print("✓ Configuration loaded successfully")
            
        except Exception as e:
            print(f"✗ Configuration error: {str(e)}")
            raise
    
    def load_data(self):
        """Load data from Excel files."""
        try:
            print("Loading guest data...")
            self.guests_df = pd.read_excel(self.config['guests_file'])
            print(f"✓ Loaded {len(self.guests_df)} guest records")
            
            print("Loading reservation data...")
            self.reservations_df = pd.read_excel(self.config['reservations_file'])
            print(f"✓ Loaded {len(self.reservations_df)} reservation records")
            
            # Load faturacao data if available
            if 'faturacao_file' in self.config:
                print("Loading faturacao data...")
                self.faturacao_df = pd.read_excel(self.config['faturacao_file'])
                print(f"✓ Loaded {len(self.faturacao_df)} faturacao records")
            else:
                print("⚠ No faturacao file configured - using reservation values only")
                self.faturacao_df = None
            
        except Exception as e:
            print(f"✗ Failed to load data: {str(e)}")
            raise
    
    def process_data(self):
        """Clean and combine the data."""
        try:
            print("Processing and combining data...")
            
            # Clean up guest names for matching
            self.guests_df['Nome'] = self.guests_df['Nome'].astype(str).str.strip()
            self.reservations_df['Hóspede'] = self.reservations_df['Hóspede'].astype(str).str.strip()
            
            # Apply Booking.com commission adjustment before other processing
            booking_mask = self.reservations_df['Canal'].str.contains('Booking.com', case=False, na=False)
            booking_count = booking_mask.sum()
            
            if booking_count > 0:
                # Convert Valor Reserva to numeric for calculation
                valor_bruto = pd.to_numeric(self.reservations_df['Valor Reserva'], errors='coerce').fillna(0)
                
                # Convert existing commission to numeric
                existing_commission = pd.to_numeric(self.reservations_df['Comissão Canal'], errors='coerce').fillna(0)
                
                # Calculate additional 1.4% commission for Booking.com reservations
                additional_commission = valor_bruto * 0.014  # 1.4%
                
                # Apply the additional commission only to Booking.com reservations
                self.reservations_df.loc[booking_mask, 'Comissão Canal'] = (
                    existing_commission[booking_mask] + additional_commission[booking_mask]
                ).round(2)
                
                total_additional = additional_commission[booking_mask].sum()
                print(f"✓ Applied Booking.com commission: {booking_count} reservations, +€{total_additional:.2f}")
            
            # Data quality filtering
            
            # Remove guests with test names or insufficient data
            guests_before = len(self.guests_df)
            
            # Remove names where test words appear as whole words (case insensitive)
            import re
            test_words = ['Eu', 'Test']
            
            # Create pattern to match whole words only
            pattern = r'\b(' + '|'.join(test_words) + r')\b'
            mask = self.guests_df['Nome'].str.contains(pattern, case=False, na=False, regex=True)
            
            # Remove the test entries
            self.guests_df = self.guests_df[~mask]
            
            guests_after = len(self.guests_df)
            print(f"✓ Removed {guests_before - guests_after} test entries")
            
            # Remove reservations with test names or zero values
            reservations_before = len(self.reservations_df)
            
            # Create mask for test name matches as whole words in reservations (case insensitive)
            reservation_mask = self.reservations_df['Hóspede'].str.contains(pattern, case=False, na=False, regex=True)
            
            self.reservations_df = self.reservations_df[
                (~reservation_mask) & 
                (pd.to_numeric(self.reservations_df['Valor Reserva'], errors='coerce') > 0)
            ]
            reservations_after = len(self.reservations_df)
            
            # Combine the data
            self.combined_df = pd.merge(
                self.reservations_df,
                self.guests_df,
                left_on='Hóspede',
                right_on='Nome',
                how='left',
                suffixes=('_reservation', '_guest')
            )

            # Calculate total number of people per reservation
            self.combined_df['Total_Pessoas'] = (
                pd.to_numeric(self.combined_df['Adultos'], errors='coerce').fillna(0) +
                pd.to_numeric(self.combined_df['Crianças não sujeitas TMT'], errors='coerce').fillna(0) +
                pd.to_numeric(self.combined_df['Crianças sujeitas TMT'], errors='coerce').fillna(0)
            ).astype(int)
            
            # Remove duplicates after join
            before_dedup = len(self.combined_df)
            
            # Define key columns for duplicate detection
            # Focus on reservation-level duplicates (same guest, same dates, same property)
            duplicate_check_columns = ['Hóspede', 'Checkin', 'Checkout', 'Alojamento']
            
            # Keep first occurrence of each unique combination
            self.combined_df = self.combined_df.drop_duplicates(
                subset=duplicate_check_columns, 
                keep='first'
            )
            
            after_dedup = len(self.combined_df)
            duplicates_removed = before_dedup - after_dedup
            
            if duplicates_removed > 0:
                print(f"✓ Removed {duplicates_removed} duplicates, final: {after_dedup} records")
            
            # Process faturacao data if available
            if self.faturacao_df is not None:
                # Filter for 'Estadia' items only
                self.faturacao_clean = self.faturacao_df[self.faturacao_df['Tipo Item'] == 'Estadia'].copy()
            else:
                self.faturacao_clean = None
            
            # Final summary
            print(f"✓ Final dataset: {len(self.combined_df)} unique records")
            
        except Exception as e:
            print(f"✗ Failed to process data: {str(e)}")
            raise


    
    def generate_occupancy_report(self):
        """Generate occupancy report - First output requirement."""
        try:
            print("Generating occupancy report...")
            
            # Create property groupings based on config
            property_groups = self.config['property_groups']
            
            # Group properties according to business rules
            def group_property(alojamento):
                if pd.isna(alojamento):
                    return 'Unknown'
                
                alojamento = str(alojamento).strip()
                
                # Check each group
                if alojamento in property_groups['angra_combined']:
                    return 'Angra (I, II, III combined)'
                elif alojamento in property_groups['doze_ribeiras_combined']:
                    return 'Doze Ribeiras (0, 1 combined)'
                elif alojamento in property_groups['casas_separate']:
                    return alojamento  # Keep individual
                elif alojamento in property_groups['fuzeta_combined']:
                    return 'Fuzeta (0, 1 combined)'
                else:
                    return alojamento
            
            # Apply groupings
            self.combined_df['Property_Group'] = self.combined_df['Alojamento'].apply(group_property)
            
            # 1. Overall statistics
            total_stats = {
                'Total_Hóspedes': self.combined_df['Hóspede'].nunique(),
                'Total_Noites': self.combined_df['Noites'].sum(),
                'Total_Reservas': len(self.combined_df)
            }
            
            general_stats = pd.DataFrame([total_stats])
            
            # 2. Create separate data for each property with nationality breakdown
            property_tabs = {}
            
            # Get all unique properties
            unique_properties = self.combined_df['Property_Group'].unique()
            
            for property_name in sorted(unique_properties):
                if property_name == 'Unknown':
                    continue
                    
                # Filter data for this property
                property_data = self.combined_df[self.combined_df['Property_Group'] == property_name]
                
                # Calculate metrics per reservation BEFORE grouping
                property_data['Pessoas_x_Noites'] = property_data['Total_Pessoas'] * property_data['Noites']

                # Group by nationality within this property
                nationality_stats = property_data.groupby('Pais').agg({
                    'Hóspede': 'nunique',              # Number of unique reservation holders
                    'Total_Pessoas': 'sum',            # Total people across all reservations
                    'Noites': 'sum',                   # Total nights of reservations
                    'Pessoas_x_Noites': 'sum'         # Total person-nights (dormidas)
                }).reset_index()
                
                nationality_stats.columns = ['Nacionalidade', 'Num_Reservantes', 'Total_Pessoas', 'Total_Noites', 'Pessoas_x_Noites']
                
                # Sort by Total_Noites descending
                nationality_stats = nationality_stats.sort_values(
                    'Total_Noites', ascending=False
                ).reset_index(drop=True)
                
                # Add totals row
                totals = {
                    'Nacionalidade': 'TOTAL',
                    'Num_Reservantes': property_data['Hóspede'].nunique(),
                    'Total_Pessoas': property_data['Total_Pessoas'].sum(),
                    'Total_Noites': property_data['Noites'].sum(),
                    'Pessoas_x_Noites': property_data['Pessoas_x_Noites'].sum()
                }
                
                # Add empty row and totals
                nationality_stats = pd.concat([
                    nationality_stats,
                    pd.DataFrame([{'Nacionalidade': '', 'Num_Reservantes': '', 'Total_Pessoas': '', 'Total_Noites': '', 'Pessoas_x_Noites': ''}]),
                    pd.DataFrame([totals])
                ], ignore_index=True)
                
                property_tabs[property_name] = nationality_stats
            
            self.occupancy_data = {
                'general_stats': general_stats,
                'property_tabs': property_tabs
            }
            
            print("✓ Occupancy report generated")
            
        except Exception as e:
            print(f"✗ Failed to generate occupancy report: {str(e)}")
            raise
    
    def generate_revenue_report(self):
        """Generate revenue report - Second output requirement."""
        try:
            print("Generating revenue report...")
            
            # === RESERVATION-BASED REVENUE CALCULATIONS ===
            
            def get_individual_property(alojamento):
                if pd.isna(alojamento):
                    return 'Unknown'
                return str(alojamento).strip()
            
            # Calculate revenue by individual property from reservations
            revenue_df = self.combined_df.copy()
            revenue_df['Individual_Property'] = revenue_df['Alojamento'].apply(get_individual_property)
            
            # Determine IVA rate based on location
            def get_iva_rate(alojamento):
                if pd.isna(alojamento):
                    return 0
                
                alojamento = str(alojamento).lower()
                if 'fuzeta' in alojamento:
                    return self.config['iva_rates']['fuzeta']  # 6%
                else:
                    return self.config['iva_rates']['açores']  # 4% for Azores properties
            
            revenue_df['IVA_Rate'] = revenue_df['Alojamento'].apply(get_iva_rate)
            
            # Calculate net revenue: Valor - Comissão - IVA
            revenue_df['Valor_Bruto'] = pd.to_numeric(revenue_df['Valor Reserva'], errors='coerce').fillna(0)
            revenue_df['Comissão'] = pd.to_numeric(revenue_df['Comissão Canal'], errors='coerce').fillna(0)
            revenue_df['IVA_Amount'] = revenue_df['Valor_Bruto'] * revenue_df['IVA_Rate']
            revenue_df['Valor_Líquido'] = revenue_df['Valor_Bruto'] - revenue_df['Comissão'] - revenue_df['IVA_Amount']
            
            # Group by individual property - RESERVATIONS
            reservations_by_property = revenue_df.groupby('Individual_Property').agg({
                'Valor_Bruto': 'sum',
                'Comissão': 'sum',
                'IVA_Amount': 'sum',
                'Valor_Líquido': 'sum',
                'Reserva': 'count'
            }).reset_index()
            
            reservations_by_property.columns = [
                'Propriedade', 'Valor_Total_Bruto', 'Total_Comissão', 
                'Total_IVA', 'Valor_Líquido_Final', 'Número_Reservas'
            ]
            
            # Round to 2 decimal places
            for col in ['Valor_Total_Bruto', 'Total_Comissão', 'Total_IVA', 'Valor_Líquido_Final']:
                reservations_by_property[col] = reservations_by_property[col].round(2)
            
            # Overall revenue summary - RESERVATIONS
            reservations_summary = {
                'Total_Valor_Bruto': revenue_df['Valor_Bruto'].sum(),
                'Total_Comissões': revenue_df['Comissão'].sum(),
                'Total_IVA': revenue_df['IVA_Amount'].sum(),
                'Total_Valor_Líquido': revenue_df['Valor_Líquido'].sum(),
                'Total_Reservas': len(revenue_df)
            }
            
            reservations_summary_df = pd.DataFrame([reservations_summary])
            # Round monetary values but keep reservation count as integer
            for col in reservations_summary_df.columns:
                if col == 'Total_Reservas':
                    reservations_summary_df[col] = reservations_summary_df[col].astype(int)
                else:
                    reservations_summary_df[col] = reservations_summary_df[col].round(2)
            
            # === FATURACAO-BASED REVENUE CALCULATIONS ===
            faturacao_summary_df = None
            faturacao_by_property = None
            
            if self.faturacao_clean is not None:
                # Process faturacao data
                faturacao_df = self.faturacao_clean.copy()
                
                # Convert amounts to numeric
                faturacao_df['Total_Documento_Clean'] = pd.to_numeric(faturacao_df['Total Documento'], errors='coerce').fillna(0)
                faturacao_df['Total_Base_Clean'] = pd.to_numeric(faturacao_df['Total Base Incidência'], errors='coerce').fillna(0)
                faturacao_df['Total_IVA_Clean'] = pd.to_numeric(faturacao_df['Total Do IVA'], errors='coerce').fillna(0)
                
                # Handle "Anulado" - if TRUE, subtract instead of add
                faturacao_df['Anulado_Bool'] = faturacao_df['Anulado'].fillna(False)
                faturacao_df['Multiplier'] = faturacao_df['Anulado_Bool'].apply(lambda x: -1 if x else 1)
                
                # Apply multiplier for cancelled items
                faturacao_df['Total_Documento_Final'] = faturacao_df['Total_Documento_Clean'] * faturacao_df['Multiplier']
                faturacao_df['Total_Base_Final'] = faturacao_df['Total_Base_Clean'] * faturacao_df['Multiplier']
                faturacao_df['Total_IVA_Final'] = faturacao_df['Total_IVA_Clean'] * faturacao_df['Multiplier']
                
                # Group by property - FATURACAO
                faturacao_by_property = faturacao_df.groupby('Alojamento').agg({
                    'Total_Documento_Final': 'sum',    # Gross revenue
                    'Total_Base_Final': 'sum',         # Net revenue (after IVA)
                    'Total_IVA_Final': 'sum',          # IVA amount
                    'Documento': 'count'               # Number of invoices
                }).reset_index()
                
                faturacao_by_property.columns = [
                    'Propriedade', 'Valor_Total_Bruto_Faturacao', 'Valor_Líquido_Faturacao', 
                    'Total_IVA_Faturacao', 'Número_Faturas'
                ]
                
                # Reorder columns: add empty column after gross value, move liquid after IVA
                faturacao_by_property = faturacao_by_property[['Propriedade', 'Valor_Total_Bruto_Faturacao']].copy()
                faturacao_by_property[''] = ''  # Empty column for spacing
                temp_df = faturacao_df.groupby('Alojamento').agg({
                    'Total_Documento_Final': 'sum',   # Gross revenue
                    'Total_Base_Final': 'sum',         # Net revenue (after IVA)
                    'Total_IVA_Final': 'sum',          # IVA amount
                    'Documento': 'count'               # Number of invoices
                }).reset_index()
                faturacao_by_property['Total_IVA_Faturacao'] = temp_df['Total_IVA_Final']
                faturacao_by_property['Valor_Líquido_Faturacao'] = temp_df['Total_Base_Final']
                faturacao_by_property['Número_Faturas'] = temp_df['Documento']
                
                # Round to 2 decimal places (skip empty column)
                for col in ['Valor_Total_Bruto_Faturacao', 'Total_IVA_Faturacao', 'Valor_Líquido_Faturacao']:
                    faturacao_by_property[col] = faturacao_by_property[col].round(2)
                
                # Overall faturacao summary
                faturacao_summary = {
                    'Total_Valor_Bruto_Faturacao': faturacao_df['Total_Documento_Final'].sum(),
                    '': '',  # Empty column for spacing (no header)
                    'Total_IVA_Faturacao': faturacao_df['Total_IVA_Final'].sum(),
                    'Total_Valor_Líquido_Faturacao': faturacao_df['Total_Base_Final'].sum(),
                    'Número_Total_Faturas': len(faturacao_df)
                }
                
                faturacao_summary_df = pd.DataFrame([faturacao_summary])
                # Round monetary values but skip empty column and count column
                for col in ['Total_Valor_Bruto_Faturacao', 'Total_IVA_Faturacao', 'Total_Valor_Líquido_Faturacao']:
                    faturacao_summary_df[col] = faturacao_summary_df[col].round(2)
            
            self.revenue_data = {
                'reservations_summary': reservations_summary_df,
                'reservations_by_property': reservations_by_property,
                'faturacao_summary': faturacao_summary_df,
                'faturacao_by_property': faturacao_by_property,
                'detailed_calculations': revenue_df[['Individual_Property', 'Valor_Bruto', 'Comissão', 'IVA_Rate', 'IVA_Amount', 'Valor_Líquido']]
            }
            
            print("✓ Revenue report generated")
            
        except Exception as e:
            print(f"✗ Failed to generate revenue report: {str(e)}")
            raise
    
    def save_outputs(self):
        """Save the processed data to output files."""
        try:
            # Create output directory
            output_dir = 'output'
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            
            # Save Occupancy Report
            occupancy_file = self.config['occupancy_report']
            with pd.ExcelWriter(occupancy_file, engine='openpyxl') as writer:
                # Sheet 1: General Statistics
                self.occupancy_data['general_stats'].to_excel(
                    writer, sheet_name='Estatísticas Gerais', index=False
                )
                
                # Create one sheet per property
                for property_name, property_data in self.occupancy_data['property_tabs'].items():
                    # Sanitize sheet name (Excel has 31 char limit and some chars are forbidden)
                    sheet_name = property_name.replace('(', '').replace(')', '').replace(',', '')
                    if len(sheet_name) > 31:
                        sheet_name = sheet_name[:31]
                    
                    property_data.to_excel(
                        writer, sheet_name=sheet_name, index=False
                    )
            
            print(f"✓ Occupancy report saved: {occupancy_file}")
            
            # Save Revenue Report
            revenue_file = self.config['revenue_report']
            with pd.ExcelWriter(revenue_file, engine='openpyxl') as writer:
                # Sheet 1: Resumo Faturação (Two Separate Tables)
                if self.revenue_data['faturacao_summary'] is not None:
                    # Table 1: Reservations Summary (starts at A1)
                    reservations_summary = self.revenue_data['reservations_summary'].copy()
                    reservations_summary.to_excel(writer, sheet_name='Resumo Faturação', startrow=0, startcol=0, index=False)
                    
                    # Add title for first table
                    worksheet = writer.sheets['Resumo Faturação']
                    worksheet.insert_rows(1)
                    worksheet['A1'] = 'RESUMO BASEADO EM RESERVAS'
                    worksheet['A1'].font = worksheet['A1'].font.copy(bold=True)
                    
                    # Table 2: Faturacao Summary (starts below first table with some spacing)
                    start_row = len(reservations_summary) + 4  # +4 for spacing and title
                    faturacao_summary = self.revenue_data['faturacao_summary'].copy()
                    faturacao_summary.to_excel(writer, sheet_name='Resumo Faturação', startrow=start_row, startcol=0, index=False)
                    
                    # Add title for second table
                    worksheet[f'A{start_row}'] = 'RESUMO BASEADO EM FATURAÇÃO'
                    worksheet[f'A{start_row}'].font = worksheet[f'A{start_row}'].font.copy(bold=True)
                    
                else:
                    # Only reservations data available
                    reservations_summary = self.revenue_data['reservations_summary'].copy()
                    reservations_summary.to_excel(writer, sheet_name='Resumo Faturação', startrow=1, startcol=0, index=False)
                    
                    # Add title
                    worksheet = writer.sheets['Resumo Faturação']
                    worksheet['A1'] = 'RESUMO BASEADO EM RESERVAS'
                    worksheet['A1'].font = worksheet['A1'].font.copy(bold=True)
                
                # Sheet 2: Faturação por Casa (Two Separate Tables)
                if self.revenue_data['faturacao_by_property'] is not None:
                    # Table 1: Reservations by Property (starts at A1)
                    reservations_props = self.revenue_data['reservations_by_property'].copy()
                    reservations_props.to_excel(writer, sheet_name='Faturação por Casa', startrow=1, startcol=0, index=False)
                    
                    # Add title for first table
                    worksheet = writer.sheets['Faturação por Casa']
                    worksheet['A1'] = 'FATURAÇÃO POR CASA - BASEADO EM RESERVAS'
                    worksheet['A1'].font = worksheet['A1'].font.copy(bold=True)
                    
                    # Table 2: Faturacao by Property (starts below first table with some spacing)
                    start_row = len(reservations_props) + 4  # +4 for spacing and title
                    faturacao_props = self.revenue_data['faturacao_by_property'].copy()
                    faturacao_props.to_excel(writer, sheet_name='Faturação por Casa', startrow=start_row, startcol=0, index=False)
                    
                    # Add title for second table
                    worksheet[f'A{start_row}'] = 'FATURAÇÃO POR CASA - BASEADO EM FATURAÇÃO'
                    worksheet[f'A{start_row}'].font = worksheet[f'A{start_row}'].font.copy(bold=True)
                    
                else:
                    # Only reservations data available
                    reservations_props = self.revenue_data['reservations_by_property'].copy()
                    reservations_props.to_excel(writer, sheet_name='Faturação por Casa', startrow=1, startcol=0, index=False)
                    
                    # Add title
                    worksheet = writer.sheets['Faturação por Casa']
                    worksheet['A1'] = 'FATURAÇÃO POR CASA - BASEADO EM RESERVAS'
                    worksheet['A1'].font = worksheet['A1'].font.copy(bold=True)
                
                # Sheet 3: Detailed Calculations (Reservations only)
                self.revenue_data['detailed_calculations'].to_excel(
                    writer, sheet_name='Cálculos Detalhados', index=False
                )
            
            print(f"✓ Revenue report saved: {revenue_file}")
            
        except Exception as e:
            print(f"✗ Failed to save outputs: {str(e)}")
            raise
    
    def run(self):
        """Execute the complete processing pipeline."""
        try:
            print("=" * 50)
            print("TalkGuest - Análise de Ocupação e Faturação")
            print("=" * 50)
            
            self.load_config()
            self.load_data()
            self.process_data()
            self.generate_occupancy_report()
            self.generate_revenue_report()
            self.save_outputs()
            
            print("\n" + "=" * 50)
            print("SUCESSO! Relatórios gerados com sucesso.")
            print("=" * 50)
            print("📊 RELATÓRIOS CRIADOS:")
            print(f"✓ Ocupação: {self.config['occupancy_report']}")
            print(f"✓ Faturação: {self.config['revenue_report']}")
            print("\n📋 CONTEÚDO DOS RELATÓRIOS:")
            print("📈 Relatório de Ocupação:")
            print("  - Estatísticas gerais de ocupação")
            print("  - Um separador por propriedade com análise de nacionalidades")
            print("  - Totais por propriedade incluídos")
            print("💰 Relatório de Faturação:")
            if self.faturacao_clean is not None:
                print("  - Comparação lado-a-lado: Reservas vs Faturação")
                print("  - Valores brutos e líquidos de ambas as fontes")
                print("  - Análise por propriedade com ambas as fontes")
            else:
                print("  - Análise baseada apenas em reservas")
                print("  - Valor líquido por casa (após comissões e IVA)")
            print("  - Cálculos detalhados de impostos")
            
            return True
            
        except Exception as e:
            print(f"\n✗ ERRO NO PROCESSAMENTO: {str(e)}")
            
            # Write error to log file
            with open('error.log', 'w', encoding='utf-8') as f:
                f.write(f"Erro ocorrido em: {datetime.now()}\n")
                f.write(f"Erro: {str(e)}\n")
                f.write(f"Detalhes:\n{traceback.format_exc()}")
            
            print("✓ Detalhes do erro salvos em 'error.log'")
            return False


def main():
    """Main entry point."""
    processor = TalkGuestProcessor()
    success = processor.run()
    
    if not success:
        print("\nPor favor, verifique os ficheiros e configuração, e tente novamente.")
    
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
