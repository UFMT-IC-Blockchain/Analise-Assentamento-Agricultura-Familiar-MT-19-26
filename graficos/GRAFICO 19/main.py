import re
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def ensure_dirs():
    # Helper to setup directories
    # Assumes structure: root/graficos/GRAFICO X/main.py
    root = Path(__file__).resolve().parents[2]
    data_dir = root / "data"
    # Images folder inside the graphic folder
    images_dir = Path(__file__).resolve().parent / "imagens"
    
    data_dir.mkdir(parents=True, exist_ok=True)
    images_dir.mkdir(parents=True, exist_ok=True)
    
    return root, data_dir, images_dir


def cities_xlsx_path(data_dir: Path) -> Path:
    path = data_dir / "cidades_regioes.xlsx"
    if not path.exists():
        raise FileNotFoundError("Arquivo cidades_regioes.xlsx não encontrado em data.")
    return path


def pick_dataset(data_dir: Path) -> Path:
    files = [p for p in data_dir.glob("*.xlsx") if p.name.lower() != "cidades_regioes.xlsx"]
    if not files:
        raise FileNotFoundError("Nenhum arquivo de dados .xlsx encontrado em data.")
    return files[0]


def load_data(dataset_path: Path, cities_xlsx: Path):
    df = pd.read_excel(dataset_path)
    city_map_df = pd.read_excel(cities_xlsx)
    # Create mapping dictionary: city lower -> region int
    cidade_regiao = dict((str(r["Cidade"]).strip().lower(), int(r["Regiao"])) for _, r in city_map_df.iterrows())
    return df, cidade_regiao


def clean_currency_value(val):
    """
    Cleans the currency string and converts to float.
    Returns 0.0 if invalid or empty.
    """
    if pd.isna(val) or val == "":
        return 0.0
    
    s = str(val).strip()
    
    # Check for specific ignore cases or non-numeric starts that aren't currency symbols
    # Instructions say: ignore texts like "Não soube informar"
    # Simple heuristic: try to extract numbers. If no numbers, return 0.
    
    # Remove common currency symbols and spaces
    s_clean = re.sub(r"[R$\s]", "", s)
    
    # Replace comma with dot
    s_clean = s_clean.replace(",", ".")
    
    # Extract the first valid number found (float)
    # This regex handles integers and floats
    match = re.search(r"(\d+(\.\d+)?)", s_clean)
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return 0.0
    
    return 0.0


def normalize_categorical(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    # Handle specific replacements
    # Normalize "não soube informar" to "Não informado" so it can be filtered if needed
    s_lower = s.str.lower()
    mask_empty = s.isna() | (s == "") | s_lower.isin(["nan", "none", "null", "não informado", "não soube informar"])
    s[mask_empty] = "Não informado"
    return s


def format_currency_brl(value):
    return f"R$ {value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def run():
    print("Iniciando geração do Gráfico 19...")
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    try:
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    # Indices (0-based)
    # Col G = 6 (Cidade)
    # Col FL = 167 (Consumo) - Calculated as 6*26 + 12 - 1 = 167? No.
    # A=1... F=6. FL = 6*26 + 12 = 168 (1-based) -> 167 (0-based). Correct.
    idx_cidade = 6
    idx_consumo = 167
    idx_comercializacao = 168
    idx_renda = 169

    # Verify bounds
    if df.shape[1] <= idx_renda:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {idx_renda}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_consumo = df.columns[idx_consumo]
    col_comerc = df.columns[idx_comercializacao]
    col_renda = df.columns[idx_renda]

    # Map regions
    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    # Process per region
    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        # Ensure region label is nice
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- PREP DATA ---

        # Panel A: Consumo (FL)
        s_consumo = normalize_categorical(dados_regiao[col_consumo])
        contagem_consumo = s_consumo[s_consumo != "Não informado"].value_counts()
        if not contagem_consumo.empty:
            contagem_consumo.index = contagem_consumo.index.astype(str) + " kg"

        # Panel B: Comercialização (FM)
        s_comerc = normalize_categorical(dados_regiao[col_comerc])
        contagem_comerc = s_comerc[s_comerc != "Não informado"].value_counts()
        if not contagem_comerc.empty:
            contagem_comerc.index = contagem_comerc.index.astype(str) + " kg"

        # Panel C: Renda (FN) - Agora tratado como Categoria/Frequência
        # Clean values but keep them as individual items to count frequency
        # User request: "nao é pra juntar na renda mensal as rendas, coloca como esta as opções"
        
        # We will use clean_currency_value to get floats, then format them back to strings for grouping
        # This ensures "300" and "300.0" are treated as the same.
        
        # Get raw data
        raw_renda = dados_regiao[col_renda]
        
        # Clean and filter
        # We need to handle the case where clean_currency_value returns 0.0 for invalid/empty.
        # But we also want to distinguish real "0" from "empty".
        # Let's check original values for emptiness.
        
        valid_renda = []
        for val in raw_renda:
            if pd.isna(val) or str(val).strip() == "" or str(val).strip().lower() in ["nan", "none", "null", "não informado", "não soube informar"]:
                continue
            
            # Try to clean
            cleaned = clean_currency_value(val)
            # Use the cleaned float value for counting
            valid_renda.append(cleaned)
            
        if valid_renda:
            s_renda = pd.Series(valid_renda)
            contagem_renda = s_renda.value_counts().sort_index()
            # Format index for display
            contagem_renda.index = contagem_renda.index.map(format_currency_brl)
        else:
            contagem_renda = pd.Series()

        # --- PLOTTING ---
        
        # Layout: 3 Panels.
        # GridSpec with 2 rows, 3 columns (first column is spacer).
        # Cols: [Spacer, Left Panels, Right Panel]
        # A: [0, 1]
        # B: [1, 1]
        # C: [:, 2] (Right column, spanning both rows)
        
        fig = plt.figure(figsize=(14, 8), constrained_layout=True)
        # width_ratios: spacer, left col, right col
        # Increased spacer from 0.3 to 0.5 to move further away from left border
        gs = fig.add_gridspec(2, 3, width_ratios=[0.5, 1, 1.2]) 
        
        # Removed explicit rect constraint to allow content to move up closer to title
        # fig.get_layout_engine().set(rect=(0, 0, 1, 0.90))
        
        # Spacer at gs[:, 0] is left empty
        
        ax_a = fig.add_subplot(gs[0, 1])
        ax_b = fig.add_subplot(gs[1, 1])
        ax_c = fig.add_subplot(gs[:, 2])

        fig.suptitle(f"Extrativismo: Volumes e Renda – Região {regiao_label}", fontsize=20, weight='bold', x=0.5)

        # --- Helper for Pie Charts ---
        def plot_pie(ax, counts, title):
            # Explicitly center the title
            ax.set_title(title, fontsize=14, pad=10, loc='center')
            if len(counts) == 0:
                ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
                ax.axis('off')
                return

            labels = counts.index
            values = counts.values
            
            # Simple Pie
            # Use a nice colormap
            cmap = plt.get_cmap("Set3") # or tab20c
            # Ensure enough colors
            colors = [cmap(i % 12) for i in range(len(values))]
            
            wedges, texts, autotexts = ax.pie(
                values, 
                labels=None, # We will use a legend or annotate
                autopct='%1.1f%%',
                startangle=90,
                colors=colors,
                pctdistance=0.85,
                wedgeprops=dict(width=0.4, edgecolor='white')
            )
            
            # Legend
            # If many items, legend might be big.
            # But we saw ~16 unique values total in dataset, per region it will be fewer.
            ax.legend(
                wedges, 
                labels, 
                title="Faixas/Valores", 
                loc="center left", 
                bbox_to_anchor=(1, 0, 0.5, 1),
                fontsize=10
            )

        # Plot A
        plot_pie(ax_a, contagem_consumo, "Consumo na Propriedade\n(kg/mês)")
        
        # Plot B
        plot_pie(ax_b, contagem_comerc, "Comercialização\n(kg/mês)")

        # Plot C: Agora Pie Chart também
        plot_pie(ax_c, contagem_renda, "Renda Mensal (R$)")
        # Subtitle for C? Removed per user request.
        # ax_c.text(0.5, -0.05, "Frequência dos Valores Informados", transform=ax_c.transAxes, ha='center', fontsize=10, color='gray')

        # Footer: Cidades contabilizadas
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.02, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=10)

        # Save
        out_path = images_dir / f"regiao_{regiao_label}.png"
        # Removed bbox_inches='tight' to ensure title centering on the full image width
        plt.savefig(out_path, dpi=150) 
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
