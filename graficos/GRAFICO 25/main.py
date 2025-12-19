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


def clean_value_text(val):
    if pd.isna(val):
        return "Não informou"
    s = str(val).strip()
    if not s:
        return "Não informou"
    
    s_lower = s.lower()
    if s_lower in ["sim", "s"]:
        return "Sim"
    if s_lower in ["não", "nao", "n"]:
        return "Não"
    
    return s.capitalize()


def plot_pie_chart(ax, data_series, title):
    """
    Plots a pie chart for the given data series (categorical).
    """
    if len(data_series) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.set_title(title, fontsize=12, weight='bold')
        ax.axis('off')
        return

    # Count occurrences
    counts = data_series.value_counts()
    labels = counts.index.tolist()
    sizes = counts.values.tolist()
    
    # Custom colors for Sim/Não/Não informou if present
    colors = []
    default_cmap = plt.get_cmap("Pastel1")
    
    for i, label in enumerate(labels):
        l_lower = str(label).lower()
        if "sim" in l_lower:
            colors.append("#66b3ff") # Blueish
        elif "não" in l_lower and "informou" not in l_lower:
            colors.append("#ff9999") # Reddish
        elif "não informou" in l_lower:
            colors.append("#d3d3d3") # Grey
        else:
            colors.append(default_cmap(i % 9))

    wedges, texts, autotexts = ax.pie(
        sizes, 
        labels=labels, 
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        pctdistance=0.85,
        explode=[0.02] * len(labels) # Slight explosion for all
    )
    
    # Draw a circle at the center of pie to make it look like a donut
    circle = plt.Circle((0,0),0.70,fc='white')
    ax.add_artist(circle)
    
    ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    ax.set_title(title, fontsize=14, weight='bold')
    
    # Improve label readability
    plt.setp(texts, size=10, weight="bold")
    plt.setp(autotexts, size=9, weight="bold", color="black")


def run():
    print("Iniciando geração do Gráfico 25...")
    _, data_dir, images_dir = ensure_dirs()
    try:
        cities_xlsx = cities_xlsx_path(data_dir)
        dataset_path = pick_dataset(data_dir)
    except FileNotFoundError as e:
        print(f"Erro: {e}")
        return

    print(f"Lendo dados de: {dataset_path}")
    df, cidade_regiao = load_data(dataset_path, cities_xlsx)

    # Column Indices (0-based)
    # G = 6 (Cidade)
    # FY = 180 (Exploração de Mata Nativa)
    idx_cidade = 6
    idx_fy = 180
    
    max_idx = max(idx_cidade, idx_fy)
    if df.shape[1] <= max_idx:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {max_idx}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_fy = df.columns[idx_fy]
    
    print(f"Coluna Cidade: {col_cidade}")
    print(f"Coluna FY (Exploração Mata Nativa): {col_fy}")

    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        # Normalize values
        vals_fy = dados_regiao[col_fy].apply(clean_value_text)
        
        # --- PLOTTING ---
        fig, ax = plt.subplots(figsize=(10, 8))
        
        plot_title = f"Exploração de Mata Nativa (Produtos Madeireiros) - Região {regiao_label}"
        plot_pie_chart(ax, vals_fy, plot_title)

        # Footer
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            # Wrap text
            wrapped_text = "\n".join(textwrap.wrap(f"Cidades com registros na região {regiao_label}: {cidades_legenda_text}", width=100))
            
            # Adjust layout to make room for footer
            plt.subplots_adjust(bottom=0.15)
            fig.text(0.5, 0.02, wrapped_text, ha='center', va='bottom', fontsize=10)
        else:
            plt.tight_layout()
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        plt.savefig(out_path, dpi=150) 
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
