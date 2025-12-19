import re
import textwrap
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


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


def normalize_categorical(series: pd.Series) -> pd.Series:
    s = series.astype(str).str.strip()
    s_lower = s.str.lower()
    mask_empty = s.isna() | (s == "") | s_lower.isin(["nan", "none", "null", "não informado", "não soube informar"])
    s[mask_empty] = "Não informado"
    return s


def split_and_clean(series: pd.Series, drop_empty=False) -> pd.Series:
    """
    Splits strings by comma, strips whitespace, and optionally drops empty/null values.
    """
    # 1. Split by comma
    # We use a simple split by comma, but we might want to be careful about mixed types
    s = series.astype(str).str.split(',')
    
    # 2. Explode to get individual items
    items = s.explode()
    
    # 3. Strip whitespace
    items = items.str.strip()
    
    # 4. Filter empty/nan
    if drop_empty:
        # Define what is "empty"
        mask_valid = (items != "") & (~items.str.lower().isin(["nan", "none", "null", "não informado"]))
        items = items[mask_valid]
    else:
        # Even if we don't drop "empty", we usually want to drop "nan" string artifacts unless they mean something.
        # But for Panel A (FO), "Não realiza" is a valid category.
        # "nan" string usually comes from np.nan in original data.
        mask_real_nan = items.str.lower().isin(["nan", "none", "null"])
        items = items[~mask_real_nan]
        
    return items


def plot_pie(ax, counts, title):
    ax.set_title(title, fontsize=14, pad=20, loc='center')
    
    if len(counts) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.axis('off')
        return

    labels = counts.index
    values = counts.values
    
    # Colormap
    cmap = plt.get_cmap("Set3")
    colors = [cmap(i % 12) for i in range(len(values))]
    
    # Plot
    wedges, texts, autotexts = ax.pie(
        values, 
        labels=None, 
        autopct='%1.1f%%',
        startangle=90,
        colors=colors,
        pctdistance=0.85,
        wedgeprops=dict(width=0.4, edgecolor='white')
    )
    
    # Legend
    # Wrap legend labels
    labels_wrapped = [textwrap.fill(str(l), 30) for l in labels]
    
    ax.legend(
        wedges, 
        labels_wrapped, 
        title="Categorias",
        loc="center left", 
        bbox_to_anchor=(1, 0, 0.5, 1),
        fontsize=10
    )


def plot_barh(ax, counts, title):
    ax.set_title(title, fontsize=14, pad=20, loc='center')
    
    if len(counts) == 0:
        ax.text(0.5, 0.5, "Sem dados", ha='center', va='center')
        ax.axis('off')
        return

    # Sort so largest is at top (barh plots bottom-up, so we reverse)
    counts = counts.sort_values(ascending=True)
    
    labels = counts.index
    values = counts.values
    total = values.sum()
    
    # Wrap labels
    labels_wrapped = [textwrap.fill(str(l), 30) for l in labels]
    
    # Plot
    # Use tab20c or similar for distinct colors
    cmap = plt.get_cmap("tab20")
    colors = [cmap(i % 20) for i in range(len(values))]
    
    bars = ax.barh(range(len(values)), values, color=colors)
    ax.set_yticks(range(len(values)))
    ax.set_yticklabels(labels_wrapped)
    
    # Add values and percentages
    max_val = values.max()
    ax.set_xlim(0, max_val * 1.3) # More space for text
    
    for i, v in enumerate(values):
        pct = (v / total) * 100
        ax.text(v + (max_val * 0.02), i, f"{v} ({pct:.1f}%)", va='center')
        
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_visible(False)
    ax.get_xaxis().set_visible(False)


def run():
    print("Iniciando geração do Gráfico 20...")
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
    # Col G = 6
    # Col FO = 170 (171st column)
    # Col FP = 171
    # Col FR = 173
    
    idx_cidade = 6
    idx_fo = 170
    idx_fp = 171
    idx_fr = 173
    
    # Safety check
    if df.shape[1] <= idx_fr:
        print(f"Erro: O dataset tem apenas {df.shape[1]} colunas, mas precisamos até o índice {idx_fr}.")
        return

    col_cidade = df.columns[idx_cidade]
    col_fo = df.columns[idx_fo]
    col_fp = df.columns[idx_fp]
    col_fr = df.columns[idx_fr]

    # Map regions
    df["Região"] = df[col_cidade].astype(str).str.strip().str.lower().map(cidade_regiao)

    for regiao, dados_regiao in df.groupby("Região"):
        if pd.isna(regiao):
            continue
            
        regiao_label = int(regiao) if isinstance(regiao, (int, float)) and float(regiao).is_integer() else regiao
        print(f"Processando Região {regiao_label} ({len(dados_regiao)} registros)...")

        # --- DATA PREP ---
        
        # Panel A: FO - Processamento (Split)
        # "Lógica de Leitura: Se for 'Não realiza', conta como categoria. Se houver vírgula, separar."
        s_fo = split_and_clean(dados_regiao[col_fo], drop_empty=False)
        # Filter out empty strings if any remain that aren't meaningful
        s_fo = s_fo[s_fo != ""]
        # Replace 'other' with 'Outros' (case insensitive handled by normalizing first? No, split_and_clean returns mixed case)
        # Let's fix it here
        s_fo = s_fo.replace(to_replace=r'(?i)^other$', value='Outros', regex=True)
        
        contagem_fo = s_fo.value_counts()
        
        # Panel B: FP - Formalização (Sim/Não)
        s_fp = normalize_categorical(dados_regiao[col_fp])
        contagem_fp = s_fp[s_fp != "Não informado"].value_counts()
        
        # Panel C: FR - Origem (Split, drop empty)
        # "Ignorar células vazias"
        # We assume the raw column has empties, split_and_clean with drop_empty=True handles it.
        s_fr = split_and_clean(dados_regiao[col_fr], drop_empty=True)
        contagem_fr = s_fr.value_counts()
        
        # --- PLOTTING ---
        
        # Layout: 3 Columns side-by-side
        # Use GridSpec to have control over spacing
        fig = plt.figure(figsize=(20, 7), constrained_layout=True)
        gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1])
        
        ax_a = fig.add_subplot(gs[0])
        ax_b = fig.add_subplot(gs[1])
        ax_c = fig.add_subplot(gs[2])
        
        fig.suptitle(f"Processamento e Agroindústria – Região {regiao_label}", fontsize=22, weight='bold', x=0.5)
        
        # Use plot_barh for Panel A
        plot_barh(ax_a, contagem_fo, "Categorias de Processamento\n(O Que Produz?)")
        
        plot_pie(ax_b, contagem_fp, "Formalização da Atividade\n(É Agroindústria?)")
        plot_pie(ax_c, contagem_fr, "Origem da Matéria-Prima\n(De onde vem?)")
        
        # Footer: Cities
        cidades = sorted(dados_regiao[col_cidade].dropna().unique())
        if len(cidades) > 0:
            cidades_legenda_text = ", ".join(cidades)
            fig.text(0.5, 0.02, f"Cidades com registros contabilizados na região {regiao_label} - {cidades_legenda_text}", ha='center', va='bottom', fontsize=11)
            
        out_path = images_dir / f"regiao_{regiao_label}.png"
        # Removed bbox_inches='tight' to ensure title centering on the full image width
        plt.savefig(out_path, dpi=150)
        plt.close(fig)
        print(f"Salvo: {out_path}")

if __name__ == "__main__":
    run()
