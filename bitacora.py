# Creating Excel trading log template with formulas and specified columns

import pandas as pd
from openpyxl import Workbook
from openpyxl.utils.dataframe import dataframe_to_rows
from openpyxl.writer.excel import save_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

# Define column headers
columns = [
    "Fecha", "Estilo", "Activo", "Mercado", "Marco Temporal", "Tipo", "Setup", "Tendencia",
    "Precio Entrada Plan", "SL Plan", "TP Plan", "RR", "Precio Entrada Real", "SL Real", "TP Real",
    "Resultado", "% Cuenta Arriesgado", "Comisiones", "Duración Operación", "Gestión",
    "Seguiste Plan", "Emoción Antes", "Emoción Durante", "Emoción Después",
    "Notas Técnicas", "Qué salió bien", "Qué salió mal", "Mejora próxima"
]

# Create empty DataFrame
df = pd.DataFrame(columns=columns)

# Create workbook and worksheet
wb = Workbook()
ws = wb.active
ws.title = "Bitacora Trading"

# Append headers
ws.append(columns)

# Insert formula for RR in column 12 (L), assuming first data row is row 2
# RR = (TP Plan - Precio Entrada Plan) / (Precio Entrada Plan - SL Plan)
for row in range(2, 102):  # Pre-fill 100 rows with formula
    rr_formula = f"=IF(AND(I{row}<>\"\",J{row}<>\"\",K{row}<>\"\"),(K{row}-I{row})/(I{row}-J{row}),\"\")"
    ws[f"L{row}"] = rr_formula

# Bold headers
for col in range(1, len(columns) + 1):
    ws.cell(row=1, column=col).font = Font(bold=True)
    ws.column_dimensions[get_column_letter(col)].width = 18  # Set column width

# Save the workbook
output_path = "Bitacora_Trading.xlsx"
wb.save(output_path)

print("Created Excel trading log template with formulas and saved as Bitacora_Trading.xlsx")