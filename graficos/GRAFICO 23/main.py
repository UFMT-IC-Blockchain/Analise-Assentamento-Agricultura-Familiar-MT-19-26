import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np


def ensure_dirs():
    root = Path(__file__).resolve().parents[2]
    data_dir = root / "data"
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
    cidade_regiao = dict((str(r["Cidade"]).strip().lower(), int(r["Regiao"])) for _, r in city_map_df.iterrows())
    return df, cidade_regiao


def plot_barh_chart(ax, counts, title):
    """
    Plots a horizontal bar chart on the given axes 'ax'.
    'counts' is a Series where index = channel name and value = frequency.
    """
    if len(counts) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.set_title(title, fontsize=14, weight='bold')
        ax.axis('off')
        return

    # Sort counts for better visualization (largest at top)
    counts = counts.sort_values(ascending=True) # Ascending because barh plots from bottom up
    
    # Wrap labels
    labels = [textwrap.fill(label, 30) for label in counts.index]
    values = counts.values
    total = sum(values)
    
    # Colormap
    cmap = plt.get_cmap("Set3")
    colors = [cmap(i % 12) for i in range(len(values))]
    
    # Plot Barh
    bars = ax.barh(labels, values, color=colors)
    
    # ax.set_title(title, fontsize=14, weight='bold') # Moved to suptitle
    ax.set_xlabel("Frequência / Percentual")
    
    # Remove top and right spines
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    
    # Add labels to the end of bars
    max_value = max(values) if len(values) > 0 else 0
    
    for bar in bars:
        width = bar.get_width()
        pct = (width / total) * 100
        
        label_text = f"{int(width)} ({pct:.1f}%)"
        
        # Add padding
        x_pos = width + (max_value * 0.01)
        
        ax.text(x_pos, bar.get_y() + bar.get_height()/2, label_text, 
                va='center', ha='left', fontsize=10, fontweight='bold')
                
    # Adjust x limits to fit labels
    ax.set_xlim(0, max_value * 1.2)
 


def run():
    print("Iniciando geração do Gráfico 23...")
    _, data_dir, images_dir = ensure_dirs()
    cities_xlsx = cities_xlsx_path(data_dir)
    try:
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    idx_cidade = 6  # Column G
    idx_canais = 179 # Column FX (F=6, X=24 -> 6*26+24=180 -> index 179)
    
    if df.shape[1] <= idx_canais:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {idx_canais}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_canais = df.columns[idx_canais]
    
    print(f"Coluna de Canais: {col_canais}")

    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        # Get the channels column
        # Treat NaN and empty/whitespace as "Não informado"
        s = dados_regiao[col_canais].copy()
        s = s.replace(r'^\s*$', np.nan, regex=True)
        channels_series = s.fillna("Não informado").astype(str)
        
        # Split by comma and explode
        # "Venda direta, Feiras" -> ["Venda direta", "Feiras"]
        all_channels = []
        for val in channels_series:
            parts = val.split(',')
            for p in parts:
                p_clean = p.strip()
                if p_clean:
                    all_channels.append(p_clean)
        
        # Count frequencies
        if all_channels:
            counts = pd.Series(all_channels).value_counts()
        else:
            counts = pd.Series(dtype='int64')

        # --- PLOTTING ---
        fig, ax = plt.subplots(figsize=(12, 8))
        
        title = f"Canais de Comercialização (Agroindústria) - Região {regiao_label}"
        fig.suptitle(title, fontsize=16, weight='bold', x=0.5)
        plot_barh_chart(ax, counts, title)

        # Footer
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            # Wrap text if too long
            wrapped_text = "\n".join(textwrap.wrap(f"Cidades com registros na região {regiao_label}: {cidades_legenda_text}", width=120))
            
            # Reserve space at the bottom for the footer
            # Also reserve space at the left for labels (0.3 should be enough for wrapped text)
            plt.subplots_adjust(bottom=0.2, left=0.3)
            
            fig.text(0.5, 0.02, wrapped_text, ha='center', va='bottom', fontsize=10)
        else:
            plt.tight_layout()
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        # Don't use bbox_inches='tight' as it might crop the footer we just made space for or undo subplots_adjust
        plt.savefig(out_path, dpi=150) 
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
